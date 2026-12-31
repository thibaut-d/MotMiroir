"""Modèle de langue figé et tête apprise par-dessus : le modèle n'est pas affiné, seules ses sorties sont relues.

Usage : python entrainement/essais/langue_figee.py DOSSIER MODELE NOM GRAINE   (environnement archives-locales/langue/venv)

Quatre têtes, sur les couches 4, 8 et 12 : « lineaire » et « reseau » lisent la moyenne des morceaux de la phrase ;
« attention » choisit elle-même les morceaux qui comptent ; « lecture » ajoute une petite couche qui relit la phrase entière.
TETES=attention,attention+2 n'apprend que celles-là, en même temps, sur les mêmes sorties.
COUCHES_LUES=3,5,8 dans l'environnement ne lit que ces couches : celles d'après deviennent inutiles, et le calcul plus court.
BITS=4 arrondit d'abord le modèle comme il sera servi : la tête apprend alors avec ses défauts.
Mêmes phrases, poids et questions que langue_apprendre.py.
"""
import json
import os
import pickle
import random
import sys
import time
from pathlib import Path

import numpy as np
import torch
from torch import nn
from transformers import AutoModel, AutoTokenizer

from langue_apprendre import LONGUEUR, entree, gpu, taper_vite

COUCHES, LOT = tuple(map(int, os.environ.get("COUCHES_LUES", "4,8,12").split(","))), 256


class Tete(nn.Module):
    def __init__(self, genre, dim, sorties):
        super().__init__()
        self.genre, n = genre, len(COUCHES)
        self.normes = nn.ModuleList(nn.LayerNorm(dim) for _ in COUCHES)
        cache = 256
        if genre == "lineaire":
            self.fin = nn.Linear(n * dim, sorties)
        elif genre == "reseau":
            self.fin = nn.Sequential(nn.Dropout(0.2), nn.Linear(n * dim, cache), nn.GELU(), nn.Dropout(0.3), nn.Linear(cache, sorties))
        else:
            self.entree = nn.Linear(n * dim, cache)
            self.relire = nn.TransformerEncoderLayer(cache, 4, 2 * cache, 0.2, "gelu", batch_first=True, norm_first=True) if genre == "lecture" else None
            self.regard = nn.Linear(cache, 8)
            self.fin = nn.Sequential(nn.Dropout(0.3), nn.Linear(8 * cache, cache), nn.GELU(), nn.Dropout(0.3), nn.Linear(cache, sorties))

    def forward(self, h, m):  # h : phrases, couches, morceaux, dim
        x = torch.cat([norme(h[:, i]) for i, norme in enumerate(self.normes)], -1)
        if self.genre in ("lineaire", "reseau"):
            k = m.unsqueeze(-1).to(x.dtype)
            return self.fin((x * k).sum(1) / k.sum(1))
        x = nn.functional.gelu(self.entree(x))
        if self.relire is not None:
            x = self.relire(x, src_key_padding_mask=~m)
        a = self.regard(x).masked_fill(~m.unsqueeze(-1), -1e4).softmax(1)
        return self.fin((a.transpose(1, 2) @ x).flatten(1))


