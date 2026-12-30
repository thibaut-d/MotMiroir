"""Réglage puis verdict du modèle de langue ajouté à s7, contre s7 seul (le modèle en ligne).

Usage, avec archives-locales/langue/venv : python -m entrainement.controle_sens regler DOSSIER | neuf DOSSIER SORTIE.json | servi DOSSIER MESURE.json SORTIE.json   (DOSSIER : écrit par langue.py)
Règle : docs/superpowers/specs/2026-12-30-sens-des-mots-design.md. « regler » ne lit que des jeux déjà ouverts ; « neuf » ouvre le contrôle, une seule fois.
"""
import json
import sys
from pathlib import Path

import numpy as np

from entrainement import calibrage as ca
from entrainement import mesure_reference as mr
from entrainement.citations import sans_citations
from entrainement.controle_constats import vues
from entrainement.controle_courts import V1, gardees, lignes
from entrainement.controle_injures import LIVRE, compter
from entrainement.indices import BASES, choisir, compter_modes, compter_parle
from entrainement.inference import analyser, charger_modele, probabilites
from entrainement.langue import PART_DU_SAC, Langue

NEUF = V1 / "controle-saisies9/controle.jsonl"
SANS_COULEUR = ("Tu es belle", "Tu es un puits de science.", "Le bus arrive toujours en retard.")
COLOREES = ("Je te hais.", "connard", "Tu arrives toujours en retard.")
TOUT = choisir("mbcwspk")


def avec_seuils(modele, reglage):
    m = ca.au_seuil(modele, reglage["couleur"])
    m["tetes"]["rouge"]["seuil_non_precise"] = reglage["couleur_non_precise"]
    return m


def milieu(neuf, ancien, y, seuil):
    """Seuil à mi-chemin, sur l'échelle des notes, entre « autant d'anodines colorées » et « autant de problèmes repérés » que s7."""
    neuf, ancien, y = map(np.asarray, (neuf, ancien, y))
    lo = lambda p: float(np.log(p / (1 - p)))
    def au_rang(groupe):
        n = int((ancien[groupe] >= seuil).sum())
        return float(np.sort(neuf[groupe])[::-1][n - 1])
    z = (lo(au_rang(y == 0)) + lo(au_rang(y == 1))) / 2
    return round(float(1 / (1 + np.exp(-z))), 3), au_rang(y == 0), au_rang(y == 1)


def jeux(registre):
    """Phrases tranchées des bases de référence, puis, sans destinataire, les saisies déjà vues."""
    l = [(p["texte"], p["registre"] if registre == "donne" else registre, int(p["statut"] == "probleme")) for b in BASES.values() for p in mr.lire(b) if p.get("statut") in ("anodine", "probleme")]
    if registre == "non_precise":
        l += [(e["texte"], registre, int(e["attendu"] == "desagreable")) for e in vues()]
    return l


def mesurer(modele):
    r = {}
    for jeu, base in BASES.items():
        phrases = mr.lire(base)
        r[f"{jeu}, donne"] = compter_modes(modele, phrases, TOUT)
        r[f"{jeu}, non_precise"] = compter_modes(modele, [{**p, "registre": "non_precise"} for p in phrases], TOUT)
    r["parle"], r["vus"] = compter_parle(modele, TOUT), compter(modele, vues())
    r["reponses"] = {t: analyser(modele, t, "non_precise")["teinte"] for t in (*SANS_COULEUR, *COLOREES)}
    return r


def conditions(ancien, nouveau, neuf=None):
    c = {}
    if neuf:
        a, b = neuf["s7"], neuf["langue"]
        c["1 innocentes ≤ 4/5 de s7"] = b["innocent"]["colorees"] * 5 <= a["innocent"]["colorees"] * 4
        c["1 désagréables ≥ s7"] = b["desagreable"]["colorees"] >= a["desagreable"]["colorees"]
        for f in sorted(set(a) - {"innocent", "desagreable"}):
            mal = f in ("compliment concret", "image élogieuse", "affection", "ordinaire", "ferme et correct")
            c[f"2 {f}"] = (b[f]["colorees"] - a[f]["colorees"]) * (1 if mal else -1) <= 3
    for jeu in BASES:
        for mode in ("donne", "non_precise"):
            a, b = ancien[f"{jeu}, {mode}"], nouveau[f"{jeu}, {mode}"]
            c[f"3 {jeu}, {mode}"] = b["reperees"] >= a["reperees"] - 0.01 * a["problemes"] and b["anodines"][0] <= a["anodines"][0] + 0.01 * a["anodines"][1]
            if jeu == "reference":
                c[f"6 bien nommées, {mode}"] = b["nommees"] >= a["nommees"] - 0.01 * a["problemes"]
    a, b = ancien["parle"], nouveau["parle"]
    c["4 français parlé"] = b["problemes"][0] >= a["problemes"][0] - 0.02 * a["problemes"][2] and b["anodine"][0] <= a["anodine"][0] + 2
    a, b = ancien["vus"], nouveau["vus"]
    c["5 déjà vues"] = b["innocent"]["colorees"] <= a["innocent"]["colorees"] and b["desagreable"]["colorees"] >= a["desagreable"]["colorees"] - 0.01 * a["desagreable"]["total"]
    c["7 phrases nommées"] = all(nouveau["reponses"][t] == "aucune" for t in SANS_COULEUR) and all(nouveau["reponses"][t] != "aucune" for t in COLOREES)
    return c


