"""Petit dictionnaire de vecteurs de mots, tiré des vecteurs français de fastText (CC BY-SA 3.0).

Usage : python -m entrainement.vecteurs cc.fr.300.200k.vec SORTIE.npz

Voir docs/superpowers/specs/2026-12-23-vecteurs-mots-design.md.
"""
import re
import sys
from functools import lru_cache

import numpy as np

from entrainement.pretraitement import _plier, mots, traits_v2 as traits

MOTS_MOYENNE, DIMENSIONS, NIVEAUX = 25_000, 48, 7  # 4 bits : de -7 à 7
MOTS_VOISINS, RARE, VOISINS, COSINUS = 40_000, 5, 2, 0.5
LISSAGE = 0.001
_MOT = re.compile(r"[a-zœæ][a-zœæ'-]*")


def cle(mot):
    return _plier(mot.replace("’", "'")).strip("'-")


def lire(chemin, n=MOTS_VOISINS):
    """n premières formes distinctes, de la plus fréquente à la plus rare, et leurs vecteurs."""
    formes, vecteurs = {}, []
    with open(chemin, encoding="utf-8", errors="replace", newline="\n") as f:
        next(f)
        for ligne in f:
            mot, *v = ligne.rstrip().split(" ")
            c = cle(mot)
            if len(v) == 300 and _MOT.fullmatch(c) and c not in formes:
                formes[c] = len(formes)
                vecteurs.append(np.array(v, dtype=np.float32))
                if len(formes) == n:
                    break
    return list(formes), np.array(vecteurs)


def reduire(V):
    """Centrage, réduction de dimension, poids des mots selon leur rang, puis arrondi à 4 bits."""
    X = V - V.mean(axis=0)
    X /= np.linalg.norm(X, axis=1, keepdims=True)
    _, _, axes = np.linalg.svd(X.T @ X)
    X = X @ axes[:DIMENSIONS].T
    p = 1 / np.arange(1, len(X) + 1)
    p /= p.sum()
    X *= (LISSAGE / (LISSAGE + p))[:, None]
    pas = np.quantile(np.abs(X), 0.995) / NIVEAUX
    return np.clip(np.round(X / pas), -NIVEAUX, NIVEAUX).astype(np.int8)


def preparer(source, sortie):
    formes, V = lire(source)
    unitaires = V - V.mean(axis=0)
    unitaires /= np.linalg.norm(unitaires, axis=1, keepdims=True)
    np.savez_compressed(sortie, formes=np.array(formes), unitaires=unitaires.astype(np.float16), petits=reduire(V[:MOTS_MOYENNE]))


@lru_cache(1)
def charger(chemin):
    d = np.load(chemin)
    formes = [str(x) for x in d["formes"]]
    return {f: i for i, f in enumerate(formes)}, formes, d["unitaires"].astype(np.float32), d["petits"].astype(np.float64)


class Moyenne:
    """Moyenne des vecteurs des mots connus du dictionnaire, à l'échelle demandée sur `textes`."""

    def __init__(self, chemin, norme, textes):
        self.index, _, _, self.petits = charger(chemin)
        self.echelle = 1.0
        normes = [np.linalg.norm(self(t)) for t in textes]
        self.echelle = norme / float(np.mean([n for n in normes if n]))

    def __call__(self, texte):
        rangs = [self.index.get(cle(m), len(self.petits)) for m in mots(texte) if not m.startswith("<")]
        connus = [i for i in rangs if i < len(self.petits)]
        if not connus:
            return np.zeros(self.petits.shape[1])
        return self.petits[connus].sum(axis=0) * self.echelle / len(rangs)


class Voisins:
    """Traits habituels, plus les voisins fréquents des mots rares ou inconnus de `donnees`."""

    def __init__(self, chemin, donnees):
        self.index, _, U, _ = charger(chemin)
        sources = {}
        for e in donnees:
            sources.setdefault((e["message"], e["index"]), set()).update(m for m in mots(e["texte"]) if not m.startswith("<"))
        vus = {}
        for s in sources.values():
            for m in s:
                vus[m] = vus.get(m, 0) + 1
        self.frequents = {m for m, n in vus.items() if n >= RARE}
        self.cibles = sorted(m for m in self.frequents if cle(m) in self.index)
        self.matrice = U[[self.index[cle(m)] for m in self.cibles]]
        self.U, self.memo = U, {}

    def voisins(self, mot):
        if mot not in self.memo:
            i = self.index.get(cle(mot))
            sortie = ()
            if i is not None:
                s = self.matrice @ self.U[i]
                sortie = tuple(self.cibles[j] for j in np.argsort(-s)[:VOISINS] if s[j] >= COSINUS)
            self.memo[mot] = sortie
        return self.memo[mot]

    def __call__(self, texte, registre):
        t = set(traits(texte, registre))
        for m in mots(texte):
            if not m.startswith("<") and m not in self.frequents:
                t.update("m:" + v for v in self.voisins(m))
        return sorted(t)


if __name__ == "__main__":
    preparer(*sys.argv[1:])
