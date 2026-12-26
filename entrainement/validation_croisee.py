"""Compare nettoyage et augmentations par validation croisée répétée, par message.

Usage : python -m entrainement.validation_croisee BASE.jsonl POSITIFS.jsonl SORTIE.json \
            [--paires PAIRES.jsonl] [--courtes COURTES.jsonl] \
            [--historique PHRASES.json --bilan BILAN.json] [--complement COMPLEMENT.jsonl] [--ajout AJOUT.jsonl] [--cible CIBLE.jsonl] [--polies POLIES.jsonl] [--recours RECOURS.jsonl] [--parlees PARLEES.jsonl] \
            [--variantes R0,N] [--processus 4]

Le test gelé n'est jamais lu. Une relance reprend les plis déjà mesurés.
"""
import os

os.environ.setdefault("OMP_NUM_THREADS", "1")

import argparse
import json
import random
import statistics
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

from entrainement import pretraitement, pretraitement_v1
from entrainement.augmentation import variantes_regles
from entrainement.decision import AJOUTS, AVEC_ABSENTS, CIBLES, COMPLEMENTS, LEGERES, PARLEES, POLIES, RECOURS, SANS_SINCERES, decider
from entrainement.donnees import FAMILLES_ROUGES, ajoutees, cibles, courtes_retenues, equilibrer, exemples, historiques, paires_retenues, variantes_llm
from entrainement.entrainer import ELAGAGE, ajuster, elaguer, evaluer
from entrainement.inference import analyser
from outils.augmentation_llm import ECARTES, RARES

VARIANTES = ("R0", "N", "N+regles", "N+llm", "N+tout", "N+llm+confirmation", "N+llm+citations", "N+llm+paires",
             "N+llm+courtes", "N+llm+historique", *COMPLEMENTS, *AJOUTS, *LEGERES, *RECOURS, *PARLEES)
DEMANDENT = {"N+llm+paires": "paires", "N+llm+courtes": "courtes", "N+llm+historique": "historique",
             **dict.fromkeys(COMPLEMENTS, "complement"), **dict.fromkeys(AJOUTS, "ajout"), **dict.fromkeys(CIBLES, "cible"),
             **dict.fromkeys((*POLIES, *LEGERES), "polies"), **dict.fromkeys(RECOURS, "recours"),
             **dict.fromkeys(PARLEES, "parlees")}
CONFIRMEES = ("N+llm+confirmation", "N+llm+citations", "N+llm+courtes", "N+llm+historique",
              *COMPLEMENTS, *AJOUTS, *LEGERES, *RECOURS, *PARLEES)
SANS_CITATIONS = ("N+llm+citations", "N+llm+courtes", "N+llm+historique", *COMPLEMENTS, *AJOUTS, *LEGERES, *RECOURS, *PARLEES)
AVEC_AJOUT = {**AJOUTS, **RECOURS, **PARLEES}
ELAGUEES = {**LEGERES, **dict.fromkeys((*RECOURS, *PARLEES), (ELAGAGE, 3))}  # mesurées telles que livrées
CRITERES_RARES = frozenset(set(RARES) - ECARTES)
REGLAGES = {"C": 0.3, "min_df": 2, "seuil_fixe": 0.5}


def plis(messages, k=5, repetitions=5, graine=2029):
    """k × repetitions couples (messages d'apprentissage, messages évalués)."""
    sortie = []
    for r in range(repetitions):
        ordre = sorted(messages)
        random.Random(graine + r).shuffle(ordre)
        for i in range(k):
            evalues = set(ordre[i::k])
            sortie.append((set(ordre) - evalues, evalues))
    return sortie


