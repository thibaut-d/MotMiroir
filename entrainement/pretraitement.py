"""Nettoyage du texte et traits du sac de mots.

Toute modification ici doit être reproduite dans app/modele.js et faire
monter PRETRAITEMENT_VERSION : le test de parité JS le vérifie.
"""
import re
import unicodedata

PRETRAITEMENT_VERSION = 1

_REMPLACEMENTS = {
    "\u2019": "'", "\u2018": "'", "\u02bc": "'", "`": "'",
    "\u00ab": '"', "\u00bb": '"', "\u201c": '"', "\u201d": '"',
    "\u00a0": " ", "\u202f": " ", "\u2009": " ",
    "\u2026": "...",
}
_MOT = re.compile(r"[a-z0-9]+'?")
_MAJ = re.compile(r"[A-ZÀ-ÖØ-Þ]{2,}")
_LETTRES = re.compile(r"[A-Za-zÀ-ÖØ-öø-ÿ]+")


def nettoyer(texte):
    texte = unicodedata.normalize("NFC", texte)
    for a, b in _REMPLACEMENTS.items():
        texte = texte.replace(a, b)
    return " ".join(texte.split())


def _plier(texte):
    decompose = unicodedata.normalize("NFD", texte.lower())
    return "".join(c for c in decompose if unicodedata.category(c) != "Mn")


def mots(texte):
    """Mots en minuscules, sans accents ; l'élision reste collée au mot élidé."""
    return _MOT.findall(_plier(nettoyer(texte)).replace("'", "' "))


def _crie(texte):
    """Cri : un mot de 5 capitales ou plus, ou deux mots en capitales de suite."""
    bouts = _LETTRES.findall(texte)
    en_maj = [bool(_MAJ.fullmatch(b)) for b in bouts]
    if any(m and len(b) >= 5 for b, m in zip(bouts, en_maj)):
        return True
    return any(a and b for a, b in zip(en_maj, en_maj[1:]))


def traits(texte, registre):
    """Traits binaires d'une phrase, triés et sans doublon."""
    propre = nettoyer(texte)
    m = mots(propre)
    t = {"r:" + registre}
    t.update("m:" + x for x in m)
    t.update(f"b:{a}_{b}" for a, b in zip(m, m[1:]))
    for x in m:
        x = x.rstrip("'")
        bord = f"<{x}>"
        t.update("c:" + bord[i:i + 3] for i in range(len(bord) - 2))
    if _crie(propre):
        t.add("t:maj")
    if "!!" in propre:
        t.add("t:!!")
    if "??" in propre:
        t.add("t:??")
    if "?" in propre:
        t.add("t:?")
    if "..." in propre:
        t.add("t:...")
    if '"' in propre:
        t.add("t:guil")
    return sorted(t)
