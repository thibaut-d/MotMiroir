"""Réglage puis verdict du CamemBERT figé (langue_francaise.py) contre la version en ligne, « Deux vitesses ».

Usage, avec archives-locales/langue/venv : python -m entrainement.controle_grand regler DOSSIER [SEUIL SEUIL_NON_PRECISE] | neuf DOSSIER SORTIE.json
DOSSIER : langue.onnx, jetons.json et tetes.json. Règle : docs/superpowers/specs/2026-12-31-modele-plus-gros-design.md.
« regler » ne lit que des jeux déjà ouverts ; « neuf » ouvre le contrôle 11, une seule fois.
Le contrôle 10, ouvert le 31 décembre 2026 avec un seuil à mi-chemin : mesure-grand.json.
"""
import json
import math
import sys
from pathlib import Path

from entrainement import banc, mesure_reference as mr
from entrainement.citations import sans_citations
from entrainement.controle_courts import V1, gardees, lignes
from entrainement.controle_injures import compter
from entrainement.controle_sens import COLOREES, SANS_COULEUR, TOUT, avec_seuils, jeux, mesurer, milieu
from entrainement.indices import BASES, compter_modes
from entrainement.inference import _colore, analyser, probabilites
from entrainement.langue import PART_DU_SAC, Langue

NEUF = V1 / "controle-saisies11/controle.jsonl"
CHEMIN = 0.75  # du côté qui réduit les fausses alertes ; 0,5 pour le contrôle 10
INNOCENTES = ("compliment concret", "image élogieuse", "affection", "ordinaire", "ferme et correct")


def lire_langue(dossier):
    l, notes = Langue(dossier), Path(dossier) / "notes.json"
    if notes.exists():
        l.notes = json.loads(notes.read_text(encoding="utf-8"))
    return l


def candidat(sac, l, reglage=None):
    m = {**sac, "langue": l, "part_du_sac": PART_DU_SAC, "raisons_melangees": True}
    if not reglage:
        return m
    m = avec_seuils(m, reglage)
    return {**m, "tetes": {n: {**{k: v for k, v in t.items() if k != "seuil_non_precise"}, "seuil": reglage["raisons"]}
                           if n != "rouge" and _colore(n) else t for n, t in m["tetes"].items()}}


def raisons(modele, phrases):
    """(désagréables avec une raison retenue par l'étiqueteur, raisons affichées en tout)"""
    bonnes = affichees = 0
    for p in phrases:
        c = [x for x in analyser(modele, p["texte"], "non_precise", TOUT)["criteres"] if _colore(x)]
        affichees += len(c)
        bonnes += p["attendu"] == "desagreable" and bool(set(c) & set(p["etiqueteur"]["criteres"]))
    return bonnes, affichees


def conditions(a, b, neuf=None):
    c = {}
    if neuf:
        x, y = neuf["en ligne"], neuf["candidat"]
        c["1 innocentes ≤ 3/4"] = y["innocent"]["colorees"] * 4 <= x["innocent"]["colorees"] * 3
        c["1 désagréables ≥"] = y["desagreable"]["colorees"] >= x["desagreable"]["colorees"]
        c["2 raisons retenues ≥"] = y["raisons"][0] >= x["raisons"][0]
        c["2 raisons affichées ≤ +5 %"] = y["raisons"][1] <= 1.05 * x["raisons"][1]
        for f in sorted(set(x) - {"innocent", "desagreable", "raisons"}):
            c[f"3 {f}"] = (y[f]["colorees"] - x[f]["colorees"]) * (1 if f in INNOCENTES else -1) <= 3
    for jeu in BASES:
        for mode in ("donne", "non_precise"):
            x, y = a[f"{jeu}, {mode}"], b[f"{jeu}, {mode}"]
            point = 0.01 * x["problemes"]
            c[f"4 {jeu}, {mode}"] = y["reperees"] >= x["reperees"] - point and y["nommees"] >= x["nommees"] - point and y["anodines"][0] <= x["anodines"][0] + 0.01 * x["anodines"][1]
    x, y = a["parle"], b["parle"]
    c["5 français parlé"] = y["problemes"][0] >= x["problemes"][0] - 0.02 * x["problemes"][2] and y["anodine"][0] <= x["anodine"][0] + 2
    x, y = a["vus"], b["vus"]
    c["5 déjà vues"] = y["innocent"]["colorees"] <= x["innocent"]["colorees"] + 2 and y["desagreable"]["colorees"] >= x["desagreable"]["colorees"] - 0.02 * x["desagreable"]["total"]
    c["6 phrases nommées"] = all(b["reponses"][t] == "aucune" for t in SANS_COULEUR) and all(b["reponses"][t] != "aucune" for t in COLOREES)
    return c


