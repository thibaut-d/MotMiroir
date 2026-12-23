"""Vocabulaire enrichi : 25 plis, puis les trois jeux de mesure. N'affiche que des décomptes.

Usage : python -m entrainement.mesure_vocabulaire SORTIE.json
        python -m entrainement.mesure_vocabulaire --controle VARIANTE SORTIE.json   (une seule fois)
        python -m entrainement.mesure_vocabulaire --exporter VARIANTE MODELE.js

Règle : docs/superpowers/specs/2026-12-23-vocabulaire-design.md. Une relance reprend les plis déjà mesurés.
"""
import os

os.environ.setdefault("OMP_NUM_THREADS", "1")

import json
import sys
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

from entrainement import mesure_vecteurs as mv
from entrainement.decision import ALERTES_COURTES, EN_LIGNE, GARDE_FOU, LEGERES, ecart, pertes, sans_perte
from entrainement.donnees import FAMILLES_ROUGES, ajoutees, courtes_retenues, exemples, historiques, variantes_llm
from entrainement.entrainer import ajuster, elaguer, evaluer, exporter, libelles
from entrainement.pretraitement import traits
from entrainement.validation_croisee import REGLAGES, donnees_du_pli, plis, reperage

N = mv.C + "vocabulaire/"
VARIANTES = {"k": 1.6, "l": 1.0}  # poids total de l'ajout, rapporté à la base
JEUX = {**mv.JEUX, "vocabulaire": N + "mesure.jsonl"}
AJOUTS = ("ajout-", "cible-", "polie-", "vocabulaire-")
TETES = frozenset(n for n in libelles() if not n.startswith("P")) | {"rouge"}


def vocabulaire(chemin):
    """Phrases annotées en entier : toutes les têtes savent, sauf les atouts et les codes incertains."""
    sortie = []
    for l in map(json.loads, Path(chemin).read_text(encoding="utf-8").splitlines()):
        if l["rejets"]:
            continue
        positives = set(l["criteres"]) | {"fam:" + c[0] for c in l["criteres"]}
        if any(c[0] in FAMILLES_ROUGES for c in l["criteres"]):
            positives.add("rouge")
        doute = {x for c in l["incertain"] for x in (c, "fam:" + c[0])} - positives
        sortie.append({"texte": l["texte"], "registre": l["registre"], "message": f"vocabulaire-{l['id']}", "index": 0, "cible": "",
                       "criteres": {}, "atouts": {}, "augmente": True, "cibles": positives, "connus": TETES - doute})
    return sortie


def apprendre(variante, numero=None):
    if variante == "en ligne":
        return mv.apprendre(variante, numero)[::2]
    V1, C = mv.V1, mv.C
    exs = [e for e in exemples(V1 + "base.jsonl") if e["split"] != "test"]
    messages = {e["message"] for e in exs}
    originaux, donnees, evaluation = donnees_du_pli(
        exs, messages if numero is None else plis(messages)[numero][0], EN_LIGNE,
        variantes_llm(V1 + "augmentation/positifs/positifs.jsonl"), numero or 0,
        historique=historiques(mv.PRIVE + "complement/corpus.json", V1 + "historique/bilan.json"),
        complement=courtes_retenues(C + "apprentissage.jsonl", "complement"), ajout=ajoutees(C + "ajout/apprentissage.jsonl"),
        cible=ajoutees(C + "cible/apprentissage.jsonl", "cible"),
        polies=ajoutees(C + "cible2/apprentissage.jsonl", "polie") + vocabulaire(N + "apprentissage.jsonl"))
    part = VARIANTES[variante]
    donnees = [{**e, "poids": e["poids"] * part} if str(e["message"]).startswith(AJOUTS) else e for e in donnees]
    modele, _ = ajuster(originaux, donnees, evaluation or originaux[:1], graine=1, **REGLAGES)
    return elaguer(modele, *LEGERES[EN_LIGNE]), evaluation


def pli(variante, numero):
    modele, evaluation = apprendre(variante, numero)
    m = evaluer(modele, evaluation)
    return {"objectif": (m["rouge_f1"] + m["familles_f1_macro"]) / 2, "fausses_alertes": m["fausses_alertes_sans_probleme"],
            "rouge_rappel": m["rouge_rappel"], "rouge_precision": m["rouge_precision"], "familles_f1_macro": m["familles_f1_macro"],
            "mots": sum(t.startswith("m:") for t in modele["traits"]), "reperage": reperage(modele, evaluation, traits)}


