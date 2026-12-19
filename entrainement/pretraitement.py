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
# Espaces reconnues, listées explicitement : \s n'a pas la même définition en
# Python et en JS. app/modele.js reprend exactement cette liste.
BLANCS = ("\t\n\v\f\r \u00a0\u1680" + "".join(chr(c) for c in range(0x2000, 0x200B))
          + "\u2028\u2029\u202f\u205f\u3000\ufeff")
ESPACES = re.escape(BLANCS)
_ESPACES = re.compile(f"[{ESPACES}]+")
_MOT = re.compile(r"[a-z0-9]+'?")
_MAJ = re.compile(r"[A-ZÀ-ÖØ-Þ]{2,}")
_LETTRES = re.compile(r"[A-Za-zÀ-ÖØ-öø-ÿ]+")
# Lettres étirées (« nooon ») : minuscules seulement, pour écarter les chiffres
# romains (XIII) ; le w est exclu pour les adresses (www).
ETIRE = re.compile(r"([a-vx-zß-öø-ÿ])\1\1")
# Mots courts en capitales qui marquent l'insistance ; les sigles (RH, CAF) n'y sont pas.
MOTS_COURTS = frozenset("""
a ai as ca ce et il je la le les lui ma mais mal me mes moi mon ne ni non nous on ou oui pas
plus que qui rien sa se ses si son ta te tes toi ton tous tout tu un une va vais vas vous fin
faux vrai stop ici bien trop deux elle eux dit fait meme jamais
""".split())


def nettoyer(texte):
    texte = unicodedata.normalize("NFC", texte)
    for a, b in _REMPLACEMENTS.items():
        texte = texte.replace(a, b)
    return _ESPACES.sub(" ", texte).strip(" ")


def _plier(texte):
    decompose = unicodedata.normalize("NFD", texte.lower())
    return "".join(c for c in decompose if unicodedata.category(c) != "Mn")


def mots(texte):
    """Mots en minuscules, sans accents ; l'élision reste collée au mot élidé."""
    return _MOT.findall(_plier(nettoyer(texte)).replace("'", "' "))


def _crie(texte):
    """Cri : un mot de 5 capitales ou plus, un mot courant en capitales
    (« TU », « PAS »), ou deux mots en capitales de suite."""
    bouts = _LETTRES.findall(texte)
    en_maj = [bool(_MAJ.fullmatch(b)) for b in bouts]
    if any(m and (len(b) >= 5 or _plier(b) in MOTS_COURTS) for b, m in zip(bouts, en_maj)):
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
    if "?!" in propre or "!?" in propre:
        t.add("t:?!")
    if ETIRE.search(propre):
        t.add("t:etire")
    if '"' in propre:
        t.add("t:guil")
    return sorted(t)
