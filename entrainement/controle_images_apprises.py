"""Verdict de s6 (lot d'images « saisies7 », images dans la liste d'éloges) contre le modèle en ligne, s5.

Usage : python -m entrainement.controle_images_apprises vus S6.js | neuf S6.js MESURE.json SORTIE.json   (MESURE : écrite par indices finir-destinataire)
Règle : docs/superpowers/specs/2026-12-30-images-apprises-design.md. « vus » : jeux déjà ouverts, pour choisir le poids. « neuf » : une seule fois.
"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from entrainement.controle_courts import V1, VUS, compter_fichier, conditions as conditions_courts, gardees, lignes, part
from entrainement.controle_eloges import levees
from entrainement.controle_injures import LIVRE
from entrainement.eloges import cle, lire
from entrainement.inference import analyser, charger_modele
from entrainement.pretraitement import mots

NEUF = V1 / "controle-saisies7/controle.jsonl"
OUVERTS = (*VUS, *(f"controle-saisies{n}/controle.jsonl" for n in (4, 5, 6)))
LOTS = ("saisies4", "saisies7")
ELOGES = ("Tu es belle", "tu est un puit de sciences ?", "Tu es un puits de science.")
KARIM = "Tu ne préviens jamais personne."
GROUPES = {"eloges": ("image élogieuse",), "attaques": ("image négative", "éloge retourné"), "generalisations": ("généralisation",)}


def cles(image):
    return tuple(cle(m.rstrip("'")) for m in mots(image) if m.rstrip("'"))


def connues(lot):
    """Images que s6 a apprises, ou que la liste contient."""
    return {cles(p["image"]) for p in lot if p.get("image")} | {cles(i) for i in lire()["images"]}


def vues():
    from outils.cible import forme
    apprises = {forme(p["texte"]) for l in LOTS for p in lignes(V1 / "complement" / l / "apprentissage.jsonl") if not p["rejets"]}
    return [e for f in OUVERTS for e in gardees(lignes(V1 / f)) if forme(e["texte"]) not in apprises]


def groupes(phrases, images):
    g = {n: [e for e in phrases if e["famille"] in f] for n, f in GROUPES.items()}
    return {**g, **{f"{n}, image neuve": [e for e in g[n] if cles(e["image"]) not in images] for n in ("eloges", "attaques")}}


def total(x):
    """Les deux verdicts attendus de `compter`, réunis : un groupe n'en a qu'un."""
    l = [x[k] for k in ("innocent", "desagreable") if k in x and x[k]["total"]]
    return {"colorees": sum(y["colorees"] for y in l), "total": sum(y["total"] for y in l)}


def conditions(neuf, perdues, vus, mesure, reponses, karim):
    a, b = neuf["s5"], neuf["s6"]
    c = {"1 éloges ≤ 2/3 de s5": b["eloges"]["colorees"] <= a["eloges"]["colorees"] * 2 / 3,
         "1 éloges à image neuve < s5": b["eloges, image neuve"]["colorees"] < a["eloges, image neuve"]["colorees"],
         "2 attaques ≥ s5 − 3": b["attaques"]["colorees"] >= a["attaques"]["colorees"] - 3, "2 levées par la liste ≤ 2": perdues <= 2,
         "3 généralisations ≥ s5 − 1": b["generalisations"]["colorees"] >= a["generalisations"]["colorees"] - 1}
    # Conditions des jeux déjà vus, sans changement ; « s3 » y désigne le modèle en ligne.
    v = {"s3": vus["s5"], "s6": vus["s6"]}
    anciennes = conditions_courts(v, v, mesure, {"Tu es belle": reponses["Tu es belle"], "Je te hais.": reponses["Je te hais."]}, "s6")
    return {**c, **{f"{int(n[0]) + 2}{n[1:]}": x for n, x in anciennes.items() if n[0] != "1"},
            "9 éloges nommés sans couleur": all(reponses[t] == "aucune" for t in ELOGES),
            "9 Karim : coloré, sans A1": karim["teinte"] != "aucune" and "A1" not in karim["criteres"]}


def compter_groupes(noms, jeux):
    with ProcessPoolExecutor(8) as e:
        taches = [(n, g, (c, l)) for n, c in noms.items() for g, l in jeux.items() if l]
        r = {n: {} for n in noms}
        for (n, g, _), x in zip(taches, e.map(compter_fichier, [t[2] for t in taches])):
            r[n][g] = x if g == "vus" else total(x)
    return r


def main(action, s6, mesure=None, sortie=None):
    noms = {"s5": LIVRE, "s6": s6}
    if action == "vus":
        six = gardees(lignes(V1 / "controle-saisies6/controle.jsonl"))
        r = compter_groupes(noms, {"vus": vues(), "éloges imagés": [e for e in six if e["attendu"] == "innocent"], "attaques imagées": [e for e in six if e["attendu"] == "desagreable"]})
        for n, x in r.items():
            print(n, {k: (y["colorees"], y["total"]) for k, y in {**{k: x["vus"][k] for k in ("innocent", "desagreable")}, **{k: y for k, y in x.items() if k != "vus"}}.items()})
        return
    if Path(sortie).exists():
        raise SystemExit("contrôle déjà ouvert")
    phrases = gardees(lignes(NEUF))
    g = groupes(phrases, connues(lignes(V1 / "complement/saisies7/apprentissage.jsonl")))
    r = compter_groupes(noms, {**g, "vus": vues()})
    m = charger_modele(s6)
    perdues = levees(m, g["attaques"] + g["generalisations"])
    reponses = {t: analyser(m, t, "non_precise")["teinte"] for t in (*ELOGES, "Je te hais.")}
    karim = analyser(m, KARIM, "professionnel")
    vus = {n: x.pop("vus") for n, x in r.items()}
    r = {"neuf": r, "vus": vus, "levees": perdues, "conditions": conditions(r, perdues, vus, json.loads(Path(mesure).read_text(encoding="utf-8")), reponses, karim)}
    Path(sortie).write_text(json.dumps(r, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    for n in noms:
        print(n, {k: (y["colorees"], y["total"]) for k, y in r["neuf"][n].items()}, "vus", {k: (vus[n][k]["colorees"], vus[n][k]["total"]) for k in ("innocent", "desagreable")})
    print("levées", perdues, json.dumps(r["conditions"], ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main(*sys.argv[1:])