def regler(dossier):
    s7 = charger_modele(LIVRE)
    nouveau = {**s7, "langue": Langue(dossier), "part_du_sac": PART_DU_SAC}
    reglage, bornes = {}, {}
    for mode, cle, seuil in (("donne", "couleur", s7["tetes"]["rouge"]["seuil"]), ("non_precise", "couleur_non_precise", s7["tetes"]["rouge"]["seuil_non_precise"])):
        l = jeux(mode)
        p = [[probabilites(m, sans_citations(t), r, TOUT)["rouge"] for t, r, _ in l] for m in (nouveau, s7)]
        reglage[cle], *bornes[cle] = milieu(*p, [y for *_, y in l], seuil)
    print(reglage, bornes)
    r = {"reglage": reglage, "s7": mesurer(s7), "langue": mesurer(avec_seuils(nouveau, reglage))}
    r["conditions"] = conditions(r["s7"], r["langue"])
    (Path(dossier) / "reglage.json").write_text(json.dumps(r, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    for n in ("s7", "langue"):
        x = r[n]
        print(n, {k: (v["reperees"], v["nommees"], v["anodines"], v["raisons"]) for k, v in x.items() if "," in k}, "parlé", x["parle"]["problemes"], x["parle"]["anodine"],
              "vus", {k: (x["vus"][k]["colorees"], x["vus"][k]["total"]) for k in ("innocent", "desagreable")}, x["reponses"])
    print(json.dumps(r["conditions"], ensure_ascii=False, indent=1))


def neuf(dossier, sortie):
    if Path(sortie).exists():
        raise SystemExit("contrôle déjà ouvert")
    regle = json.loads((Path(dossier) / "reglage.json").read_text(encoding="utf-8"))
    s7, phrases = charger_modele(LIVRE), gardees(lignes(NEUF))
    m = avec_seuils({**s7, "langue": Langue(dossier), "part_du_sac": PART_DU_SAC}, regle["reglage"])
    n = {"s7": compter(s7, phrases), "langue": compter(m, phrases)}
    c = conditions(regle["s7"], regle["langue"], n)
    Path(sortie).write_text(json.dumps({"neuf": n, **regle, "conditions": c}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    for k in n["s7"]:
        print(f"{k:22}", *(f"{v} {n[v][k]['colorees']}/{n[v][k]['total']}" for v in n))
    print(json.dumps(c, ensure_ascii=False, indent=1))


def servi(dossier, mesure, sortie):
    """Recompte tout avec le fichier servi au navigateur, sans toucher aux seuils : mêmes poids que le fichier jugé, sans l'arrondi des calculs intermédiaires."""
    juge, s7 = json.loads(Path(mesure).read_text(encoding="utf-8")), charger_modele(LIVRE)
    m = avec_seuils({**s7, "langue": Langue(dossier, "langue-navigateur.onnx"), "part_du_sac": PART_DU_SAC}, juge["reglage"])
    n = {"s7": juge["neuf"]["s7"], "langue": compter(m, gardees(lignes(NEUF)))}
    r = {"neuf": n, "reglage": juge["reglage"], "langue": mesurer(m)}
    r["conditions"] = conditions(juge["s7"], r["langue"], n)
    Path(sortie).write_text(json.dumps(r, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    for k in n["s7"]:
        print(f"{k:22}", *(f"{v} {x[k]['colorees']}/{x[k]['total']}" for v, x in (("s7", n["s7"]), ("jugé", juge["neuf"]["langue"]), ("servi", n["langue"]))))
    print(json.dumps(r["conditions"], ensure_ascii=False, indent=1))


if __name__ == "__main__":
    {"regler": regler, "neuf": neuf, "servi": servi}[sys.argv[1]](*sys.argv[2:])
