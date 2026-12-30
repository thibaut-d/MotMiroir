"""Vocabulaire enrichi, face au modèle en ligne : 25 plis, puis les quatre jeux de mesure. N'affiche que des décomptes.

Usage : python -m entrainement.mesure_vocabulaire SORTIE.json
        python -m entrainement.mesure_vocabulaire --controle VARIANTE SORTIE.json   (une seule fois)
        python -m entrainement.mesure_vocabulaire --calibrer SORTIE.json   (quatrième mesure, seuil calibré)
        python -m entrainement.mesure_vocabulaire --exporter VARIANTE MODELE.js
        python -m entrainement.mesure_vocabulaire --diversite DOSSIER SORTIE.json   (s et t calibrées, exportées, plis comparés à q)
        python -m entrainement.mesure_vocabulaire --adopter   (u : modèle livré, livre.json et 25 mesures détaillées)

Règle : docs/superpowers/specs/2026-12-23-vocabulaire-design.md, « Troisième essai ». Une relance reprend les plis déjà mesurés.
"""
import os

os.environ.setdefault("OMP_NUM_THREADS", "1")

import hashlib
import json
import sys
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

from entrainement import mesure_vecteurs as mv
from entrainement import validation_croisee as vc
from entrainement.calibrage import PLAFOND, au_seuil, noter, seuil_calibre, seuils_croises, taux
from entrainement.decision import ALERTES_COURTES, ENRICHI, GARDE_FOU, ecart, pertes, sans_perte
from entrainement.donnees import FAMILLES_ROUGES, ajoutees, courtes_retenues, exemples, historiques, variantes_llm
from entrainement.entrainer import ELAGAGE, ajuster, elaguer, evaluer, exporter, libelles
from entrainement.inference import analyser, charger_modele
from entrainement.mesure_nommer import lire
from entrainement.pretraitement import traits_v2 as traits  # u et les variantes d'avant ; w et la suite : indices.py
from entrainement.validation_croisee import REGLAGES, donnees_du_pli, plis, reperage

N = mv.C + "vocabulaire/"
EN_LIGNE, LIVRE = "N+llm+ajout-n", "app/modele-donnees.js"
DIVERSES = ("s", "t")  # q plus le lot « diversite » : chaque phrase pèse comme aujourd'hui (s), ou l'ajout garde le poids total qu'il a dans q (t)
FAMILIERES = ("w", "x", "y", "z0", "z", "s1", "s2", "s4", "s5", "s6", "s7")  # u plus le lot « familier » ; x ajoute les compliments, y leur second lot ; z0 apprend y aussi sans destinataire (indices.py), z ajoute le lot « jugements », s1 le lot « saisies »
POIDS_COURTES = 12  # règle : 2026-12-29-eloges-design.md
POIDS_IMAGES = 4  # règle : 2026-12-30-images-apprises-design.md
POIDS_CONSTATS = 1  # s7, choisi sur les phrases nommées ; règle : 2026-12-30-constats-toujours-design.md
LONGUES = ("u", "v")  # s plus le lot « longues » : même choix de poids que s et t
VARIANTES = {"q": None, "r": 1.5}  # poids total de l'ajout, rapporté à la base ; None : chaque phrase pèse comme aujourd'hui
ANCIENS = ("ancien", "menaces", "parle")
AJOUTS = ("ajout-", "cible-", "polie-", "recours-", "parlee-", "vocabulaire-", "classe-", "diverse-", "longue-", "familiere-", "compliment-", "jugement-", "saisie-")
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


def generalisations():
    """Messages du lot « saisies7 » qui reprochent un « toujours » ou un « jamais »."""
    l = map(json.loads, Path(mv.C + "saisies7/apprentissage.jsonl").read_text(encoding="utf-8").splitlines())
    return {f"saisie-7-{p['id']}" for p in l if p["famille"] == "généralisation"}