def compter(variante, jeux):
    from entrainement.inference import analyser
    modele, _ = apprendre(variante)
    sortie = {"mots": sum(t.startswith("m:") for t in modele["traits"])}
    for nom, chemin in jeux.items():
        n = sortie[nom] = {}
        for l in map(json.loads, Path(chemin).read_text(encoding="utf-8").splitlines()):
            if not l["rejets"]:
                c = n.setdefault("anodine" if l["groupe"] == "anodine" else l["type"], [0, 0])
                c[0] += analyser(modele, l["texte"], "non_precise")["teinte"] != "aucune"
                c[1] += 1
    return sortie


def parts(n):
    """(part de problèmes repérés, part d'anodines colorées)."""
    b = [c for t, c in n.items() if t != "anodine"]
    return sum(c[0] for c in b) / sum(c[1] for c in b), n["anodine"][0] / n["anodine"][1]


def verdict_vocabulaire(reference, variante):
    """Condition 5 : +3 points repérés sans anodine de plus, ou -5 points d'anodines sans repérage de moins."""
    (r, a), (R, A) = parts(reference), parts(variante)
    return (R - r >= 0.03 - 1e-9 and A <= a) or (a - A >= 0.05 - 1e-9 and R >= r)


def main(args):
    if args[0] == "--exporter":
        return exporter(apprendre(args[1])[0], args[2])
    if args[0] == "--controle":
        jeu = {"controle": N + "controle.jsonl"}
        with ProcessPoolExecutor(2) as e:
            a, b = e.map(compter, ("en ligne", args[1]), (jeu, jeu))
        (r, x), (R, X) = parts(a["controle"]), parts(b["controle"])
        resultat = {"en ligne": a, args[1]: b, "accepte": R >= r and X <= x}
        mv.ecrire(args[2], resultat)
        return print(json.dumps(resultat, ensure_ascii=False))
    sortie = Path(args[0])
    r = json.loads(sortie.read_text(encoding="utf-8")) if sortie.exists() else {"plis": {}, "jeux": {}}
    with ProcessPoolExecutor(10) as e:
        taches = {e.submit(compter, v, JEUX): ("jeux", v) for v in ("en ligne", *VARIANTES) if v not in r["jeux"]}
        taches.update({e.submit(pli, v, n): (v, str(n)) for v in VARIANTES for n in range(25) if str(n) not in r["plis"].get(v, {})})
        for t in as_completed(taches):
            v, n = taches[t]
            (r["jeux"] if v == "jeux" else r["plis"].setdefault(v, {}))[n] = t.result()
            mv.ecrire(sortie, r)
    stockes = json.loads(Path("entrainement/validation-croisee.json").read_text(encoding="utf-8"))["mesures"]
    mesures = {v: [stockes[v][str(n)] for n in range(25)] for v in (EN_LIGNE, "N+llm+citations")}
    ref = r["jeux"]["en ligne"]
    print("en ligne", ref)
    for v in VARIANTES:
        mesures[v] = [r["plis"][v][str(n)] for n in range(25)]
        o, f, j = ecart(mesures, v, EN_LIGNE, "objectif"), ecart(mesures, v, EN_LIGNE, "fausses_alertes"), r["jeux"][v]
        print("==", v, {"1": o[0] >= GARDE_FOU, "2": f[0] <= ALERTES_COURTES,
                        "3": sans_perte(mesures, v, EN_LIGNE) and sans_perte(mesures, v),
                        "4": {k: mv.verdict_jeu(ref[k], j[k]) for k in mv.JEUX}, "5": verdict_vocabulaire(ref["vocabulaire"], j["vocabulaire"])})
        for c in ("objectif", "fausses_alertes", "rouge_rappel", "rouge_precision", "familles_f1_macro"):
            print("  ", c, round(sum(m[c] for m in mesures[v]) / 25, 4), [round(x, 4) for x in ecart(mesures, v, EN_LIGNE, c)])
        for base in (EN_LIGNE, "N+llm+citations"):
            print("   types face à", base, sorted((round(x, 3), g) for g, x in pertes(mesures, v, base).items())[:6])
        print("  ", j, "vocabulaire :", [round(x, 3) for x in (*parts(ref["vocabulaire"]), *parts(j["vocabulaire"]))])


if __name__ == "__main__":
    main(sys.argv[1:])
