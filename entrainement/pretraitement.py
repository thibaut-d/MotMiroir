"""Nettoyage du texte et traits du sac de mots.

Toute modification ici doit être reproduite dans app/modele.js et faire
monter PRETRAITEMENT_VERSION : le test de parité JS le vérifie.
"""
import re
import unicodedata

from entrainement.lexiques import LEXIQUES

PRETRAITEMENT_VERSION = 2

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
_MAJ = re.compile(r"[A-ZÀ-ÖØ-Þ]{2,}")
_LETTRES = re.compile(r"[A-Za-zÀ-ÖØ-öø-ÿ]+")
# Lettres étirées (« nooon ») : minuscules seulement, pour écarter les chiffres
# romains (XIII) ; le w est exclu pour les adresses (www).
ETIRE = re.compile(r"([a-vx-zß-öø-ÿ])\1\1")
# Dans un mot, trois lettres identiques ou plus sont réduites à une seule, sauf le w
# (www) et les nombres romains (XIII, iii).
_REPETEES = re.compile(r"([^wW])\1\1+")
_ROMAIN = re.compile(r"m{0,3}(?:cm|cd|d?c{0,3})(?:xc|xl|l?x{0,3})(?:ix|iv|v?i{0,3})", re.I | re.A)
_GENRE = re.compile("\u200d[\u2640\u2642]")
_MOIS = "janvier|fevrier|mars|avril|mai|juin|juillet|aout|septembre|octobre|novembre|decembre"
_NOMBRE = "(?:[0-9]{1,3}(?: [0-9]{3})+|[0-9]+)(?:[.,][0-9]+)?"


def _emoticone(forme):
    """Une forme qui commence par une lettre, ou finit par une lettre, un chiffre ou
    « ( », est isolée."""
    avant = "(?<![a-z0-9])" if forme[0].isalpha() else ""
    apres = "(?![a-z0-9])" if forme[-1].isalnum() or forme[-1] == "(" else "(?!/)" if forme[-1] == "/" else ""
    return avant + re.escape(forme) + apres


# Balayage de gauche à droite du texte plié ; l'ordre des branches compte.
_JETON = re.compile(
    r"(?P<date>(?<![a-z0-9])(?:(?:0?[1-9]|[12][0-9]|3[01])/(?:0?[1-9]|1[0-2])/(?:[0-9]{4}|[0-9]{2})"
    # Sans année, le mois a deux chiffres : « 24/7 », « 1/2 » et « 10/10 » ne sont pas des dates.
    r"|(?!10/10)(?:0?[1-9]|[12][0-9]|3[01])/(?:0[1-9]|1[0-2])"
    rf"|[0-9]{{1,2}}(?:er)? (?:{_MOIS})(?: [0-9]{{4}})?)(?![a-z0-9]))"
    r"|(?P<heure>(?<![a-z0-9])[0-9]{1,2}(?: ?h(?: ?[0-9]{2})?| heures?|:[0-9]{2})(?![a-z0-9]))"
    rf"|(?P<somme>(?<![a-z0-9]){_NOMBRE} ?(?:€|euros?|eur)(?![a-z0-9]))"
    "|(?P<emoticone>" + "|".join(map(_emoticone, sorted(LEXIQUES["emoticones"], key=lambda f: (-len(f), f)))) + ")"
    "|(?P<emoji>[\u2600-\u27bf\U0001f300-\U0001f3fa\U0001f400-\U0001faff])"
    rf"|(?P<nombre>(?<![a-z0-9]){_NOMBRE}(?![a-z0-9]))"
    r"|(?P<mot>[a-z0-9]+'?)")
_PRENOMS = frozenset(LEXIQUES["prenoms"])
_RIRES = frozenset(LEXIQUES["rires"])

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


def _reduire(m):
    mot = m.group()
    return mot if _ROMAIN.fullmatch(mot) else _REPETEES.sub(r"\1", mot)


def _etire(texte):
    return any(ETIRE.search(m) and not _ROMAIN.fullmatch(m) for m in _LETTRES.findall(texte))


def _jetons(texte):
    """(mots, classes d'émojis) dans l'ordre du texte."""
    propre = _LETTRES.sub(_reduire, nettoyer(texte))
    suite, classes = [], []
    for m in _JETON.finditer(_GENRE.sub("", _plier(propre))):
        genre, valeur = m.lastgroup, m.group()
        if genre == "emoticone":
            classes.append("e:" + LEXIQUES["emoticones"][valeur])
        elif genre == "emoji":
            classes.append("e:" + LEXIQUES["emojis"].get(valeur, "autre"))
        elif genre != "mot":
            suite.append(f"<{genre}>")
        elif valeur in _RIRES:
            classes.append("e:rire")
        elif valeur in LEXIQUES["argot"]:
            suite.extend(LEXIQUES["argot"][valeur])
        elif valeur in _PRENOMS:
            suite.append("<prenom>")
        else:
            suite.append(valeur)
    return suite, classes


def mots(texte):
    """Mots en minuscules, sans accents ; l'élision reste collée au mot élidé.
    Prénoms, nombres, heures, dates et sommes deviennent des jetons « <…> »."""
    return _jetons(texte)[0]


def emojis(texte):
    return _jetons(texte)[1]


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
    m, classes = _jetons(propre)
    t = {"r:" + registre, *classes}
    t.update("m:" + x for x in m)
    t.update(f"b:{a}_{b}" for a, b in zip(m, m[1:]))
    for x in m:
        if x.startswith("<"):
            continue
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
    if _etire(propre):
        t.add("t:etire")
    if '"' in propre:
        t.add("t:guil")
    return sorted(t)
