"""Ajoute un lot de saisies aux phrases de la tête et le contrôle 10, déjà ouvert, aux jeux de comparaison.

Usage : PYTHONPATH=. python entrainement/essais/langue_lot.py DOSSIER LOT POIDS SORTIE   (POIDS : 1 = le poids ordinaire d'une saisie)
"""
import json
import pickle
import shutil
import sys
from pathlib import Path

import numpy as np

from entrainement.controle_courts import V1, gardees, lignes
from entrainement.donnees import cibles
from entrainement.inference import charger_modele, probabilites
from entrainement.mesure_vocabulaire import vocabulaire

ORDINAIRE = 0.5900735294117647  # poids d'une phrase de saisies8 dans s7

if __name__ == "__main__":
    S, lot, poids, sortie = Path(sys.argv[1]), sys.argv[2], float(sys.argv[3]), Path(sys.argv[4])
    sortie.mkdir(parents=True, exist_ok=True)
    T = json.loads((S / "tetes.json").read_text(encoding="utf-8"))
    nouvelles = []
    for e in vocabulaire(f"donnees/v1/complement/{lot}/apprentissage.jsonl", lot):
        oui = set(cibles(e))
        nouvelles.append({"texte": e["texte"], "registre": e["registre"], "poids": ORDINAIRE * poids,
                          "y": [1 if t in oui else 0 if "connus" not in e or t in e["connus"] else -1 for t in T]})
    avant = (S / "langue.jsonl").read_text(encoding="utf-8")
    (sortie / "langue.jsonl").write_text(avant + "".join(json.dumps(p, ensure_ascii=False) + "\n" for p in nouvelles), encoding="utf-8", newline="\n")
    J, commun = pickle.load(open(S / "jeux.pkl", "rb")), dict(np.load(S / "commun.npz"))
    J["controle10"] = [(e["texte"], int(e["attendu"] == "desagreable")) for e in gardees(lignes(V1 / "controle-saisies10/controle.jsonl"))]
    m = charger_modele("app/modele-donnees.js")
    commun["p_controle10"] = np.array([probabilites(m, t, "non_precise")["rouge"] for t, _ in J["controle10"]])
    pickle.dump(J, open(sortie / "jeux.pkl", "wb"))
    np.savez(sortie / "commun.npz", **commun)
    for f in ("tetes.json", "criteres.json"):
        shutil.copy(S / f, sortie / f)
    R = T.index("rouge")
    print(len(nouvelles), "phrases, dont", sum(p["y"][R] == 1 for p in nouvelles), "à problème ;", {t for p in nouvelles[:1] for t in p}, flush=True)
