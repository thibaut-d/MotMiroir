"""Arrondi à 4 ou 8 bits d'un CamemBERT, affiné ou figé avec sa tête, simulé, puis notes des jeux déjà ouverts.

Usage : PYTHONPATH=. python entrainement/essais/langue_serrer.py DOSSIER MODELE BITS affine NOM.pt | figee TETE.pt GENRE
La tête reste en 16 bits : elle est petite.
"""
import json
import pickle
import sys
from pathlib import Path

import numpy as np
import torch
from transformers import AutoModel, AutoTokenizer

sys.path.insert(0, str(Path(__file__).parent))
from langue_apprendre import LONGUEUR, Lecteur, gpu, noter  # noqa: E402
from langue_figee import COUCHES, Tete  # noqa: E402

BLOC = 32


def arrondir(w, bits):
    """Même arrondi que langue_reduire.py : symétrique, par blocs de 32."""
    n, d = w.shape
    x = torch.nn.functional.pad(w, (0, -d % BLOC)).reshape(n, -1, BLOC)
    haut = 2 ** (bits - 1)
    pas = x.gather(2, x.abs().argmax(2, keepdim=True)) / -haut
    pas = torch.where(pas == 0, torch.ones_like(pas), pas)
    return (torch.clamp(torch.round(x / pas), -haut, haut - 1) * pas).reshape(n, -1)[:, :d]


def serrer(corps, bits):
    poids = 0
    for m in corps.modules():
        if isinstance(m, (torch.nn.Linear, torch.nn.Embedding)) and m.weight.shape[0] > 600:
            m.weight.data = arrondir(m.weight.data, bits); poids += m.weight.numel()
    return poids * (bits / 8 + 2 / BLOC) / 1e6


def main(S, source, bits, sorte, fichier, genre=""):
    S, bits = Path(S), int(bits)
    jeux = pickle.load(open(S / "jeux.pkl", "rb"))
    n = len(json.loads((S / "tetes.json").read_text(encoding="utf-8")))
    jeton = AutoTokenizer.from_pretrained(source)
    etat = {k: v.float() for k, v in torch.load(S / fichier, map_location="cpu").items()}
    if sorte == "affine":
        m = Lecteur(source, 12, n)
        m.load_state_dict(etat)
        mo = serrer(m.corps, bits)
        m.to(gpu)
        notes = {k: noter(m, jeton, [t for t, _ in v]) for k, v in jeux.items()}
    else:
        corps = AutoModel.from_pretrained(source, add_pooling_layer=False, dtype=torch.float32)
        mo = serrer(corps, bits)
        corps.to(gpu).eval()
        tete = Tete(genre, corps.config.hidden_size, n).to(gpu).eval()
        tete.load_state_dict(etat)
        notes = {}
        with torch.no_grad(), torch.autocast(gpu, dtype=torch.float16, enabled=gpu == "cuda"):
            for k, v in jeux.items():
                textes = [t for t, _ in v]
                ordre, z = np.argsort([len(t) for t in textes]), np.zeros((len(textes), n), np.float32)
                for i in range(0, len(ordre), 256):
                    l = ordre[i:i + 256]
                    x = jeton([textes[j] for j in l], padding=True, truncation=True, max_length=LONGUEUR, return_tensors="pt").to(gpu)
                    r = corps(input_ids=x["input_ids"], attention_mask=x["attention_mask"], output_hidden_states=True).hidden_states
                    z[l] = tete(torch.stack([r[c] for c in COUCHES], 1).float(), x["attention_mask"].bool()).float().cpu().numpy()
                notes[k] = z
    nom = f"{Path(fichier).stem.replace('tete-', 'langue-')}-b{bits}"
    np.savez(S / f"{nom}.npz", **notes)
    print(nom, f"environ {mo:.0f} Mo avant compression", flush=True)


if __name__ == "__main__":
    main(*sys.argv[1:])