def entre(fausses, reperees):
    """Seuil à CHEMIN entre « autant d'anodines colorées » et « autant de problèmes repérés » que la version en ligne, sur l'échelle des notes."""
    a, b = (math.log(p / (1 - p)) for p in (fausses, reperees))
    return round(1 / (1 + math.exp(-(a + CHEMIN * (b - a)))), 3)


def regler(dossier, *imposes):
    """imposes : seuils de couleur, avec puis sans destinataire, quand le chemin aux trois quarts manque une condition sur les jeux ouverts."""
    vieux = banc.langue()
    ligne = banc.modes(vieux)["deux-vitesses"]
    sac, l = banc.charger_modele(banc.LIVRE), lire_langue(dossier)
    nu, reglage = candidat(sac, l), dict(zip(("couleur", "couleur_non_precise"), map(float, imposes)))
    for mode, cle, s in (("donne", "couleur", "seuil"), ("non_precise", "couleur_non_precise", "seuil_non_precise")):
        if imposes:
            break
        phrases = jeux(mode)
        p = [[probabilites(m, sans_citations(t), r, TOUT)["rouge"] for t, r, _ in phrases] for m in (nu, ligne)]
        _, fausses, reperees = milieu(*p, [y for *_, y in phrases], ligne["tetes"]["rouge"][s])
        reglage[cle] = entre(fausses, reperees)
        print(reglage, flush=True)
    base = mr.lire(BASES["reference"])
    vise, bas, haut = compter_modes(ligne, base, TOUT)["raisons"][1], 0.02, 0.9
    for _ in range(8):
        reglage["raisons"] = round((bas + haut) / 2, 3)
        n = compter_modes(candidat(sac, l, reglage), base, TOUT)["raisons"][1]
        bas, haut = (reglage["raisons"], haut) if n > vise else (bas, reglage["raisons"])
    print(reglage, "raisons affichées", n, "visées", vise, flush=True)
    r = {"reglage": reglage, "en ligne": mesurer(ligne), "candidat": mesurer(candidat(sac, l, reglage))}
    r["conditions"] = conditions(r["en ligne"], r["candidat"])
    banc.garder(vieux)
    (Path(dossier) / "notes.json").write_text(json.dumps(l.notes, ensure_ascii=False), encoding="utf-8")
    (Path(dossier) / "reglage.json").write_text(json.dumps(r, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    for n in ("en ligne", "candidat"):
        x = r[n]
        print(n, {k: (v["reperees"], v["nommees"], v["anodines"], v["raisons"]) for k, v in x.items() if "," in k}, "parlé", x["parle"]["problemes"], x["parle"]["anodine"],
              "vus", {k: (x["vus"][k]["colorees"], x["vus"][k]["total"]) for k in ("innocent", "desagreable")}, x["reponses"])
    print(json.dumps(r["conditions"], ensure_ascii=False, indent=1))


def neuf(dossier, sortie):
    if Path(sortie).exists():
        raise SystemExit("contrôle déjà ouvert")
    regle = json.loads((Path(dossier) / "reglage.json").read_text(encoding="utf-8"))
    phrases, vieux, l = gardees(lignes(NEUF)), banc.langue(), lire_langue(dossier)
    modeles = {"en ligne": banc.modes(vieux)["deux-vitesses"], "candidat": candidat(banc.charger_modele(banc.LIVRE), l, regle["reglage"])}
    n = {k: {**compter(m, phrases), "raisons": raisons(m, phrases)} for k, m in modeles.items()}
    c = conditions(regle["en ligne"], regle["candidat"], n)
    Path(sortie).write_text(json.dumps({"neuf": n, **regle, "conditions": c}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    for k in n["en ligne"]:
        print(f"{k:22}", *(f"{v} {x[k] if k == 'raisons' else (x[k]['colorees'], x[k]['total'])}" for v, x in n.items()))
    print(json.dumps(c, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    {"regler": regler, "neuf": neuf}[sys.argv[1]](*sys.argv[2:])
