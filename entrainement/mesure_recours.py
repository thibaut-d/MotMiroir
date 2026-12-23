"""Jeu de mesure ou contrôle « menaces et grossièretés » : phrases colorées par type. N'affiche que des décomptes.

Usage : python -m entrainement.mesure_recours JEU.jsonl SORTIE.json EN_LIGNE.js VARIANTE.js [VARIANTE.js …]
"""
import json
import sys
from pathlib import Path

from entrainement.decision import verdict_recours
from entrainement.inference import charger_modele
from entrainement.mesure_cible import compter_types


def main(jeu, sortie, reference, *variantes):
    lignes = [json.loads(l) for l in Path(jeu).read_text(encoding="utf-8").splitlines()]
    r = {"reference": compter_types(charger_modele(reference), lignes)}
    for v in variantes:
        n = compter_types(charger_modele(v), lignes)
        r[Path(v).stem] = {"types": n, "accepte": verdict_recours(r["reference"], n)}
    Path(sortie).write_text(json.dumps(r, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    for nom, v in r.items():
        print(nom, v)


if __name__ == "__main__":
    main(*sys.argv[1:])