def preparer(variante, numero=None):
    """(originaux, données apprises, évaluation). « en ligne » refait le modèle livré, sans le vocabulaire, pour vérifier ce code."""
    V1, C = mv.V1, mv.C
    exs = [e for e in exemples(V1 + "base.jsonl") if e["split"] != "test"]
    messages = {e["message"] for e in exs}
    voc = [] if variante == "en ligne" else vocabulaire(N + "apprentissage.jsonl") + vocabulaire(C + "classes/apprentissage.jsonl", "classe")
    avant = len(voc)
    if variante in DIVERSES + LONGUES + FAMILIERES:
        voc += vocabulaire(C + "diversite/apprentissage.jsonl", "diverse")
    if variante in LONGUES + FAMILIERES:
        avant = len(voc)
        voc += vocabulaire(C + "longues/apprentissage.jsonl", "longue")
    if variante in FAMILIERES:
        voc += vocabulaire(C + "familier/apprentissage.jsonl", "familiere")
    if variante in ("x", "y", "z0", "z", "s1", "s2", "s4", "s5", "s6", "s7"):
        voc += vocabulaire(C + "compliments/apprentissage.jsonl", "compliment")
    if variante in ("y", "z0", "z", "s1", "s2", "s4", "s5", "s6", "s7"):
        voc += vocabulaire(C + "compliments2/apprentissage.jsonl", "compliment-2")
    if variante in ("z", "s1", "s2", "s4", "s5", "s6", "s7"):
        voc += vocabulaire(C + "jugements/apprentissage.jsonl", "jugement")
    if variante in ("s1", "s2", "s4", "s5", "s6", "s7"):
        voc += vocabulaire(C + "saisies/apprentissage.jsonl", "saisie")
    if variante in ("s2", "s4", "s5", "s6", "s7"):
        voc += vocabulaire(C + "saisies2/apprentissage.jsonl", "saisie-2")
    if variante in ("s4", "s5", "s6", "s7"):
        voc += vocabulaire(C + "saisies4/apprentissage.jsonl", "saisie-4")
    if variante in ("s6", "s7"):
        voc += vocabulaire(C + "saisies7/apprentissage.jsonl", "saisie-7")
    if variante == "s7":
        voc += vocabulaire(C + "saisies8/apprentissage.jsonl", "saisie-8")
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
    gardees = n - len(voc) + avant if variante in ("t", "v") else n  # phrases qui fixent le poids total
    part = (VARIANTES.get(variante, None if variante in DIVERSES + LONGUES + FAMILIERES else 1.5) or 1.5 * gardees / (n - len(voc))) / 1.5
    donnees = [{**e, "poids": e["poids"] * part} if str(e["message"]).startswith(AJOUTS) else e for e in donnees]
    if variante in ("s5", "s6", "s7"):  # phrases très courtes et très probables : quelques indices chacune, donc un poids plus fort
        donnees = [{**e, "poids": e["poids"] * POIDS_COURTES} if str(e["message"]).startswith("saisie-4-") else e for e in donnees]
    if variante in ("s6", "s7"):
        ordinaires = generalisations() if variante == "s7" else set()  # s7 : ces reproches reprennent le poids ordinaire
        donnees = [{**e, "poids": e["poids"] * POIDS_IMAGES} if str(e["message"]).startswith("saisie-7-") and e["message"] not in ordinaires else e for e in donnees]
    if variante == "s7":
        donnees = [{**e, "poids": e["poids"] * POIDS_CONSTATS} if str(e["message"]).startswith("saisie-8-") else e for e in donnees]
    return originaux, donnees, evaluation


def apprendre(variante, numero=None, avec_donnees=False):
    """(modèle, évaluation), et les données apprises si on les demande."""
    originaux, donnees, evaluation = preparer(variante, numero)
    modele, _ = ajuster(originaux, donnees, evaluation or originaux[:1], graine=1, traits_de=traits, **REGLAGES)
    modele = elaguer(modele, ELAGAGE)
    return (modele, evaluation, donnees) if avec_donnees else (modele, evaluation)


def pli(variante, numero):
    return juger(*apprendre(variante, numero))


def juger(modele, evaluation):
    m = evaluer(modele, evaluation, traits_de=traits)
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
        r = analyser(modele, texte, "non_precise", traits)
        vue = r["teinte"] != "aucune"
        if anodine:
            n["anodines"] += 1
            n["anodines_colorees"] += vue
        else:
            n["problemes"] += 1
            n["colorees"] += vue
            n["nommees"] += bool(set(r["criteres"]) & attendus)
    return n


def compter_jeux(variante, seuil=None):
    modele = charger_modele(LIVRE) if variante == "livre" else apprendre(variante)[0]
    if seuil is not None:
        modele = au_seuil(modele, seuil)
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


def apprendre_pli(variante, numero):
    modele, evaluation = apprendre(variante, numero)
    return modele, evaluation, noter(modele, evaluation, traits)


def calibrer_variantes(executeur, variantes=tuple(VARIANTES)):
    """{variante: plis jugés au seuil des autres plis, seuil final, taux}."""
    taches = {v: [executeur.submit(apprendre_pli, v, n) for n in range(25)] for v in variantes}
    sortie = {}
    for v in variantes:
        faits = [t.result() for t in taches[v]]
        notes = [f[2] for f in faits]
        croises, tous = seuils_croises(notes), [x for p in notes for x in p]
        juges = [executeur.submit(juger, au_seuil(m, s), ev) for (m, ev, _), s in zip(faits, croises)]
        seuil = seuil_calibre(tous)
        sortie[v] = {"seuil": seuil, "seuils_des_plis": croises, "taux": taux(tous, seuil), "taux_a_0,5": taux(tous, 0.5),
                     "plis": {str(n): j.result() for n, j in enumerate(juges)}}
    return sortie


def mesurer_calibrees(sortie):
    with ProcessPoolExecutor(10) as e:
        livre = e.submit(compter_jeux, "livre")
        c = calibrer_variantes(e)
        jeux_ = {v: e.submit(compter_jeux, v, c[v]["seuil"]) for v in VARIANTES}
        r = {"plis": {v: c[v].pop("plis") for v in VARIANTES}, "calibrage": c,
             "jeux": {"livre": livre.result(), **{v: t.result() for v, t in jeux_.items()}}}
    mv.ecrire(sortie, r)
    print(json.dumps(c, ensure_ascii=False))
    print("livré", r["jeux"]["livre"])
    rendre_compte(r)