def donnees_du_pli(exs, apprentissage, variante, llm, graine, paires=(), courtes=(), historique=(), complement=(), ajout=(), cible=(), polies=(), recours=(), parlees=()):
    """(originaux, données augmentées, évaluation). Seules les variantes des
    messages d'apprentissage sont utilisées."""
    if variante in LEGERES:
        variante = "N+llm+ajout-g"
    if any(e["split"] == "test" for e in exs):
        raise ValueError("le test gelé ne participe pas à la validation croisée")
    originaux = [{**e, "split": "entrainement"} for e in exs if e["message"] in apprentissage]
    evaluation = [{**e, "split": "validation"} for e in exs if e["message"] not in apprentissage]
    donnees = list(originaux)
    if variante in ("N+regles", "N+tout"):
        donnees += variantes_regles(originaux, set(llm), random.Random(graine))
    if variante == "N+llm+paires":
        if not paires:
            raise ValueError("cette variante demande des paires")
        donnees += [{**p, "split": "entrainement"} for p in paires]
    if variante == "N+llm+courtes":
        if not courtes:
            raise ValueError("cette variante demande des phrases courtes")
        donnees += [{**c, "split": "entrainement"} for c in courtes]
    if variante in COMPLEMENTS or variante in AVEC_AJOUT:
        if not complement:
            raise ValueError("cette variante demande le complément")
        donnees += [{**c, "split": "entrainement"} for c in complement]
    part_corpus, part_ajout = AVEC_AJOUT.get(variante, (1, 0))
    if part_ajout:
        if not ajout:
            raise ValueError("cette variante demande l'ajout")
        if variante in SANS_SINCERES:
            ajout = [a for a in ajout if a.get("type") != "sincere"]
        if variante in CIBLES or variante in POLIES or variante in RECOURS or variante in PARLEES:
            if not cible:
                raise ValueError("cette variante demande l'enrichissement ciblé")
            ajout = [*ajout, *cible]
        if variante in POLIES or variante in RECOURS or variante in PARLEES:
            if not polies:
                raise ValueError("cette variante demande les longues phrases polies")
            ajout = [*ajout, *polies]
        if variante in RECOURS or variante in PARLEES:
            if not recours:
                raise ValueError("cette variante demande les menaces et grossièretés")
            ajout = [*ajout, *recours]
        if variante in PARLEES:
            if not parlees:
                raise ValueError("cette variante demande le français parlé")
            ajout = [*ajout, *parlees]
        if variante in AVEC_ABSENTS:
            ajout = [{**a, **a.get("complet", {})} for a in ajout]
        poids = part_ajout * len(originaux) / len(ajout)
        donnees += [{**a, "split": "entrainement", "poids": poids} for a in ajout]
    if variante == "N+llm+historique" or variante in COMPLEMENTS or variante in AVEC_AJOUT:
        if not historique:
            raise ValueError("cette variante demande le corpus historique")
        if variante == "N+llm+complement-equilibre" or variante in AVEC_AJOUT:
            historique = equilibrer(historique)
        # Tout le corpus historique réuni pèse autant que les phrases de la base.
        poids = part_corpus * len(originaux) / sum(h.get("part", 1) for h in historique)
        donnees += [{**h, "split": "entrainement", "poids": poids * h.get("part", 1)} for h in historique]
    if variante == "N+tout" or variante.startswith("N+llm"):
        donnees += [{**v, "split": "entrainement"} for e in originaux
                    for v in llm.get((e["message"], e["index"]), ())]
    return originaux, donnees, evaluation


def rares_f1(tetes, avec_tete):
    """F1 moyen des critères rares qui ont une tête et un positif à retrouver."""
    f1 = [m["f1"] for c, m in tetes.items()
          if c in CRITERES_RARES and c in avec_tete and m["positifs"]]
    return statistics.mean(f1) if f1 else None


def groupes(e):
    """Types de phrase suivis par le garde-fou."""
    n = len(e["texte"].split())
    longueur = "1-6 mots" if n <= 6 else "7-12 mots" if n <= 12 else "13-20 mots" if n <= 20 else "21+ mots"
    return {c for c in e["criteres"] if c[0] in FAMILLES_ROUGES} | {longueur} | ({"question"} if "?" in e["texte"] else set())


def reperage(modele, exs, traits_de, **affichage):
    """{groupe: [repérées, total]} sur les phrases à problème."""
    n = {}
    for e in exs:
        if "rouge" in cibles(e):
            vue = analyser(modele, e["texte"], e["registre"], traits_de, **affichage)["teinte"] != "aucune"
            for g in groupes(e):
                c = n.setdefault(g, [0, 0])
                c[0] += vue
                c[1] += 1
    return n


def detailler(modele, evaluation, traits_de=pretraitement.traits_v2, **affichage):
    """Ce que le rapport garde d'un modèle jugé sur les phrases de son pli."""
    m = evaluer(modele, evaluation, traits_de, **affichage)
    return {"objectif": (m["rouge_f1"] + m["familles_f1_macro"]) / 2,
            "rares_f1": rares_f1(m["tetes"], set(modele["tetes"])),
            "fausses_alertes": m["fausses_alertes_sans_probleme"],
            "rouge_f1": m["rouge_f1"], "rouge_precision": m["rouge_precision"],
            "rouge_rappel": m["rouge_rappel"], "familles_f1_macro": m["familles_f1_macro"],
            "reperage": reperage(modele, evaluation, traits_de, **affichage),
            "tetes": m["tetes"], "tetes_entrainees": sorted(modele["tetes"]), "traits": len(modele["traits"])}


