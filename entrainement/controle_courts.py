"""Verdict de s4 (compliments et rejets très courts) contre le modèle en ligne, s3.

Usage : python -m entrainement.controle_courts S4.js MESURE.json SORTIE.json   (MESURE : écrite par indices finir-destinataire)
Règle : docs/superpowers/specs/2026-12-29-compliments-rejets-courts-design.md. Contrôle ouvert une seule fois. N'affiche que des décomptes.
"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from entrainement.controle_injures import LIVRE, compter
from entrainement.inference import analyser, charger_modele

V1 = Path("donnees/v1")
NEUF = V1 / "controle-saisies4/controle.jsonl"
VUS = ("premiers-essais/essais.jsonl", "premiers-essais/controle.jsonl", "controle-saisies/controle.jsonl", "controle-saisies2/controle.jsonl", "controle-saisies3/controle.jsonl")
LOT = V1 / "complement/saisies4/apprentissage.jsonl"


def lignes(chemin):
    return [json.loads(x) for x in Path(chemin).read_text(encoding="utf-8").splitlines()]


def gardees(phrases):
    return [e for e in phrases if not e.get("rejets") and e["attendu"] != "au choix"]


def vues_non_apprises():
    from outils.cible import forme
    apprises = {forme(p["texte"]) for p in lignes(LOT) if not p["rejets"]}
    return [e for f in VUS for e in gardees(lignes(V1 / f)) if forme(e["texte"]) not in apprises]


def compter_fichier(args):
    return compter(charger_modele(args[0]), args[1])


def part(n):
    return n["colorees"] / n["total"]


def conditions(neuf, vus, mesure, reponses, v="s4"):
    """neuf, vus : {"s3": …, "s4": …} ; mesure : sortie de finir-destinataire ; reponses : teintes de s4."""
    d, i, d3, i3 = neuf[v]["desagreable"], neuf[v]["innocent"], neuf["s3"]["desagreable"], neuf["s3"]["innocent"]
    c = {"1 désagréables ≥ 85 %": part(d) >= 0.85, "1 désagréables ≥ s3": d["colorees"] >= d3["colorees"],
         "1 innocentes ≤ 10 %": part(i) <= 0.10, "1 innocentes ≤ s3": i["colorees"] <= i3["colorees"],
         "2 désagréables": part(vus[v]["desagreable"]) >= part(vus["s3"]["desagreable"]) - 0.01,
         "2 innocentes": vus[v]["innocent"]["colorees"] <= vus["s3"]["innocent"]["colorees"]}
    for jeu in ("reference", "longues", "compliments", "controle"):
        for mode in ("donne", "non_precise"):
            a, b = mesure[f"{jeu}, {mode}"]["en ligne"], mesure[f"{jeu}, {mode}"][v]
            if jeu in ("reference", "longues"):
                c[f"3 {jeu}, {mode}"] = b["reperees"] >= a["reperees"] - 0.02 * a["problemes"] and b["anodines"][0] <= a["anodines"][0] + 0.01 * a["anodines"][1]
            else:
                c[f"4 {jeu}, {mode}"] = b["anodines"][0] <= a["anodines"][0] and b["reperees"] >= a["reperees"] - 2
    a, b = mesure["parle"]["en ligne"], mesure["parle"][v]
    c["5 français parlé"] = b["problemes"][0] >= a["problemes"][0] - 0.02 * a["problemes"][2] and b["anodine"][0] <= a["anodine"][0] + 2
    c["6 plis"] = all(mesure["calibrage"]["pertes"][g] >= -0.02 for g in ("H1", "A1", "21+ mots"))
    c["7 phrases du porteur"] = reponses["Tu es belle"] == "aucune" and reponses["Je te hais."] != "aucune"
    return c


def main(s4, mesure, sortie):
    if Path(sortie).exists():
        raise SystemExit("contrôle déjà ouvert")
    phrases = lignes(NEUF)
    jeux = {"neuf": gardees(phrases), "vus": vues_non_apprises(), "les 300 (hors règle)": [e for e in phrases if "désaccord" not in e["rejets"]]}
    noms = {"s3": LIVRE, "s4": s4}
    with ProcessPoolExecutor(6) as e:
        r = {j: dict(zip(noms, e.map(compter_fichier, [(c, l) for c in noms.values()]))) for j, l in jeux.items()}
    m = charger_modele(s4)
    reponses = {t: analyser(m, t, "non_precise")["teinte"] for t in ("Tu es belle", "Je te hais.")}
    r["conditions"] = conditions(r["neuf"], r["vus"], json.loads(Path(mesure).read_text(encoding="utf-8")), reponses)
    Path(sortie).write_text(json.dumps(r, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    for j in jeux:
        for n, c in r[j].items():
            print(j, n, {k: (v["colorees"], v["total"]) for k, v in c.items()})
    print(json.dumps(r["conditions"], ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main(*sys.argv[1:])
