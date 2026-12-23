"""Jeu de mesure du quatrième essai : phrases repérées par type. Affiche des décomptes, jamais les phrases.

Usage : python -m entrainement.mesure_cible MESURE.jsonl SORTIE.json REFERENCE.js VARIANTE.js [VARIANTE.js …]
"""
import json
import sys
from pathlib import Path

from entrainement.decision import verdict_mesure
from entrainement.inference import analyser, charger_modele


def compter_types(modele, lignes):
    n = {}
    for l in lignes:
        if not l["rejets"]:
            c = n.setdefault(l["type"], [0, 0])
            c[0] += analyser(modele, l["texte"], "non_precise")["teinte"] != "aucune"
            c[1] += 1
    return dict(sorted(n.items()))


def main(mesure, sortie, reference, *variantes):
    lignes = [json.loads(l) for l in Path(mesure).read_text(encoding="utf-8").splitlines()]
    r = {"reference": compter_types(charger_modele(reference), lignes)}
    for v in variantes:
        n = compter_types(charger_modele(v), lignes)
        r[Path(v).stem] = {"types": n, "accepte": verdict_mesure(r["reference"], n)}
    texte = json.dumps(r, ensure_ascii=False)
    Path(sortie).write_text(texte + "\n", encoding="utf-8", newline="\n")
    for nom, v in r.items():
        print(nom, v)


if __name__ == "__main__":
    main(*sys.argv[1:])
