"""Vecteurs de mots, second essai : dictionnaire complet, contributions précalculées, seuil réglé sur les plis.

Usage : python -m entrainement.vecteurs_complets preparer cc.fr.300.200k.vec
        python -m entrainement.vecteurs_complets mesurer SORTIE.json
        python -m entrainement.vecteurs_complets controler VARIANTE SEUIL SORTIE.json   (une seule fois)

Règle : docs/superpowers/specs/2026-12-23-vecteurs-mots-design.md, « Second essai ».
"""
import os

os.environ.setdefault("OMP_NUM_THREADS", "1")

import json
import sys
from concurrent.futures import ProcessPoolExecutor, as_completed
from functools import lru_cache
from pathlib import Path

import numpy as np

from entrainement import mesure_vecteurs as mv
from entrainement.decision import ALERTES_COURTES, EN_LIGNE, GARDE_FOU, LEGERES, ecart, pertes, sans_perte
from entrainement.donnees import ajoutees, courtes_retenues, exemples, historiques, variantes_llm
from entrainement.entrainer import _frequences, ajuster, elaguer, evaluer
from entrainement.inference import analyser
from entrainement.pretraitement import mots, traits_v2 as traits
from entrainement.validation_croisee import REGLAGES, donnees_du_pli, plis, reperage
from entrainement.vecteurs import LISSAGE, cle, lire

COMPLET = mv.PRIVE + "vecteurs/complet.npz"
VARIANTES = {"X1": (48, None), "X2": (300, None), "X3": (300, 10_000)}  # dimensions, paires gardées
SEUILS = (0.3, 0.35, 0.4, 0.45, 0.5, 0.55, 0.6)
NORME, NIVEAUX = 3, 7


def preparer(source):
    formes, V = lire(source, 10**9)
    np.savez(COMPLET, formes=np.array(formes), V=V.astype(np.float16))


def ponderer(V, dimensions):
    """Vecteurs centrés, normés, réduits si demandé ; les mots fréquents pèsent moins."""
    X = V.astype(np.float32)
    X -= X.mean(axis=0)
    X /= np.linalg.norm(X, axis=1, keepdims=True)
    if dimensions < X.shape[1]:
        _, _, axes = np.linalg.svd(X.T @ X)
        X = X @ axes[:dimensions].T
    p = 1 / np.arange(1, len(X) + 1)
    p /= p.sum()
    return X * (LISSAGE / (LISSAGE + p))[:, None].astype(np.float32)


@lru_cache(1)
def charger(dimensions):
    d = np.load(COMPLET)
    return {str(f): i for i, f in enumerate(d["formes"])}, ponderer(d["V"], dimensions)


class Moyenne:
    def __init__(self, index, table, echelle=1.0):
        self.index, self.table, self.echelle = index, table, echelle

    def __call__(self, texte):
        rangs = [self.index.get(cle(m)) for m in mots(texte) if not m.startswith("<")]
        connus = [i for i in rangs if i is not None]
        if not connus:
            return np.zeros(self.table.shape[1])
        return self.table[connus].sum(axis=0, dtype=np.float64) * self.echelle / len(rangs)


def a_l_echelle(index, table, textes):
    m = Moyenne(index, table)
    normes = [np.linalg.norm(m(t)) for t in textes]
    return Moyenne(index, table, NORME / float(np.mean([n for n in normes if n])))


def precalculer(modele, niveaux=NIVEAUX):
    """Remplace vecteurs et poids par la contribution de chaque mot à chaque tête, arrondie."""
    noms, m = list(modele["denses"]), modele["dense_de"]
    C = m.table @ np.array([modele["denses"][n] for n in noms], dtype=np.float32).T * m.echelle
    if niveaux:
        pas = np.quantile(np.abs(C), 0.999, axis=0) / niveaux
        C = np.clip(np.round(C / pas), -niveaux, niveaux) * pas
    unites = np.eye(len(noms))
    return {**modele, "denses": {n: unites[i].tolist() for i, n in enumerate(noms)}, "dense_de": Moyenne(m.index, C)}