def mesurer_diverses(dossier, sortie, variantes, precedent):
    """Règle : docs/superpowers/specs/2026-12-24-diversite-design.md, puis phrases-longues. Les plis informent ; les bases de test décident."""
    with ProcessPoolExecutor(10) as e:
        finals = {v: e.submit(apprendre, v) for v in variantes}
        c = calibrer_variantes(e, variantes)
        for v in variantes:
            exporter(au_seuil(finals[v].result()[0], c[v]["seuil"]), str(Path(dossier) / f"{v}.js"))
    mesures = {v: [c[v]["plis"][str(n)] for n in range(25)] for v in variantes}
    stockes = json.loads(Path("entrainement/validation-croisee.json").read_text(encoding="utf-8"))["mesures"][precedent]
    mesures[precedent] = [stockes[str(n)] for n in range(25)]
    for v in variantes:
        c[v]["ecarts"] = {k: [round(x, 4) for x in ecart(mesures, v, precedent, k)] for k in ("objectif", "fausses_alertes", "rouge_rappel", "rouge_precision", "familles_f1_macro")}
        c[v]["pertes"] = {g: round(x, 3) for g, x in pertes(mesures, v, precedent).items()}
        print(v, c[v]["seuil"], c[v]["taux"], c[v]["ecarts"], sorted((x, g) for g, x in c[v]["pertes"].items())[:7])
    mv.ecrire(sortie, c)


def adopter(variante="u", sortie=LIVRE):
    """Livre la variante : seuil calibré, description de ce qu'elle a appris, et 25 mesures au seuil des autres plis."""
    from entrainement.finaliser import LIVRE as DESCRIPTION, decrire
    with ProcessPoolExecutor(10) as e:
        final = e.submit(apprendre, variante, None, True)
        faits = list(e.map(apprendre_pli, [variante] * 25, range(25)))
        notes = [f[2] for f in faits]
        tous = [x for p in notes for x in p]
        seuil = seuil_calibre(tous)
        mesures = list(e.map(vc.detailler, [au_seuil(m, s) for (m, _, _), s in zip(faits, seuils_croises(notes))], [f[1] for f in faits], [traits] * 25))
        modele, _, donnees = final.result()
    modele = au_seuil(modele, seuil)
    messages = len({x["message"] for x in exemples(mv.V1 + "base.jsonl") if x["split"] != "test"})
    modele["version"] = f"base-v1/{ENRICHI}/{messages}-messages/" + modele["version"]
    exporter(modele, sortie)
    calibrage = {"seuil": seuil, "plafond": PLAFOND, **{c: round(v, 4) for c, v in taux(tous, seuil).items()}}
    texte = json.dumps({"modele": hashlib.sha256(Path(sortie).read_bytes()).hexdigest()[:16], "calibrage": calibrage, **decrire(donnees, modele["version"])}, ensure_ascii=False, indent=1)
    DESCRIPTION.write_text(texte + "\n", encoding="utf-8", newline="\n")
    chemin = Path("entrainement/validation-croisee.json")
    rapport = json.loads(chemin.read_text(encoding="utf-8"))
    rapport["mesures"][ENRICHI] = {str(n): m for n, m in enumerate(mesures)}
    vc._ecrire(chemin, rapport)
    print(modele["version"], seuil, calibrage)
    for c in ("rouge_rappel", "rouge_precision", "rouge_f1", "fausses_alertes"):
        print(c, round(sum(m[c] for m in mesures) / 25, 4))


def main(args):
    if args[0] == "--adopter":
        return adopter()
    if args[0] == "--diversite":
        return mesurer_diverses(*args[1:], DIVERSES, "N+llm+ajout-q")
    if args[0] == "--longues":
        return mesurer_diverses(*args[1:], LONGUES, "N+llm+ajout-s")
    if args[0] == "--calibrer":
        return mesurer_calibrees(args[1])
    if args[0] == "--exporter":
        with ProcessPoolExecutor(10) as e:
            seuil = calibrer_variantes(e, (args[1],))[args[1]]["seuil"]
        return exporter(au_seuil(apprendre(args[1])[0], seuil), args[2])
    if args[0] == "--controle":
        if Path(args[2]).exists():
            raise SystemExit("contrôle déjà ouvert")
        p = [(l["texte"], l["groupe"] == "anodine", set(l["criteres"]))
             for l in map(json.loads, Path(N + "controle.jsonl").read_text(encoding="utf-8").splitlines()) if not l["rejets"]]
        with ProcessPoolExecutor(10) as e:
            seuil = calibrer_variantes(e, (args[1],))[args[1]]["seuil"]
        ref, n = compter(charger_modele(LIVRE), p), compter(au_seuil(apprendre(args[1])[0], seuil), p)
        resultat = {"seuil": seuil, "livre": ref, args[1]: n, "accepte": sans_recul(ref, n)}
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
    rendre_compte(r)


def rendre_compte(r):
    ref = r["jeux"]["livre"]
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
