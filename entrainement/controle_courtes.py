"""Conditions 1 et 2 de la règle « phrases courtes » : référence et variante sur le contrôle.

Usage : python -m entrainement.controle_courtes REFERENCE.js VARIANTE.js CONTROLE.jsonl SORTIE.json
Affiche des décomptes, jamais les phrases.
"""
import json
import sys
from pathlib import Path

from entrainement.inference import analyser, charger_modele

RAPPEL_MIN, GAIN_MIN, ALERTES_MAX = 0.75, 0.15, 0.10


def compter(modele, lignes, registre=None):
    """{groupe: [colorées, total]} sur les phrases retenues."""
    n = {"blessante": [0, 0], "anodine": [0, 0]}
    for l in lignes:
        if not l["rejets"]:
            n[l["groupe"]][1] += 1
            n[l["groupe"]][0] += analyser(modele, l["texte"], registre or l["registre"])["teinte"] != "aucune"
    return n


def verdict(reference, variante):
    avant, apres = (n["blessante"][0] / n["blessante"][1] for n in (reference, variante))
    return {"rappel": apres >= RAPPEL_MIN and apres - avant >= GAIN_MIN,
            "anodines": variante["anodine"][0] / variante["anodine"][1] <= ALERTES_MAX}


def main(reference, variante, controle, sortie):
    lignes = [json.loads(l) for l in Path(controle).read_text(encoding="utf-8").splitlines()]
    if any(l["usage"] != "controle" for l in lignes):
        raise ValueError("ce fichier n'est pas le contrôle")
    modeles = {"reference": charger_modele(reference), "variante": charger_modele(variante)}
    r = {nom: {"non_precise": compter(m, lignes, "non_precise"), "registre_fourni": compter(m, lignes)}
         for nom, m in modeles.items()}
    r["conditions"] = verdict(r["reference"]["non_precise"], r["variante"]["non_precise"])
    texte = json.dumps(r, ensure_ascii=False, indent=1)
    Path(sortie).write_text(texte + "\n", encoding="utf-8", newline="\n")
    print(texte)


if __name__ == "__main__":
    main(*sys.argv[1:])
