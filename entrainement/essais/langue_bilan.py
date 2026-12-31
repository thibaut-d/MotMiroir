"""Compare des modèles de langue sur les jeux déjà ouverts : couleur (aire) et raisons (problèmes bien nommés sur la référence).

Usage : PYTHONPATH=. python entrainement/essais/langue_bilan.py DOSSIER   (DOSSIER : jeux.pkl, commun.npz, criteres.json, tetes.json, langue-*.npz)
"""
import json
import pickle
import sys
from pathlib import Path

import numpy as np
from sklearn.metrics import roc_auc_score as aire

S = Path(sys.argv[1])
J, commun = pickle.load(open(S / "jeux.pkl", "rb")), np.load(S / "commun.npz")
T = json.loads((S / "tetes.json").read_text(encoding="utf-8"))
R, Y = T.index("rouge"), {k: np.array([y for _, y in v]) for k, v in J.items()}
RAISONS = [i for i, t in enumerate(T) if len(t) == 2 and t[0] in "ABCDEFH" and t[1].isdigit()]
VRAIS = [set(c) for c in json.loads((S / "criteres.json").read_text(encoding="utf-8"))]
AFFICHEES = 1753  # autant de raisons que s7 sur la référence


def cote(p):
    p = np.clip(p, 1e-6, 1 - 1e-6)
    return np.log(p / (1 - p))


def nommes(z):
    """Problèmes de la référence avec au moins une bonne raison, un seul seuil pour toutes."""
    v = z[:, RAISONS]
    seuil = np.sort(v, axis=None)[::-1][AFFICHEES]
    return sum(any(T[RAISONS[j]] in VRAIS[i] for j in np.flatnonzero(v[i] > seuil)) for i in np.flatnonzero(Y["reference"]))


def ligne(nom, q, noms=""):
    a = {k: aire(Y[k], q[k]) for k in J}
    moyenne = np.mean([v for k, v in a.items() if k != "reference"])
    print(f"{nom:44} {a['reference']:.3f} | {moyenne:.3f} | " + " ".join(f"{a[k]:.3f}" for k in J if k != "reference") + f" | {noms}")


if __name__ == "__main__":
    print(f"{'':44} réf.  | moy.  | " + " ".join(k[-5:] for k in J if k != "reference") + f" | nommés sur {Y['reference'].sum()}")
    s7 = {k: cote(commun["p_" + k]) for k in J}
    ligne("sac de mots", s7, nommes(cote(commun["s7_reference"])))
    for f in sorted(S.glob("langue-*.npz")):
        z = np.load(f)
        ligne(f.stem, {k: z[k][:, R] for k in J}, nommes(z["reference"]))
        ligne("  + ½ sac", {k: z[k][:, R] + 0.5 * s7[k] for k in J}, nommes(z["reference"] + 0.5 * cote(commun["s7_reference"])))
