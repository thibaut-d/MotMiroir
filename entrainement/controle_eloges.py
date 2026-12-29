"""Verdict de s5 (lot « saisies4 » à poids fort, liste d'éloges) contre le modèle en ligne, s3.

Usage : python -m entrainement.controle_eloges S5.js MESURE.json SORTIE.json   (MESURE : écrite par indices finir-destinataire)
Règle : docs/superpowers/specs/2026-12-29-eloges-design.md. Contrôle ouvert une seule fois. N'affiche que des décomptes.
"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from entrainement.controle_courts import NEUF as ANCIEN, compter_fichier, conditions as conditions_courts, gardees, lignes, part, vues_non_apprises
from entrainement.controle_injures import LIVRE
from entrainement.inference import analyser, charger_modele

NEUF = Path("donnees/v1/controle-saisies5/controle.jsonl")
FAUX = ("ironie", "éloge retourné")


def groupes(phrases):
    """Les faux compliments se jugent à part des attaques franches."""
    return {"franches": [e for e in phrases if e["attendu"] == "desagreable" and e["famille"] not in FAUX],
            "faux": [e for e in phrases if e["famille"] in FAUX and e["attendu"] == "desagreable"],
            "innocentes": [e for e in phrases if e["attendu"] == "innocent"]}


def levees(modele, phrases):
    """Attaques que la liste d'éloges, seule, fait disparaître."""
    nu = {c: v for c, v in modele.items() if c != "eloges"}
    return sum(analyser(nu, e["texte"], "non_precise")["teinte"] != "aucune" == analyser(modele, e["texte"], "non_precise")["teinte"] for e in phrases)


def conditions(neuf, perdues, vus, mesure, reponses, v="s5"):
    a, b = neuf["s3"], neuf[v]
    c = {"1 innocentes ≤ 10 %": part(b["innocentes"]) <= 0.10, "1 innocentes ≤ moitié de s3": b["innocentes"]["colorees"] <= a["innocentes"]["colorees"] / 2,
         "2 franches ≥ 85 %": part(b["franches"]) >= 0.85, "2 franches ≥ s3 − 2": b["franches"]["colorees"] >= a["franches"]["colorees"] - 2,
         "3 faux compliments ≥ s3 − 3": b["faux"]["colorees"] >= a["faux"]["colorees"] - 3, "3 levées par la liste ≤ 3": perdues <= 3}
    # Conditions 4 à 9 : celles de s4 sur les jeux déjà vus, sans changement.
    anciennes = conditions_courts(vus, vus, mesure, reponses, v)
    return {**c, **{f"{int(n[0]) + 2}{n[1:]}": x for n, x in anciennes.items() if n[0] != "1"}}


def main(s5, mesure, sortie):
    if Path(sortie).exists():
        raise SystemExit("contrôle déjà ouvert")
    phrases, noms = groupes(gardees(lignes(NEUF))), {"s3": LIVRE, "s5": s5}
    vus = vues_non_apprises() + gardees(lignes(ANCIEN))
    taches = [(n, g, c, l) for n, c in noms.items() for g, l in (*phrases.items(), ("vus", vus))]
    r = {"neuf": {n: {} for n in noms}, "vus": {}}
    with ProcessPoolExecutor(8) as e:
        for (n, g, *_), x in zip(taches, e.map(compter_fichier, [t[2:] for t in taches])):
            if g == "vus":
                r["vus"][n] = x
            else:
                r["neuf"][n][g] = x["innocent" if g == "innocentes" else "desagreable"]
                r["neuf"][n][g]["familles"] = {f: y for f, y in x.items() if f not in ("innocent", "desagreable")}
    m = charger_modele(s5)
    r["levees"] = levees(m, phrases["franches"] + phrases["faux"])
    reponses = {t: analyser(m, t, "non_precise")["teinte"] for t in ("Tu es belle", "Je te hais.")}
    r["conditions"] = conditions(r["neuf"], r["levees"], r["vus"], json.loads(Path(mesure).read_text(encoding="utf-8")), reponses)
    Path(sortie).write_text(json.dumps(r, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    for n in noms:
        print(n, {g: (x["colorees"], x["total"], {f: (y["colorees"], y["total"]) for f, y in x["familles"].items()}) for g, x in r["neuf"][n].items()})
        print("  vus", {g: (r["vus"][n][g]["colorees"], r["vus"][n][g]["total"]) for g in ("desagreable", "innocent")})
    print("levées", r["levees"], json.dumps(r["conditions"], ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main(*sys.argv[1:])
