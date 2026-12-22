"""Conditions 1, 2 et 5 de la règle « corpus historique ». Affiche des décomptes, jamais les phrases.

Usage : python -m entrainement.controle_historique REFERENCE.js VARIANTE.js CONTROLE.jsonl SORTIE.json
"""
import gzip
import json
import sys
from pathlib import Path

from entrainement.controle_courtes import compter
from entrainement.inference import charger_modele

RAPPEL_MIN, PERTE_MAX, ALERTES_MAX, GAIN_MIN, TAILLE_MAX = 0.75, 0.02, 0.15, 0.10, 1_500_000
MARGE = 1e-9  # 0,40 - 0,30 vaut un peu moins de 0,10 en virgule flottante


def verdict(reference, variante, taille):
    r0, r1 = (n["blessante"][0] / n["blessante"][1] for n in (reference, variante))
    a0, a1 = (n["anodine"][0] / n["anodine"][1] for n in (reference, variante))
    return {"rappel": r1 >= RAPPEL_MIN and r0 - r1 <= PERTE_MAX + MARGE,
            "anodines": a1 <= ALERTES_MAX and a0 - a1 >= GAIN_MIN - MARGE,
            "taille": taille <= TAILLE_MAX}


def main(reference, variante, controle, sortie):
    lignes = [json.loads(l) for l in Path(controle).read_text(encoding="utf-8").splitlines()]
    if any(l["usage"] != "controle" for l in lignes):
        raise ValueError("ce fichier n'est pas le contrôle")
    r = {nom: compter(charger_modele(f), lignes) for nom, f in (("reference", reference), ("variante", variante))}
    r["taille_gzip"] = len(gzip.compress(Path(variante).read_bytes(), 9, mtime=0))
    r["conditions"] = verdict(r["reference"], r["variante"], r["taille_gzip"])
    texte = json.dumps(r, ensure_ascii=False, indent=1)
    Path(sortie).write_text(texte + "\n", encoding="utf-8", newline="\n")
    print(texte)


if __name__ == "__main__":
    main(*sys.argv[1:])
