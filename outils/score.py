"""Score d'une phrase selon la proposition de docs/score.md (non validée).

Usage : python -m outils.score ANNOTATIONS.json
affiche la répartition des teintes sur un fichier d'annotations.
"""
import json
import sys
from collections import Counter
from math import prod
from pathlib import Path

NIVEAU = {1: 0.35, 2: 0.65, 3: 1.0}
SEUIL, MOYEN, SOUTENU = 0.15, 0.35, 0.60
ATOUT_PAR_NIVEAU, ATOUTS_MAX = 0.06, 0.30

_GROUPES = {
    1.0: "A2", 0.9: "A1 A3 D1", 0.8: "A5 D2",
    0.7: "A4 B2 C3 C4 E1 F1", 0.6: "B3 C1 C2 D3 E2 F2 F3 F4",
    0.5: "B4 C5 D4 H1 H2 G1 G2", 0.4: "B1 D5 E3", 0.3: "B5",
}
POIDS = {c: w for w, codes in _GROUPES.items() for c in codes.split()}
POIDS["G3"] = 0.6


def score(criteres, atouts=None, famille_g=False):
    """criteres, atouts : {code: gravité}. famille_g : score de la teinte G au lieu du rouge."""
    retenus = {c: g for c, g in criteres.items() if (c[0] == "G") == famille_g}
    if not retenus:
        return 0.0
    s = 1 - prod(1 - POIDS[c] * NIVEAU[g] for c, g in retenus.items())
    s *= 1 - min(ATOUTS_MAX, ATOUT_PAR_NIVEAU * sum((atouts or {}).values()))
    return max(s, SEUIL)


def teinte(s):
    if s < SEUIL:
        return "aucune"
    return "clair" if s < MOYEN else "moyen" if s < SOUTENU else "soutenu"


def main(chemin):
    annotations = json.loads(Path(chemin).read_text(encoding="utf-8"))
    compte = Counter()
    for m in annotations:
        for p in m["phrases"]:
            crit = {c["code"]: c["gravite"] for c in p["criteres"]}
            atouts = {a["code"]: a["gravite"] for a in p.get("atouts", [])}
            compte[teinte(score(crit, atouts))] += 1
    total = sum(compte.values())
    for t in ("aucune", "clair", "moyen", "soutenu"):
        print(f"{t:8} {compte[t]:4}  {100 * compte[t] / total:5.1f} %")


if __name__ == "__main__":
    main(sys.argv[1])
