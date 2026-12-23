"""Vocabulaire enrichi, face au modèle en ligne : 25 plis, puis les quatre jeux de mesure. N'affiche que des décomptes.

Usage : python -m entrainement.mesure_vocabulaire SORTIE.json
        python -m entrainement.mesure_vocabulaire --controle VARIANTE SORTIE.json   (une seule fois)
        python -m entrainement.mesure_vocabulaire --exporter VARIANTE MODELE.js

Règle : docs/superpowers/specs/2026-12-23-vocabulaire-design.md, « Troisième essai ». Une relance reprend les plis déjà mesurés.
"""
import os

os.environ.setdefault("OMP_NUM_THREADS", "1")

import json
import sys
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

from entrainement import mesure_vecteurs as mv
from entrainement.decision import ALERTES_COURTES, GARDE_FOU, ecart, pertes, sans_perte
from entrainement.donnees import FAMILLES_ROUGES, ajoutees, courtes_retenues, exemples, historiques, variantes_llm
from entrainement.entrainer import ELAGAGE, ajuster, elaguer, evaluer, exporter, libelles
from entrainement.inference import analyser, charger_modele
from entrainement.mesure_nommer import lire
from entrainement.pretraitement import traits
from entrainement.validation_croisee import REGLAGES, donnees_du_pli, plis, reperage

N = mv.C + "vocabulaire/"
EN_LIGNE, LIVRE = "N+llm+ajout-n", "app/modele-donnees.js"
VARIANTES = {"q": None, "r": 1.5}  # poids total de l'ajout, rapporté à la base ; None : chaque phrase pèse comme aujourd'hui
ANCIENS = ("ancien", "menaces", "parle")
AJOUTS = ("ajout-", "cible-", "polie-", "recours-", "parlee-", "vocabulaire-", "classe-")
TETES = frozenset(n for n in libelles() if not n.startswith("P")) | {"rouge"}


def vocabulaire(chemin, nom="vocabulaire"):
    """Phrases annotées en entier : toutes les têtes savent, sauf les atouts et les codes incertains."""
    sortie = []
    for l in map(json.loads, Path(chemin).read_text(encoding="utf-8").splitlines()):
        if l["rejets"]:
            continue
        positives = set(l["criteres"]) | {"fam:" + c[0] for c in l["criteres"]}
        if any(c[0] in FAMILLES_ROUGES for c in l["criteres"]):
            positives.add("rouge")
        doute = {x for c in l["incertain"] for x in (c, "fam:" + c[0])} - positives
        sortie.append({"texte": l["texte"], "registre": l["registre"], "message": f"{nom}-{l['id']}", "index": 0, "cible": "",
                       "criteres": {}, "atouts": {}, "augmente": True, "cibles": positives, "connus": TETES - doute})
    return sortie


def apprendre(variante, numero=None):
    """(modèle, évaluation). « en ligne » refait le modèle livré, sans le vocabulaire, pour vérifier ce code."""
    V1, C = mv.V1, mv.C
    exs = [e for e in exemples(V1 + "base.jsonl") if e["split"] != "test"]
    messages = {e["message"] for e in exs}
    voc = [] if variante == "en ligne" else vocabulaire(N + "apprentissage.jsonl") + vocabulaire(C + "classes/apprentissage.jsonl", "classe")
    originaux, donnees, evaluation = donnees_du_pli(
        exs, messages if numero is None else plis(messages)[numero][0], EN_LIGNE,
        variantes_llm(V1 + "augmentation/positifs/positifs.jsonl"), numero or 0,
        historique=historiques(mv.PRIVE + "complement/corpus.json", V1 + "historique/bilan.json"),
        complement=courtes_retenues(C + "apprentissage.jsonl", "complement"), ajout=ajoutees(C + "ajout/apprentissage.jsonl"),
        cible=ajoutees(C + "cible/apprentissage.jsonl", "cible"), polies=ajoutees(C + "cible2/apprentissage.jsonl", "polie"),
        recours=ajoutees(C + "recours/apprentissage.jsonl", "recours"),
        parlees=ajoutees(C + "parle/apprentissage.jsonl", "parlee") + voc)
    # donnees_du_pli donne à l'ajout 1,5 fois la base, vocabulaire compris.
    n = sum(str(e["message"]).startswith(AJOUTS) for e in donnees)
    part = (VARIANTES.get(variante, 1.5) or 1.5 * n / (n - len(voc))) / 1.5
    donnees = [{**e, "poids": e["poids"] * part} if str(e["message"]).startswith(AJOUTS) else e for e in donnees]
    modele, _ = ajuster(originaux, donnees, evaluation or originaux[:1], graine=1, **REGLAGES)
    return elaguer(modele, ELAGAGE), evaluation


def pli(variante, numero):
    modele, evaluation = apprendre(variante, numero)
    m = evaluer(modele, evaluation)
    return {"objectif": (m["rouge_f1"] + m["familles_f1_macro"]) / 2, "fausses_alertes": m["fausses_alertes_sans_probleme"],
            "rouge_rappel": m["rouge_rappel"], "rouge_precision": m["rouge_precision"], "familles_f1_macro": m["familles_f1_macro"],
            "mots": sum(t.startswith("m:") for t in modele["traits"]), "reperage": reperage(modele, evaluation, traits)}


