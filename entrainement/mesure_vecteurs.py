"""Vecteurs de mots : 25 plis, puis les deux jeux de mesure. N'affiche que des décomptes.

Usage : python -m entrainement.mesure_vecteurs SORTIE.json
        python -m entrainement.mesure_vecteurs --controle VARIANTE SORTIE.json   (contrôle neuf, une seule fois)

Règle : docs/superpowers/specs/2026-12-23-vecteurs-mots-design.md. Une relance reprend les plis déjà mesurés.
"""
import os

os.environ.setdefault("OMP_NUM_THREADS", "1")

import json
import sys
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

from entrainement.decision import ALERTES_COURTES, EN_LIGNE, GARDE_FOU, LEGERES, ecart, pertes, sans_perte
from entrainement.donnees import ajoutees, courtes_retenues, exemples, historiques, variantes_llm
from entrainement.entrainer import ajuster, elaguer, evaluer
from entrainement.inference import analyser
from entrainement.pretraitement import traits_v2 as traits
from entrainement.validation_croisee import REGLAGES, donnees_du_pli, plis, reperage
from entrainement.vecteurs import Moyenne, Voisins

V1, C, PRIVE = "donnees/v1/", "donnees/v1/complement/", "archives-locales/"
VECTEURS = PRIVE + "vecteurs/petit.npz"
VARIANTES = ("V1", "V2", "V3")
JEUX = {"ancien": C + "cible/mesure.jsonl", "nouveau": C + "recours/mesure.jsonl"}


def apprendre(variante, numero=None):
    """(modèle, traits, évaluation) d'un pli, ou de tous les messages si numero est None."""
    exs = [e for e in exemples(V1 + "base.jsonl") if e["split"] != "test"]
    messages = {e["message"] for e in exs}
    originaux, donnees, evaluation = donnees_du_pli(
        exs, messages if numero is None else plis(messages)[numero][0], EN_LIGNE,
        variantes_llm(V1 + "augmentation/positifs/positifs.jsonl"), numero or 0,
        historique=historiques(PRIVE + "complement/corpus.json", V1 + "historique/bilan.json"),
        complement=courtes_retenues(C + "apprentissage.jsonl", "complement"), ajout=ajoutees(C + "ajout/apprentissage.jsonl"),
        cible=ajoutees(C + "cible/apprentissage.jsonl", "cible"), polies=ajoutees(C + "cible2/apprentissage.jsonl", "polie"))
    traits_de = Voisins(VECTEURS, donnees) if variante == "V3" else traits
    dense = Moyenne(VECTEURS, {"V1": 1, "V2": 3}[variante], [e["texte"] for e in originaux]) if variante in ("V1", "V2") else None
    modele, _ = ajuster(originaux, donnees, evaluation or originaux[:1], graine=1, traits_de=traits_de, dense_de=dense, **REGLAGES)
    return elaguer(modele, *LEGERES[EN_LIGNE]), traits_de, evaluation


def pli(variante, numero):
    modele, traits_de, evaluation = apprendre(variante, numero)
    m = evaluer(modele, evaluation, traits_de)
    return {"objectif": (m["rouge_f1"] + m["familles_f1_macro"]) / 2, "fausses_alertes": m["fausses_alertes_sans_probleme"],
            "rouge_rappel": m["rouge_rappel"], "rouge_precision": m["rouge_precision"], "familles_f1_macro": m["familles_f1_macro"],
            "reperage": reperage(modele, evaluation, traits_de)}


def compter(variante, jeux):
    modele, traits_de, _ = apprendre(variante)
    sortie = {}
    for nom, chemin in jeux.items():
        n = {}
        for l in map(json.loads, Path(chemin).read_text(encoding="utf-8").splitlines()):
            if not l["rejets"]:
                c = n.setdefault(l["type"], [0, 0])
                c[0] += analyser(modele, l["texte"], "non_precise", traits_de)["teinte"] != "aucune"
                c[1] += 1
        sortie[nom] = dict(sorted(n.items()))
    return sortie


