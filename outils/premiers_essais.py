"""Ce que tape un visiteur au premier essai : insultes seules, abrégées ou masquées, et mots innocents. Réglage « non précisé ».

Usage : python -m outils.premiers_essais [NOM=MODELE.js …]   (le modèle livré est toujours mesuré)
Avertissement : essais.jsonl cite de vraies injures. Ces mots serviront à améliorer le modèle : c'est une liste de contrôle, pas une mesure de généralisation.
"""
import json
import sys
from pathlib import Path

from entrainement.inference import analyser, charger_modele

ESSAIS, LIVRE = Path("donnees/v1/premiers-essais/essais.jsonl"), "app/modele-donnees.js"


def lire():
    return [json.loads(l) for l in ESSAIS.read_text(encoding="utf-8").splitlines()]


def mesurer(modele, essais):
    """{famille: [colorés, avec une raison, total, textes mal jugés]} ; les cas « au choix » ne comptent pas."""
    n = {}
    for e in essais:
        if e["attendu"] == "au choix":
            continue
        r = analyser(modele, e["texte"], "non_precise")
        coloree = r["teinte"] != "aucune"
        c = n.setdefault((e["attendu"], e["famille"]), [0, 0, 0, []])
        c[0] += coloree
        c[1] += bool(r["criteres"])
        c[2] += 1
        if coloree != (e["attendu"] == "desagreable"):
            c[3].append(e["texte"])
    return n


def main(*modeles):
    for nom, chemin in (("en ligne", LIVRE), *(m.split("=", 1) for m in modeles)):
        n = mesurer(charger_modele(chemin), lire())
        for sens in ("desagreable", "innocent"):
            l = [c for (s, _), c in n.items() if s == sens]
            print(f"{nom}, {sens} : colorés {sum(c[0] for c in l)}, avec une raison {sum(c[1] for c in l)}, sur {sum(c[2] for c in l)}")
        for (sens, famille), c in n.items():
            print(f"  {famille} : {c[0]} colorés, {c[1]} avec une raison, sur {c[2]}")


if __name__ == "__main__":
    main(*sys.argv[1:])
