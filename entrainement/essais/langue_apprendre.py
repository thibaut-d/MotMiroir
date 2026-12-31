"""Petit modèle de langue, étape 2 : affine multilingual-e5-small sur les phrases de s7, puis note les jeux déjà ouverts.

Usage : python entrainement/essais/langue_apprendre.py DOSSIER MODELE COUCHES PASSAGES GRAINE [NOM PAS]   (environnement archives-locales/langue/venv)
NOM distingue un autre modèle de départ ; PAS est la vitesse d'apprentissage (5e-5 par défaut).
"""
import json
import pickle
import random
import sys
import time
import unicodedata
from pathlib import Path

import numpy as np
import torch
from torch import nn
from transformers import AutoModel, AutoTokenizer

LOT, LONGUEUR, PAS = 64, 96, 5e-5
gpu = "cuda" if torch.cuda.is_available() else "cpu"


class Lecteur(nn.Module):
    def __init__(self, chemin, couches, sorties):
        super().__init__()
        self.corps = AutoModel.from_pretrained(chemin, add_pooling_layer=False, dtype=torch.float32)
        if couches < 12:  # couches gardées à intervalles réguliers
            gardees = np.linspace(0, 11, couches).round().astype(int)
            self.corps.encoder.layer = nn.ModuleList(self.corps.encoder.layer[i] for i in gardees)
            self.corps.config.num_hidden_layers = couches
        self.oubli = nn.Dropout(0.1)
        self.tete = nn.Linear(self.corps.config.hidden_size, sorties)

    def forward(self, input_ids, attention_mask):
        h = self.corps(input_ids=input_ids, attention_mask=attention_mask).last_hidden_state
        m = attention_mask.unsqueeze(-1).to(h.dtype)
        return self.tete(self.oubli((h * m).sum(1) / m.sum(1)))


def entree(texte, registre):
    return texte if registre == "non_precise" else f"{registre} : {texte}"


def taper_vite(t):
    if random.random() < 0.5:
        t = "".join(c for c in unicodedata.normalize("NFD", t) if unicodedata.category(c) != "Mn")
    return t.lower().rstrip(".")


def noter(modele, jeton, textes):
    modele.eval()
    sortie, ordre = np.zeros((len(textes), modele.tete.out_features), np.float32), np.argsort([len(t) for t in textes])
    with torch.no_grad(), torch.autocast(gpu, dtype=torch.float16, enabled=gpu == "cuda"):
        for i in range(0, len(textes), 256):
            l = ordre[i:i + 256]
            x = jeton([textes[j] for j in l], padding=True, truncation=True, max_length=LONGUEUR, return_tensors="pt").to(gpu)
            sortie[l] = modele(x["input_ids"], x["attention_mask"]).float().cpu().numpy()
    return sortie


def main(S, source, couches, passages, graine, nom="", pas=PAS):
    S, NOM, pas = Path(S), f"langue-{nom + '-' if nom else ''}{couches}-{passages}-{graine}", float(pas)
    couches, passages, graine = int(couches), int(passages), int(graine)
    random.seed(graine); np.random.seed(graine); torch.manual_seed(graine)
    debut = time.time()
    phrases = [json.loads(l) for l in open(S / "langue.jsonl", encoding="utf-8")]
    tetes = json.loads((S / "tetes.json").read_text(encoding="utf-8"))
    jeton = AutoTokenizer.from_pretrained(source)
    modele = Lecteur(source, couches, len(tetes)).to(gpu)
    Y = torch.tensor([p["y"] for p in phrases], dtype=torch.float32)
    w = np.array([p["poids"] for p in phrases]); w = torch.tensor(np.clip(w / w.mean(), 0.2, 4), dtype=torch.float32)
    parts = torch.ones(len(tetes)); parts[tetes.index("rouge")] = 12  # la couleur compte autant qu'un quart des autres questions
    parts = (parts / parts.sum()).to(gpu)
    sans = [n for n, _ in modele.named_parameters() if n.endswith("bias") or "LayerNorm" in n]
    optim = torch.optim.AdamW([{"params": [p for n, p in modele.named_parameters() if n not in sans and not n.startswith("tete")], "weight_decay": 0.01},
                               {"params": [p for n, p in modele.named_parameters() if n in sans and not n.startswith("tete")], "weight_decay": 0},
                               {"params": modele.tete.parameters(), "lr": 1e-3, "weight_decay": 0.01}], lr=pas)
    total = passages * (len(phrases) // LOT)
    rythme = torch.optim.lr_scheduler.LambdaLR(optim, lambda i: min((i + 1) / (0.06 * total), max(0.0, (total - i) / (0.94 * total))))
    echelle, n, cumul = torch.amp.GradScaler(gpu, enabled=gpu == "cuda"), 0, 0.0
    for passage in range(passages):
        modele.train()
        ordre = np.random.permutation(len(phrases))
        # Lots de longueurs voisines, pour ne pas calculer du vide.
        blocs = [sorted(ordre[i:i + 32 * LOT], key=lambda j: len(phrases[j]["texte"])) for i in range(0, len(ordre), 32 * LOT)]
        lots = [b[i:i + LOT] for b in blocs for i in range(0, len(b), LOT) if len(b[i:i + LOT]) == LOT]
        random.shuffle(lots)
        for l in lots[:len(phrases) // LOT]:
            textes = []
            for j in l:
                p = phrases[j]
                t = taper_vite(p["texte"]) if random.random() < 0.15 else p["texte"]
                textes.append(entree(t, p["registre"] if random.random() < 0.5 else "non_precise"))
            x = jeton(textes, padding=True, truncation=True, max_length=LONGUEUR, return_tensors="pt").to(gpu)
            y, poids = Y[l].to(gpu), w[l].to(gpu)
            with torch.autocast(gpu, dtype=torch.float16, enabled=gpu == "cuda"):
                z = modele(x["input_ids"], x["attention_mask"])
            e = nn.functional.binary_cross_entropy_with_logits(z.float(), y.clamp(min=0), reduction="none")
            perte = ((e * (y >= 0) * parts).sum(1) * poids).mean()
            optim.zero_grad(set_to_none=True)
            echelle.scale(perte).backward()
            echelle.unscale_(optim)
            nn.utils.clip_grad_norm_(modele.parameters(), 1.0)
            echelle.step(optim); echelle.update(); rythme.step()
            n += 1; cumul += float(perte.detach())
        print(f"passage {passage + 1} : perte {cumul / n:.4f}, {time.time() - debut:.0f} s", flush=True)
    jeux = pickle.load(open(S / "jeux.pkl", "rb"))
    np.savez(S / f"{NOM}.npz", **{k: noter(modele, jeton, [t for t, _ in v]) for k, v in jeux.items()})
    torch.save({k: v.half() for k, v in modele.state_dict().items()}, S / f"{NOM}.pt")
    print(NOM, f"{time.time() - debut:.0f} s", flush=True)


if __name__ == "__main__":
    main(*sys.argv[1:])