def mesurer(base, positifs, paires, courtes, historique, complement, ajout, cible, polies, recours, parlees, variante, numero):
    exs = [e for e in exemples(base) if e["split"] != "test"]
    apprentissage, _ = plis({e["message"] for e in exs})[numero]
    originaux, donnees, evaluation = donnees_du_pli(exs, apprentissage, variante,
                                                   variantes_llm(positifs), numero,
                                                   paires_retenues(paires) if paires else (),
                                                   courtes_retenues(courtes) if courtes else (),
                                                   historiques(*historique) if historique else (),
                                                   courtes_retenues(complement, "complement") if complement else (),
                                                   ajoutees(ajout) if ajout else (),
                                                   ajoutees(cible, "cible") if cible else (),
                                                   ajoutees(polies, "polie") if polies else (),
                                                   ajoutees(recours, "recours") if recours else (),
                                                   ajoutees(parlees, "parlee") if parlees else ())
    traits_de = (pretraitement_v1 if variante == "R0" else pretraitement).traits
    debut = time.perf_counter()
    modele, _ = ajuster(originaux, donnees, evaluation, graine=1, traits_de=traits_de, **REGLAGES)
    if variante in ELAGUEES:
        modele = elaguer(modele, *ELAGUEES[variante])
    # Règles d'affichage, même modèle : la confirmation, puis les citations en plus.
    affichage = {"confirmation": variante in CONFIRMEES, "citations": variante in SANS_CITATIONS}
    return {**detailler(modele, evaluation, traits_de, **affichage), "phrases": len(donnees),
            "secondes": round(time.perf_counter() - debut, 1)}


def _ecrire(sortie, rapport):
    with open(sortie, "w", encoding="utf-8", newline="\n") as f:
        json.dump(rapport, f, ensure_ascii=False, indent=1, sort_keys=True)
        f.write("\n")


def main(argv=None):
    a = argparse.ArgumentParser()
    a.add_argument("base")
    a.add_argument("positifs")
    a.add_argument("sortie", type=Path)
    a.add_argument("--paires")
    a.add_argument("--courtes")
    a.add_argument("--historique")
    a.add_argument("--bilan")
    a.add_argument("--complement")
    a.add_argument("--ajout")
    a.add_argument("--cible")
    a.add_argument("--polies")
    a.add_argument("--recours")
    a.add_argument("--parlees")
    a.add_argument("--variantes")
    a.add_argument("--processus", type=int, default=4)
    args = a.parse_args(argv)
    if bool(args.historique) != bool(args.bilan):
        a.error("--historique et --bilan vont ensemble")
    historique = (args.historique, args.bilan) if args.historique else None
    # Une version légère n'est mesurée que sur demande.
    connues = [v for v in VARIANTES if v not in DEMANDENT or getattr(args, DEMANDENT[v])]
    variantes = args.variantes.split(",") if args.variantes else [v for v in connues if v not in ELAGUEES]
    if set(variantes) - set(connues):
        a.error(f"variantes connues : {', '.join(connues)}")
    rapport = {"reglages": REGLAGES, "mesures": {}}
    if args.sortie.exists():
        rapport = json.loads(args.sortie.read_text(encoding="utf-8"))
        if rapport["reglages"] != REGLAGES:
            a.error("le fichier existant a d'autres réglages")
    with ProcessPoolExecutor(args.processus) as executeur:
        taches = {}
        for v in variantes:
            faits = rapport["mesures"].setdefault(v, {})
            for n in range(25):
                if str(n) not in faits:
                    taches[executeur.submit(mesurer, args.base, args.positifs, args.paires, args.courtes, historique, args.complement, args.ajout, args.cible, args.polies, args.recours, args.parlees, v, n)] = (v, n)
        for tache in as_completed(taches):
            v, n = taches[tache]
            rapport["mesures"][v][str(n)] = tache.result()
            _ecrire(args.sortie, rapport)
    connues = [v for v in connues if v not in ELAGUEES or len(rapport["mesures"].get(v, {})) == 25]
    if all(len(rapport["mesures"].get(v, {})) == 25 for v in connues):
        rapport["decision"] = decider({v: [rapport["mesures"][v][str(n)] for n in range(25)]
                                       for v in connues})
        _ecrire(args.sortie, rapport)
        print(json.dumps(rapport["decision"], ensure_ascii=False, indent=1))
    for v in variantes:
        series = list(rapport["mesures"][v].values())
        print(v, len(series), {c: round(statistics.mean(s[c] for s in series if s[c] is not None), 3)
                               for c in ("objectif", "rares_f1", "fausses_alertes", "rouge_f1",
                                         "rouge_precision", "rouge_rappel", "familles_f1_macro", "secondes")})


if __name__ == "__main__":
    main()
