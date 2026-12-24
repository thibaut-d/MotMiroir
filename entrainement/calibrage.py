"""Règle le seuil de couleur après chaque entraînement, sur des phrases que le modèle n'a pas apprises.

Le seuil choisi est le plus bas qui colore au plus PLAFOND des phrases sans problème.
Seule la tête « rouge » est réglée : une phrase est colorée si et seulement si elle atteint son seuil.
"""
import os

os.environ.setdefault("OMP_NUM_THREADS", "1")

import math
from concurrent.futures import ProcessPoolExecutor

from entrainement.donnees import cibles
from entrainement.inference import analyser
from entrainement.pretraitement import traits

PLAFOND = 0.044  # fausses alertes du modèle N+llm+ajout-n sur les 25 plis
PLANCHER = 0.3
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


def au_seuil(modele, seuil):
    return {**modele, "tetes": {**modele["tetes"], "rouge": {**modele["tetes"]["rouge"], "seuil": seuil}}}