def verdict_jeu(reference, variante):
    """Condition 4 : total des problèmes, anodines, et une phrase de perte au plus par type."""
    types = [t for t in reference if t != "anodine"]
    return (sum(variante[t][0] for t in types) >= sum(reference[t][0] for t in types)
            and variante["anodine"][0] <= reference["anodine"][0]
            and all(variante[t][0] >= reference[t][0] - 1 for t in types))


def ecrire(chemin, r):
    Path(chemin).write_text(json.dumps(r, ensure_ascii=False, indent=1, sort_keys=True) + "\n", encoding="utf-8", newline="\n")


def main(args):
    if args[0] == "--controle":
        with ProcessPoolExecutor(2) as e:
            a, b = e.map(compter, ("en ligne", args[1]), [{"controle": C + "recours/controle.jsonl"}] * 2)
        r = {"en ligne": a, args[1]: b, "accepte": verdict_jeu(a["controle"], b["controle"])}
        ecrire(args[2], r)
        return print(json.dumps(r, ensure_ascii=False))
    sortie = Path(args[0])
    r = json.loads(sortie.read_text(encoding="utf-8")) if sortie.exists() else {"plis": {}, "jeux": {}}
    stockes = json.loads(Path("entrainement/validation-croisee.json").read_text(encoding="utf-8"))["mesures"]
    with ProcessPoolExecutor(11) as e:
        taches = {e.submit(pli, v, n): (v, str(n)) for v in VARIANTES for n in range(25) if str(n) not in r["plis"].get(v, {})}
        taches[e.submit(pli, "en ligne", 0)] = ("temoin", "0")
        taches.update({e.submit(compter, v, JEUX): ("jeux", v) for v in ("en ligne", *VARIANTES) if v not in r["jeux"]})
        for t in as_completed(taches):
            v, n = taches[t]
            if v == "jeux":
                r["jeux"][n] = t.result()
            elif v == "temoin":
                assert abs(t.result()["objectif"] - stockes[EN_LIGNE]["0"]["objectif"]) < 1e-9, "le modèle en ligne n'est pas reproduit"
                print("modèle en ligne reproduit sur le pli 0")
            else:
                r["plis"].setdefault(v, {})[n] = t.result()
            ecrire(sortie, r)
    mesures = {v: [stockes[v][str(n)] for n in range(25)] for v in (EN_LIGNE, "N+llm+citations")}
    mesures.update({v: [r["plis"][v][str(n)] for n in range(25)] for v in VARIANTES})
    for v in VARIANTES:
        o, f = ecart(mesures, v, EN_LIGNE, "objectif"), ecart(mesures, v, EN_LIGNE, "fausses_alertes")
        conditions = {"1 gain": o[1] > 0 or f[2] < 0, "2": o[0] >= GARDE_FOU and f[0] <= ALERTES_COURTES,
                      "3": sans_perte(mesures, v, EN_LIGNE) and sans_perte(mesures, v),
                      "4": all(verdict_jeu(r["jeux"]["en ligne"][j], r["jeux"][v][j]) for j in JEUX)}
        print("==", v, conditions)
        for c in ("objectif", "fausses_alertes", "rouge_rappel", "rouge_precision", "familles_f1_macro"):
            print("  ", c, round(sum(m[c] for m in mesures[v]) / 25, 4), [round(x, 4) for x in ecart(mesures, v, EN_LIGNE, c)])
        for ref in (EN_LIGNE, "N+llm+citations"):
            p = sorted(((round(x, 3), g) for g, x in pertes(mesures, v, ref).items()))
            print("   types face à", ref, p[:5], "…", p[-3:])
    print(json.dumps(r["jeux"], ensure_ascii=False))


if __name__ == "__main__":
    main(sys.argv[1:])
