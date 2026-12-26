"""Nettoyage du texte et traits du sac de mots.

Toute modification ici doit être reproduite dans app/modele.js et faire
monter PRETRAITEMENT_VERSION : le test de parité JS le vérifie.
"""
import re
import unicodedata

from entrainement.lexiques import LEXIQUES

PRETRAITEMENT_VERSION = 3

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


_IRREGULIERS = {f: v for v, formes in {
    "etre": "suis es est sommes etes sont etais etait etions etiez etaient serai seras sera serons serez seront serais serait seriez seraient sois soit soyez soient ete etre etant",
    "avoir": "ai as a avons avez ont avais avait avions aviez avaient aurai auras aura aurons aurez auront aurais aurait auriez auraient aie aies ait ayez eu avoir ayant",
    "faire": "fais fait faites font faisais faisait faisiez faisaient ferai feras fera ferez feront ferais ferait feriez fasse fasses faire faisant",
    "aller": "vais vas va allons allez vont allais allait alliez iras ira irez iront irais irait iriez aille ailles aller alle allee",
    "pouvoir": "peux peut pouvons pouvez peuvent pouvais pouvait pouviez pourrai pourras pourra pourrez pourrais pourrait pourriez pourrions pourraient pourrons pourront puisse puisses puissent puissiez pu pouvoir",
    "vouloir": "veux veut voulons voulez veulent voulais voulait vouliez voudrais voudrait voudriez voudras voudra veuillez voulu vouloir",
    "devoir": "dois doit devons devez doivent devais devait deviez devrai devras devra devrez devrais devrait devriez du devoir",
    "savoir": "sais sait savons savez savent savais savait saviez saurais saurait sauras sache saches sachez su savoir",
    "dire": "dis dit disons dites disent disais disait disiez dirai diras dira direz dirais dirait dise dire disant",
    "voir": "vois voit voyons voyez voient voyais voyait verras verra verrez verrais vu vue voir",
    "prendre": "prends prend prenons prenez prennent prenais prenait prenne pris prise prendre prendrai prendras",
    "mettre": "mets met mettons mettez mettent mettais mettait mis mise mettre mettra mettras",
    "venir": "viens vient venons venez viennent venais venait venu venue venir viendras viendra viendrez vienne",
}.items() for f in formes.split()}
_TERMINAISONS = sorted("""
issements issement issantes issants issante issant issaient issions issiez issais issait issons issez issent isses isse
ations ation ateurs ateur atrices atrice itions ition ements ement amment emment ances ance ences ence ages age
ivement ivements eusement eusements euses euse eux ives ive ifs if ables able ibles ible iques ique istes iste ites ite
eraient erions eriez erais erait erons erez eront erai eras era iraient irions iriez irais irait irons irez iront irai iras ira
aient ions iez ais ait antes ante ants ant ees ee es e ers er ez ent ons ai as a ies ie irent ir is it i us ue ues u s x
""".split(), key=lambda s: (-len(s), s))


def radical(mot):
    """Radical par règles d'un mot sans accents, sans dictionnaire ; les mots élidés, les nombres et les jetons « <…> » ne changent pas."""
    if mot in _IRREGULIERS:
        return _IRREGULIERS[mot]
    if len(mot) < 4 or not mot.isalpha():
        return mot
    for t in _TERMINAISONS:
        if mot.endswith(t) and len(mot) - len(t) >= (4 if len(t) > 2 else 3):
            mot = mot[:-len(t)]
            break
    return re.sub(r"([b-df-hj-np-qstv-z])\1$", r"\1", mot)


def _signes(propre):
    """Traits typographiques d'un texte nettoyé."""
    t = set()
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
    return t


def traits(texte, registre):
    """Traits binaires d'une phrase, triés et sans doublon : mots, radicaux, paires de radicaux, triples de mots, signes.
    Le modèle ne connaît que les paires et les triples les plus utiles ; les autres sont ignorés."""
    propre = nettoyer(texte)
    m, classes = _jetons(propre)
    r = [radical(x) for x in m]
    return sorted({"r:" + registre, *classes, *("m:" + x for x in m), *("s:" + x for x in r), *(f"p:{a}_{b}" for a, b in zip(r, r[1:])),
                   *(f"w:{a}_{b}_{c}" for a, b, c in zip(m, m[1:], m[2:])), *_signes(propre)})


def traits_v2(texte, registre):
    """Traits de la version 2, jusqu'au modèle u : mots, paires de mots, morceaux de trois lettres, signes. Pour refaire ses mesures."""
    propre = nettoyer(texte)
    m, classes = _jetons(propre)
    t = {"r:" + registre, *classes, *("m:" + x for x in m), *(f"b:{a}_{b}" for a, b in zip(m, m[1:])), *_signes(propre)}
    for x in m:
        if not x.startswith("<"):
            bord = f"<{x.rstrip(chr(39))}>"
            t.update("c:" + bord[i:i + 3] for i in range(len(bord) - 2))
    return sorted(t)
