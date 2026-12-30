"""Petit modèle de langue, étape 1 : écrit dans DOSSIER les phrases apprises par s7, sous une forme lisible sans le projet.

Usage : PYTHONPATH=. python entrainement/essais/langue_donnees.py DOSSIER   (après sens_commun.py DOSSIER donnees)
"""
import json
import pickle
import sys
from pathlib import Path

from entrainement.donnees import cibles
from entrainement.inference import charger_modele

S = Path(sys.argv[1])
donnees, _ = pickle.load(open(S / "donnees.pkl", "rb"))
tetes = sorted(charger_modele("app/modele-donnees.js")["tetes"])
with open(S / "langue.jsonl", "w", encoding="utf-8", newline="\n") as f:
    for e in donnees:
        oui = set(cibles(e))
        # -1 : la tête ignore cette phrase, comme dans le sac de mots.
        y = [1 if t in oui else 0 if "connus" not in e or t in e["connus"] else -1 for t in tetes]
        f.write(json.dumps({"texte": e["texte"], "registre": e["registre"], "poids": e.get("poids", 1.0), "y": y}, ensure_ascii=False) + "\n")
(S / "tetes.json").write_text(json.dumps(tetes), encoding="utf-8")
print(len(donnees), len(tetes))
