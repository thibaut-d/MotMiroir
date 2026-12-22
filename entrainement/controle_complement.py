"""Conditions 4 à 7 de la règle « complément de la base ». Affiche des décomptes, jamais les phrases.

Usage : python -m entrainement.controle_complement REFERENCE.js VARIANTE.js HISTORIQUE.jsonl FICTIF.jsonl SORTIE.json
"""
import gzip
import json
import sys
from pathlib import Path

from entrainement.controle_courtes import compter
from entrainement.controle_historique import MARGE, verdict
from entrainement.inference import charger_modele

ECART_MAX = 0.05


def verdict_fictif(reference, variante):
    """Aucun type ne recule de plus de 5 points, en repérage comme en fausses alertes."""
    def part(r, t, g):
        return r[t][g][0] / r[t][g][1]
    return all(part(reference, t, "blessante") - part(variante, t, "blessante") <= ECART_MAX + MARGE
               and part(variante, t, "anodine") - part(reference, t, "anodine") <= ECART_MAX + MARGE for t in reference)


def main(reference, variante, historique, fictif, sortie):
    lots = [[json.loads(l) for l in Path(f).read_text(encoding="utf-8").splitlines()] for f in (historique, fictif)]
    if any(l["usage"] != "controle" for lot in lots for l in lot):
        raise ValueError("ce fichier n'est pas un contrôle")
    r = {}
    for nom, f in (("reference", reference), ("variante", variante)):
        m = charger_modele(f)
        r[nom] = {"historique": compter(m, lots[0], "non_precise"),
                  "fictif": {t: compter(m, [l for l in lots[1] if l["type"] == t], "non_precise") for t in ("question", "longue")}}
    r["taille_gzip"] = len(gzip.compress(Path(variante).read_bytes(), 9, mtime=0))
    r["conditions"] = {**verdict(r["reference"]["historique"], r["variante"]["historique"], r["taille_gzip"]),
                       "types": verdict_fictif(r["reference"]["fictif"], r["variante"]["fictif"])}
    texte = json.dumps(r, ensure_ascii=False, indent=1)
    Path(sortie).write_text(texte + "\n", encoding="utf-8", newline="\n")
    print(texte)


if __name__ == "__main__":
    main(*sys.argv[1:])