def meilleures_paires(modele, donnees, n):
    df, noms, note = _frequences(donnees, traits), {i: t for t, i in modele["traits"].items()}, {}
    for tete in modele["tetes"].values():
        for i, w in tete["poids"]:
            if noms[i].startswith("b:"):
                note[noms[i]] = note.get(noms[i], 0) + w * w * df[noms[i]]
    return set(sorted(note, key=lambda t: (-note[t], t))[:n])


def apprendre(variante, numero=None):
    if variante == "en ligne":
        return mv.apprendre(variante, numero)
    C, V1 = mv.C, mv.V1
    exs = [e for e in exemples(V1 + "base.jsonl") if e["split"] != "test"]
    messages = {e["message"] for e in exs}
    originaux, donnees, evaluation = donnees_du_pli(
        exs, messages if numero is None else plis(messages)[numero][0], EN_LIGNE,
        variantes_llm(V1 + "augmentation/positifs/positifs.jsonl"), numero or 0,
        historique=historiques(mv.PRIVE + "complement/corpus.json", V1 + "historique/bilan.json"),
        complement=courtes_retenues(C + "apprentissage.jsonl", "complement"), ajout=ajoutees(C + "ajout/apprentissage.jsonl"),
        cible=ajoutees(C + "cible/apprentissage.jsonl", "cible"), polies=ajoutees(C + "cible2/apprentissage.jsonl", "polie"))
    dimensions, paires = VARIANTES[variante]
    dense = a_l_echelle(*charger(dimensions), [e["texte"] for e in originaux])

    def fit(traits_de):
        m, _ = ajuster(originaux, donnees, evaluation or originaux[:1], graine=1, traits_de=traits_de, dense_de=dense, **REGLAGES)
        return elaguer(m, *LEGERES[EN_LIGNE])

    modele, traits_de = fit(traits), traits
    if paires:
        gardees = meilleures_paires(modele, donnees, paires)

        def traits_de(texte, registre):
            return [t for t in traits(texte, registre) if not t.startswith("b:") or t in gardees]
        modele = fit(traits_de)
    return precalculer(modele), traits_de, evaluation


def au_seuil(modele, s):
    return {**modele, "tetes": {**modele["tetes"], "rouge": {**modele["tetes"]["rouge"], "seuil": s}}}


def pli(variante, numero):
    modele, traits_de, evaluation = apprendre(variante, numero)
    sortie = {}
    for s in SEUILS:
        regle = au_seuil(modele, s)
        m = evaluer(regle, evaluation, traits_de)
        sortie[str(s)] = {"objectif": (m["rouge_f1"] + m["familles_f1_macro"]) / 2, "fausses_alertes": m["fausses_alertes_sans_probleme"],
                          "rouge_rappel": m["rouge_rappel"], "rouge_precision": m["rouge_precision"], "familles_f1_macro": m["familles_f1_macro"],
                          "reperage": reperage(regle, evaluation, traits_de)}
    return sortie


def compter(variante, jeux, seuils=SEUILS):
    modele, traits_de, _ = apprendre(variante)
    sortie = {}
    for nom, chemin in jeux.items():
        lignes = [l for l in map(json.loads, Path(chemin).read_text(encoding="utf-8").splitlines()) if not l["rejets"]]
        for s in seuils:
            regle = au_seuil(modele, s)  # une fois par seuil : l'inférence met ce modèle en cache
            n = sortie.setdefault(str(s), {}).setdefault(nom, {})
            for l in lignes:
                c = n.setdefault(l["type"], [0, 0])
                c[0] += analyser(regle, l["texte"], "non_precise", traits_de)["teinte"] != "aucune"
                c[1] += 1
    return sortie


