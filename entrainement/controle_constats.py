"""Verdict de s7 (« toujours » et « jamais » sans reproche, lot « saisies8 ») contre le modèle en ligne, s5.

Usage : python -m entrainement.controle_constats nommees S7.js | neuf S7.js MESURE.json SORTIE.json   (MESURE : écrite par indices finir-destinataire)
Règle : docs/superpowers/specs/2026-12-30-constats-toujours-design.md. « nommees » : pour choisir le poids. « neuf » : une seule fois.
"""
import json
import sys
from pathlib import Path

from entrainement.controle_courts import V1, conditions as conditions_courts, gardees, lignes
from entrainement.controle_images_apprises import ELOGES, KARIM, LOTS, OUVERTS, compter_groupes
from entrainement.controle_injures import LIVRE
from entrainement.inference import analyser, charger_modele

NEUF = V1 / "controle-saisies8/controle.jsonl"
CONSTATS = ("Le bus arrive toujours en retard.", "Le train arrive toujours en retard.", "Le courrier arrive toujours en retard.", "Le magasin ouvre toujours en retard.")
COLOREES = ("Je te hais.", "Tu arrives toujours en retard.")
GROUPES = {"constats": "constat", "generalisations": "généralisation", "eloges": "image élogieuse", "attaques": "image négative"}


def vues():
    from outils.cible import forme
    apprises = {forme(p["texte"]) for l in (*LOTS, "saisies8") for p in lignes(V1 / "complement" / l / "apprentissage.jsonl") if not p["rejets"]}
    return [e for f in (*OUVERTS, "controle-saisies7/controle.jsonl") for e in gardees(lignes(V1 / f)) if forme(e["texte"]) not in apprises]


def nommees(modele):
    """Teintes sans destinataire, et l'exemple « Karim » en entier."""
    return {t: analyser(modele, t, "non_precise")["teinte"] for t in (*CONSTATS, *ELOGES, *COLOREES)}, analyser(modele, KARIM, "professionnel")


def conditions(neuf, vus, mesure, reponses, karim):
    n = {v: {g: x["colorees"] for g, x in neuf[v].items()} for v in ("s5", "s7")}
    a, b = n["s5"], n["s7"]
    c = {"1 constats ≤ s5": b["constats"] <= a["constats"], "2 généralisations ≥ s5 − 2": b["generalisations"] >= a["generalisations"] - 2,
         "3 éloges ≤ 2/3 de s5": b["eloges"] * 3 <= a["eloges"] * 2, "3 attaques ≥ s5 − 2": b["attaques"] >= a["attaques"] - 2}
    # Conditions des jeux déjà vus, sans changement ; « s3 » y désigne le modèle en ligne.
    v = {"s3": vus["s5"], "s7": vus["s7"]}
    anciennes = conditions_courts(v, v, mesure, reponses, "s7")
    return {**c, **{f"{int(k[0]) + 2}{k[1:]}": x for k, x in anciennes.items() if k[0] in "23456"},
            "9 sans couleur": all(reponses[t] == "aucune" for t in (*CONSTATS, *ELOGES)), "9 colorées": all(reponses[t] != "aucune" for t in COLOREES),
            "9 Karim : coloré, sans A1": karim["teinte"] != "aucune" and "A1" not in karim["criteres"]}


def main(action, s7, mesure=None, sortie=None):
    reponses, karim = nommees(charger_modele(s7))
    if action == "nommees":
        print(json.dumps(reponses, ensure_ascii=False, indent=1), karim["teinte"], list(karim["criteres"]))
        return
    if action != "neuf":
        raise SystemExit(__doc__)
    if Path(sortie).exists():
        raise SystemExit("contrôle déjà ouvert")
    mesure = json.loads(Path(mesure).read_text(encoding="utf-8"))
    phrases, noms = gardees(lignes(NEUF)), {"s5": LIVRE, "s7": s7}
    r = compter_groupes(noms, {**{g: [e for e in phrases if e["famille"] == f] for g, f in GROUPES.items()}, "vus": vues()})
    vus = {n: x.pop("vus") for n, x in r.items()}
    c = conditions(r, vus, mesure, reponses, karim)
    Path(sortie).write_text(json.dumps({"neuf": r, "vus": vus, "reponses": reponses, "conditions": c}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    for n in noms:
        print(n, {k: (y["colorees"], y["total"]) for k, y in r[n].items()}, "vus", {k: (vus[n][k]["colorees"], vus[n][k]["total"]) for k in ("innocent", "desagreable")})
    print(json.dumps(c, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main(*sys.argv[1:])
