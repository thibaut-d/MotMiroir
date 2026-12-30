"""Petit modèle de langue, étape 3 : aires et problèmes repérés à nombre égal d'anodines colorées, contre s7. Jeux déjà ouverts.

Usage : PYTHONPATH=. python entrainement/essais/langue_comparer.py DOSSIER
"""
import json
import pickle
import sys
from pathlib import Path

import numpy as np
from sklearn.metrics import roc_auc_score as aire

S = Path(sys.argv[1])
J, commun = pickle.load(open(S / "jeux.pkl", "rb")), np.load(S / "commun.npz", allow_pickle=True)
R = json.loads((S / "tetes.json").read_text(encoding="utf-8")).index("rouge")
Y = {k: np.array([y for _, y in v]) for k, v in J.items()}
JEUX = [k for k in J if k != "images 7+8"]


def cote(p):
    p = np.clip(p, 1e-6, 1 - 1e-6)
    return np.log(p / (1 - p))


def ligne(nom, q):
    sortie = []
    for k in JEUX:
        p, y = commun["p_" + k], Y[k]
        n = int(((p >= 0.4) & (y == 0)).sum())
        sortie.append(f"{aire(y, q[k]):.3f} {int((q[k][y == 1] > np.sort(q[k][y == 0])[::-1][n]).sum())}/{y.sum()}")
    print(f"{nom:34}", " | ".join(sortie))


s7 = {k: cote(commun["p_" + k]) for k in J}
print(" " * 34, " | ".join(JEUX))
ligne("s7", s7)
v = np.load(S / "r-300-0-12-1.npz")
ligne("s7 + ½ réseau de vecteurs", {k: s7[k] + 0.5 * cote(v[k]) for k in J})
for f in sorted(S.glob("langue-*.npz")):
    z = np.load(f)
    ligne(f.stem, {k: z[k][:, R] for k in J})
    ligne(f.stem + " + ½ s7", {k: z[k][:, R] + 0.5 * s7[k] for k in J})
