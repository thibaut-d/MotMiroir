"""Compliments courts et sincères : lève l'alerte du modèle sur une phrase dont tous les mots sont élogieux, neutres ou peu suspects.

Copié dans app/modele.js ; un test compare les deux. Ne lève jamais une injure de la liste (injures.py).
Règle : docs/superpowers/specs/2026-12-29-eloges-design.md
"""
import json
from functools import lru_cache
from pathlib import Path

from entrainement.pretraitement import emojis, mots, nettoyer, radical

SOURCE = Path(__file__).with_name("eloges.json")
SIGNES = ("?", '"', "...")  # question, citation ou points de suspension : le modèle garde la main


def cle(mot):
    """Forme de comparaison : pluriel, puis e final retirés."""
    if len(mot) > 3 and mot[-1] in "sx":
        mot = mot[:-1]
    return mot[:-1] if len(mot) > 4 and mot[-1] == "e" else mot


@lru_cache(maxsize=4)
def _index(source):
    lex = json.loads(source)
    return {**{n: frozenset(map(cle, lex[n].split())) for n in ("francs", "ambigus", "bloqueurs", "neutres")},
            "expressions": [tuple(x.split()) for x in lex["expressions"]]}


_POIDS = {}


def _poids_rouge(modele):
    tete = modele["tetes"]["rouge"]
    if id(tete) not in _POIDS or _POIDS[id(tete)][0] is not tete:
        if len(_POIDS) > 64:
            _POIDS.clear()
        _POIDS[id(tete)] = (tete, dict(tete["poids"]))
    return _POIDS[id(tete)][1]


def elogieuse(texte, modele):
    """`texte` a déjà perdu ses citations ; `modele["eloges"]` est le contenu de eloges.json."""
    lexique = modele["eloges"]
    propre = nettoyer(texte)
    if any(s in propre for s in SIGNES) or any(e not in lexique["emojis"] for e in emojis(texte)):
        return False
    lex = _index(json.dumps(lexique, ensure_ascii=False))
    m = [x for x in (w.rstrip("'") for w in mots(texte)) if x]
    if not m or len(m) > lexique["longueur"]:
        return False
    pris = set()
    for i in range(len(m)):
        for x in lex["expressions"]:
            if tuple(m[i:i + len(x)]) == x:
                pris.update(range(i, i + len(x)))
    reste = [(i, w, cle(w)) for i, w in enumerate(m) if i not in pris]
    if any(c in lex["bloqueurs"] for _, _, c in reste):
        return False
    # « t'es plus belle » nie, « la plus belle » non ; « si » en tête pose une condition.
    if any(w == "plus" and (i == 0 or m[i - 1] not in ("la", "le", "les")) or w == "si" and i == 0 for i, w, _ in reste):
        return False
    if not pris and not any(c in lex["francs"] for _, _, c in reste):
        return False
    index, poids = modele["traits"], _poids_rouge(modele)
    autres = [w for _, w, c in reste if c not in lex["neutres"] and c not in lex["francs"] and c not in lex["ambigus"]]

    def peu_suspect(w):
        connus = [index[t] for t in ("m:" + w, "s:" + radical(w)) if t in index]
        return bool(connus) and sum(poids.get(i, 0) for i in connus) <= lexique["poids"]
    return len(autres) <= lexique["autres"] and all(map(peu_suspect, autres))


def lire():
    return json.loads(SOURCE.read_text(encoding="utf-8"))
