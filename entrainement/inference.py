"""Inférence de référence, en Python standard.

app/modele.js reproduit exactement ces fonctions ; le test de parité le vérifie.
"""
import json
import math
import re
from pathlib import Path

from entrainement.pretraitement import traits
from outils.score import SEUIL, score, teinte

_FIN = re.compile(r"(?<=[.!?…])\s+(?=[A-ZÀ-ÖØ-Þ\"«])")
_ABREV = re.compile(r"(?:^|\s)(?:M|Mme|Mlle|Dr|Pr|St|[A-Z])\.$")
_CRITERE = re.compile(r"^[A-H][0-9]$")
_ATOUT = re.compile(r"^P[0-9]$")


def charger_modele(chemin):
    texte = Path(chemin).read_text(encoding="utf-8").strip()
    if texte.startswith("window."):
        texte = texte.split("=", 1)[1].strip().rstrip(";")
    return json.loads(texte)


def decouper(texte):
    """Phrases d'un texte : fins de phrase suivies d'une majuscule, ou retours à la ligne."""
    phrases = []
    for ligne in texte.split("\n"):
        morceaux = []
        for m in _FIN.split(ligne.strip()):
            if morceaux and _ABREV.search(morceaux[-1]):
                morceaux[-1] += " " + m
            else:
                morceaux.append(m)
        phrases.extend(m for m in morceaux if m.strip())
    return phrases


def _sigmoide(z):
    return 1 / (1 + math.exp(-z)) if z >= 0 else math.exp(z) / (1 + math.exp(z))


def probabilites(modele, texte, registre):
    index = modele["traits"]
    actifs = {index[t] for t in traits(texte, registre) if t in index}
    sortie = {}
    for nom, tete in modele["tetes"].items():
        z = tete["biais"]
        for i, w in tete["poids"]:
            if i in actifs:
                z += w
        sortie[nom] = _sigmoide(z)
    return sortie


def analyser(modele, texte, registre):
    """Critères, familles, score et teinte d'une phrase."""
    if not texte.strip():
        return {"criteres": {}, "atouts": {}, "familles": [], "score": 0.0,
                "teinte": "aucune", "rouge": 0.0}
    p = probabilites(modele, texte, registre)
    retenu = {n for n, v in p.items() if v >= modele["tetes"][n]["seuil"]}
    criteres = {c: modele["gravites"][c] for c in sorted(retenu) if _CRITERE.match(c)}
    atouts = {c: modele["gravites"][c] for c in sorted(retenu) if _ATOUT.match(c)}
    familles = sorted(n[4:] for n in retenu if n.startswith("fam:"))
    s = score(criteres, atouts)
    if s < SEUIL and "rouge" in retenu:
        s = SEUIL
    return {"criteres": criteres, "atouts": atouts, "familles": familles,
            "score": s, "teinte": teinte(s), "rouge": p.get("rouge", 0.0)}