def main(S, source, nom, graine):
    S, graine, debut = Path(S), int(graine), time.time()
    random.seed(graine); np.random.seed(graine); torch.manual_seed(graine)
    phrases = [json.loads(l) for l in open(S / "langue.jsonl", encoding="utf-8")]
    tetes = json.loads((S / "tetes.json").read_text(encoding="utf-8"))
    jeton = AutoTokenizer.from_pretrained(source)
    corps = AutoModel.from_pretrained(source, add_pooling_layer=False, dtype=torch.float32)
    if "BITS" in os.environ:
        from langue_serrer import serrer
        print(f"arrondi : environ {serrer(corps, int(os.environ['BITS'])):.0f} Mo", flush=True)
    corps = corps.to(gpu, torch.float16 if gpu == "cuda" else torch.float32).eval()

    def etats(textes):
        x = jeton(textes, padding=True, truncation=True, max_length=LONGUEUR, return_tensors="pt").to(gpu)
        with torch.no_grad():
            r = corps(input_ids=x["input_ids"], attention_mask=x["attention_mask"], output_hidden_states=True).hidden_states
        return torch.stack([r[c] for c in COUCHES], 1), x["attention_mask"].bool()

    Y = torch.tensor([p["y"] for p in phrases], dtype=torch.float32)
    w = np.array([p["poids"] for p in phrases]); w = torch.tensor(np.clip(w / w.mean(), 0.2, 4), dtype=torch.float32)
    parts = torch.ones(len(tetes)); parts[tetes.index("rouge")] = 12
    parts = (parts / parts.sum()).to(gpu)
    genres = tuple(os.environ.get("TETES", "lineaire,reseau,attention,lecture").split(","))  # « attention+2 » : la même tête, autre tirage
    modeles = {g: Tete(g.split("+")[0], corps.config.hidden_size, len(tetes)).to(gpu) for g in genres}
    passages = 8
    total = passages * (len(phrases) // LOT)
    optims = {g: torch.optim.AdamW(m.parameters(), lr=1e-3 if g != "lecture" else 5e-4, weight_decay=0.02) for g, m in modeles.items()}
    rythmes = {g: torch.optim.lr_scheduler.LambdaLR(o, lambda i: min((i + 1) / (0.05 * total), max(0.0, (total - i) / (0.95 * total)))) for g, o in optims.items()}
    for passage in range(passages):
        cumul, n = dict.fromkeys(genres, 0.0), 0
        for m in modeles.values():
            m.train()
        ordre = np.random.permutation(len(phrases))
        blocs = [sorted(ordre[i:i + 16 * LOT], key=lambda j: len(phrases[j]["texte"])) for i in range(0, len(ordre), 16 * LOT)]
        lots = [b[i:i + LOT] for b in blocs for i in range(0, len(b), LOT) if len(b[i:i + LOT]) == LOT]
        random.shuffle(lots)
        for l in lots:
            textes = [entree(taper_vite(phrases[j]["texte"]) if random.random() < 0.15 else phrases[j]["texte"],
                             phrases[j]["registre"] if random.random() < 0.5 else "non_precise") for j in l]
            h, m = etats(textes)
            h, y, poids = h.float(), Y[l].to(gpu), w[l].to(gpu)
            n += 1
            for g, t in modeles.items():
                e = nn.functional.binary_cross_entropy_with_logits(t(h, m), y.clamp(min=0), reduction="none")
                perte = ((e * (y >= 0) * parts).sum(1) * poids).mean()
                optims[g].zero_grad(set_to_none=True)
                perte.backward()
                nn.utils.clip_grad_norm_(t.parameters(), 1.0)
                optims[g].step(); rythmes[g].step()
                cumul[g] += float(perte.detach())
        print(f"passage {passage + 1} :", {g: round(v / n, 4) for g, v in cumul.items()}, f"{time.time() - debut:.0f} s", flush=True)
    jeux = pickle.load(open(S / "jeux.pkl", "rb"))
    notes = {g: {} for g in genres}
    with torch.no_grad():
        for m in modeles.values():
            m.eval()
        for k, v in jeux.items():
            textes = [t for t, _ in v]
            ordre = np.argsort([len(t) for t in textes])
            z = {g: np.zeros((len(textes), len(tetes)), np.float32) for g in genres}
            for i in range(0, len(ordre), LOT):
                l = ordre[i:i + LOT]
                h, m = etats([textes[j] for j in l])
                for g, t in modeles.items():
                    z[g][l] = t(h.float(), m).cpu().numpy()
            for g in genres:
                notes[g][k] = z[g]
    for g in genres:
        np.savez(S / f"langue-{nom}-figee-{g}-{graine}.npz", **notes[g])
        torch.save(modeles[g].state_dict(), S / f"tete-{nom}-{g}-{graine}.pt")
    print(nom, f"{time.time() - debut:.0f} s", flush=True)


if __name__ == "__main__":
    main(*sys.argv[1:])