def jeux():
    """{jeu: [(texte, anodine, critères attendus)]}, contrôle exclu."""
    def lignes(chemin):
        return [l for l in map(json.loads, Path(chemin).read_text(encoding="utf-8").splitlines()) if not l["rejets"]]
    return {"ancien": [(l["texte"], l["groupe"] == "anodine", {l["type"]}) for l in lignes(mv.C + "cible/mesure.jsonl")],
            **{nom: [(l["texte"], l["groupe"] == "anodine", set(l["notes"])) for l in lire(lot, "mesure")]
               for nom, lot in (("menaces", "recours"), ("parle", "parle"))},
            "vocabulaire": [(l["texte"], l["groupe"] == "anodine", set(l["criteres"])) for l in lignes(N + "mesure.jsonl")]}


def compter(modele, phrases):
    n = {"colorees": 0, "nommees": 0, "problemes": 0, "anodines_colorees": 0, "anodines": 0}
    for texte, anodine, attendus in phrases:
        r = analyser(modele, texte, "non_precise")
        vue = r["teinte"] != "aucune"
        if anodine:
            n["anodines"] += 1
            n["anodines_colorees"] += vue
        else:
            n["problemes"] += 1
            n["colorees"] += vue
            n["nommees"] += bool(set(r["criteres"]) & attendus)
    return n


def compter_jeux(variante):
    modele = charger_modele(LIVRE) if variante == "livre" else apprendre(variante)[0]
    return {"mots": sum(t.startswith("m:") for t in modele["traits"]), **{j: compter(modele, p) for j, p in jeux().items()}}


def sans_recul(ref, n):
    return n["colorees"] >= ref["colorees"] and n["nommees"] >= ref["nommees"] and n["anodines_colorees"] <= ref["anodines_colorees"]


def verdict_anciens(ref, n):
    """Condition 4."""
    def somme(x):
        return {c: sum(x[j][c] for j in ANCIENS) for c in x["ancien"]}
    return sans_recul(somme(ref), somme(n)) and all(n[j]["colorees"] >= ref[j]["colorees"] - 2 for j in ANCIENS)


def verdict_vocabulaire(ref, n):
    """Condition 5."""
    p, a = ref["problemes"], ref["anodines"]
    return sans_recul(ref, n) and (n["colorees"] - ref["colorees"] >= 0.03 * p - 1e-9 or n["nommees"] - ref["nommees"] >= 0.05 * p - 1e-9
                                   or ref["anodines_colorees"] - n["anodines_colorees"] >= 0.05 * a - 1e-9)


def main(args):
    if args[0] == "--exporter":
        return exporter(apprendre(args[1])[0], args[2])
    if args[0] == "--controle":
        if Path(args[2]).exists():
            raise SystemExit("contrôle déjà ouvert")
        p = [(l["texte"], l["groupe"] == "anodine", set(l["criteres"]))
             for l in map(json.loads, Path(N + "controle.jsonl").read_text(encoding="utf-8").splitlines()) if not l["rejets"]]
        ref, n = compter(charger_modele(LIVRE), p), compter(apprendre(args[1])[0], p)
        resultat = {"livre": ref, args[1]: n, "accepte": sans_recul(ref, n)}
        mv.ecrire(args[2], resultat)
        return print(json.dumps(resultat, ensure_ascii=False))
    sortie = Path(args[0])
    r = json.loads(sortie.read_text(encoding="utf-8")) if sortie.exists() else {"plis": {}, "jeux": {}}
    with ProcessPoolExecutor(10) as e:
        taches = {e.submit(compter_jeux, v): ("jeux", v) for v in ("livre", "en ligne", *VARIANTES) if v not in r["jeux"]}
        taches.update({e.submit(pli, v, n): (v, str(n)) for v in VARIANTES for n in range(25) if str(n) not in r["plis"].get(v, {})})
        for t in as_completed(taches):
            v, n = taches[t]
            (r["jeux"] if v == "jeux" else r["plis"].setdefault(v, {}))[n] = t.result()
            mv.ecrire(sortie, r)
    ref = r["jeux"]["livre"]
    print("livré", ref, "| refait à l'identique :", ref == r["jeux"]["en ligne"])
    stockes = json.loads(Path("entrainement/validation-croisee.json").read_text(encoding="utf-8"))["mesures"][EN_LIGNE]
    mesures = {EN_LIGNE: [stockes[str(n)] for n in range(25)]}
    for v in VARIANTES:
        mesures[v] = [r["plis"][v][str(n)] for n in range(25)]
        o, f, j = ecart(mesures, v, EN_LIGNE, "objectif"), ecart(mesures, v, EN_LIGNE, "fausses_alertes"), r["jeux"][v]
        print("==", v, {"1": o[0] >= GARDE_FOU, "2": f[0] <= ALERTES_COURTES, "3": sans_perte(mesures, v, EN_LIGNE),
                        "4": verdict_anciens(ref, j), "5": verdict_vocabulaire(ref["vocabulaire"], j["vocabulaire"])})
        for c in ("objectif", "fausses_alertes", "rouge_rappel", "rouge_precision", "familles_f1_macro"):
            print("  ", c, round(sum(m[c] for m in mesures[v]) / 25, 4), [round(x, 4) for x in ecart(mesures, v, EN_LIGNE, c)])
        print("   types", sorted((round(x, 3), g) for g, x in pertes(mesures, v, EN_LIGNE).items())[:7])
        print("  ", j)


if __name__ == "__main__":
    main(sys.argv[1:])