def choisir_seuil(par_seuil, plafond):
    """Le plus bas seuil dont les fausses alertes moyennes restent sous le plafond."""
    return next((s for s in map(str, SEUILS) if np.mean([m["fausses_alertes"] for m in par_seuil[s]]) <= plafond + 1e-12), None)


def mesurer(sortie):
    r = json.loads(Path(sortie).read_text(encoding="utf-8")) if Path(sortie).exists() else {"plis": {}, "jeux": {}}
    with ProcessPoolExecutor(10) as e:
        taches = {e.submit(pli, v, n): (v, str(n)) for v in VARIANTES for n in range(25) if str(n) not in r["plis"].get(v, {})}
        taches.update({e.submit(compter, v, mv.JEUX): ("jeux", v) for v in ("en ligne", *VARIANTES) if v not in r["jeux"]})
        for t in as_completed(taches):
            v, n = taches[t]
            (r["jeux"] if v == "jeux" else r["plis"].setdefault(v, {}))[n] = t.result()
            mv.ecrire(sortie, r)
    stockes = json.loads(Path("entrainement/validation-croisee.json").read_text(encoding="utf-8"))["mesures"]
    mesures = {v: [stockes[v][str(n)] for n in range(25)] for v in (EN_LIGNE, "N+llm+citations")}
    plafond, reference = np.mean([m["fausses_alertes"] for m in mesures[EN_LIGNE]]), r["jeux"]["en ligne"]["0.5"]
    print("en ligne", {j: [sum(c[0] for t, c in n.items() if t != "anodine"), n["anodine"][0]] for j, n in reference.items()})
    for v in VARIANTES:
        par_seuil = {str(s): [r["plis"][v][str(n)][str(s)] for n in range(25)] for s in SEUILS}
        choisi = choisir_seuil(par_seuil, plafond)
        print("==", v, "seuil choisi", choisi)
        for s in map(str, SEUILS):
            mesures[v] = par_seuil[s]
            jeux = r["jeux"][v][s]
            print("  ", s, {c: round(float(np.mean([m[c] for m in par_seuil[s]])), 4) for c in ("objectif", "rouge_rappel", "fausses_alertes")},
                  {j: [sum(c[0] for t, c in n.items() if t != "anodine"), n["anodine"][0]] for j, n in jeux.items()})
            if s == choisi:
                o, f = ecart(mesures, v, EN_LIGNE, "objectif"), ecart(mesures, v, EN_LIGNE, "fausses_alertes")
                print("   conditions", {"1": o[1] > 0 or f[2] < 0, "2": o[0] >= GARDE_FOU and f[0] <= ALERTES_COURTES,
                                        "3": sans_perte(mesures, v, EN_LIGNE) and sans_perte(mesures, v),
                                        "4": all(mv.verdict_jeu(reference[j], jeux[j]) for j in mv.JEUX)},
                      "objectif", [round(x, 4) for x in o], "rappel", [round(x, 4) for x in ecart(mesures, v, EN_LIGNE, "rouge_rappel")])
                print("   pires types", sorted((round(x, 3), g) for g, x in pertes(mesures, v, EN_LIGNE).items())[:4], "jeux", jeux)


def controler(variante, seuil, sortie):
    jeu = {"controle": mv.C + "recours/controle.jsonl"}
    with ProcessPoolExecutor(2) as e:
        a, b = e.submit(compter, "en ligne", jeu, (0.5,)), e.submit(compter, variante, jeu, (float(seuil),))
        a, b = a.result()["0.5"]["controle"], b.result()[str(float(seuil))]["controle"]
    r = {"en ligne": a, variante: b, "seuil": float(seuil), "accepte": mv.verdict_jeu(a, b)}
    mv.ecrire(sortie, r)
    print(json.dumps(r, ensure_ascii=False))


if __name__ == "__main__":
    {"preparer": preparer, "mesurer": mesurer, "controler": controler}[sys.argv[1]](*sys.argv[2:])
