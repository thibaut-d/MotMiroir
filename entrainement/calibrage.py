"""Règle le seuil de couleur après chaque entraînement, sur des phrases que le modèle n'a pas apprises.

Le seuil choisi est le plus bas qui colore au plus PLAFOND des phrases sans problème.
Une phrase est colorée si et seulement si la tête « rouge » atteint son seuil.
Le seuil des raisons est le plus bas où, parmi les phrases colorées, les raisons affichées restent aussi souvent justes que demandé.
"""
import os

os.environ.setdefault("OMP_NUM_THREADS", "1")

import math
from concurrent.futures import ProcessPoolExecutor

from entrainement.donnees import FAMILLES_ROUGES, cibles
from entrainement.inference import analyser, probabilites
from entrainement.citations import sans_citations
from entrainement.pretraitement import traits

PLAFOND = 0.044  # fausses alertes du modèle N+llm+ajout-n sur les 25 plis
PLANCHER = 0.3
JUSTESSE = 0.4486  # part des raisons affichées à raison par le modèle N+llm+ajout-u, sur les 25 plis
PLIS, REPETITIONS = 5, 5


def noter(modele, evaluation, traits_de=traits):
    """[[probabilité, pose problème, sans aucun problème]] pour chaque phrase."""
    return [[round(analyser(modele, e["texte"], e["registre"], traits_de)["rouge"], 6), "rouge" in cibles(e), e["cible"] == "sans problème"]
            for e in evaluation]


def seuil_calibre(notes, plafond=PLAFOND):
    propres = sorted((p for p, _, sans in notes if sans), reverse=True)
    if not propres:
        return 0.5
    permises = math.floor(plafond * len(propres) + 1e-9)
    if permises >= len(propres):
        return PLANCHER
    # Juste au-dessus de la première phrase sans problème qui ne doit plus être colorée.
    return max(PLANCHER, round((math.floor(propres[permises] * 1000 + 1e-9) + 1) / 1000, 3))


def taux(notes, seuil):
    def part(i):
        groupe = [n[0] >= seuil for n in notes if n[i]]
        return sum(groupe) / len(groupe) if groupe else 0.0
    return {"fausses_alertes": part(2), "reperees": part(1)}


def seuils_croises(plis, plafond=PLAFOND):
    """Pour chaque pli, le seuil réglé sur les autres plis de sa répétition."""
    return [seuil_calibre([x for j, p in enumerate(plis) if j // PLIS == i // PLIS and j != i for x in p], plafond)
            for i in range(len(plis))]


def calibrer(noter_pli, arguments, processus=10):
    """noter_pli(*arguments, numéro) réapprend sans le pli et rend ses notes."""
    numeros = range(PLIS * REPETITIONS)
    if processus == 1:
        plis = [noter_pli(*arguments, n) for n in numeros]
    else:
        with ProcessPoolExecutor(processus) as e:
            plis = [t.result() for t in [e.submit(noter_pli, *arguments, n) for n in numeros]]
    notes = [x for p in plis for x in p]
    seuil = seuil_calibre(notes)
    return {"seuil": seuil, "plafond": PLAFOND, **{c: round(v, 4) for c, v in taux(notes, seuil).items()}}


def raisons(modele):
    """Critères colorés dont l'affichage dépend d'un score ; H1 suit une règle."""
    return [t for t in modele["tetes"] if len(t) == 2 and t[0] in FAMILLES_ROUGES and t != "H1"]


def noter_raisons(modele, evaluation, traits_de=traits):
    """[[score de rouge, [[score du critère, juste]]]] pour chaque phrase."""
    noms, sortie = raisons(modele), []
    for e in evaluation:
        p = probabilites(modele, sans_citations(e["texte"]), e["registre"], traits_de)
        sortie.append([round(p["rouge"], 6), [[round(p[t], 6), t in e["criteres"]] for t in noms]])
    return sortie


def justesse(notes, seuil_rouge, seuil):
    """(part de raisons justes, nombre affiché) parmi les phrases colorées."""
    vues = [j for r, l in notes if r >= seuil_rouge for p, j in l if p >= seuil]
    return (sum(vues) / len(vues) if vues else 1.0), len(vues)


def seuil_des_raisons(notes, seuil_rouge, voulue):
    """Le plus bas, au centième, à partir duquel la justesse ne descend plus sous « voulue »."""
    seuil = 0.9
    for k in range(90, round(PLANCHER * 100) - 1, -1):
        if justesse(notes, seuil_rouge, k / 100)[0] < voulue:
            break
        seuil = k / 100
    return seuil


def raisons_au_seuil(modele, seuil):
    noms = set(raisons(modele))
    return {**modele, "tetes": {n: {**t, "seuil": seuil} if n in noms else t for n, t in modele["tetes"].items()}}


def au_seuil(modele, seuil):
    return {**modele, "tetes": {**modele["tetes"], "rouge": {**modele["tetes"]["rouge"], "seuil": seuil}}}
