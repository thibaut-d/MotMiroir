"""Injures et jurons reconnus par une liste, en plus du modèle. Copié dans app/modele.js ; un test compare les deux.

Usage : python -m entrainement.injures MODELE.js SORTIE.js   (copie du modèle, avec le lexique)

Avertissement : injures.json cite de vraies injures, y compris haineuses, pour les reconnaître.
Règle : docs/superpowers/specs/2026-12-29-lexique-injures-design.md
"""
import json
import re
import sys
from functools import lru_cache
from pathlib import Path

from entrainement.pretraitement import _LETTRES, _plier, _reduire, nettoyer

SOURCE = Path(__file__).with_name("injures.json")
# Une lettre masquée compte pour une lettre ; le point ne masque qu'entre deux lettres.
_MOT = re.compile(r"[a-z0-9]+(?:[*#@$.]+[a-z0-9]+)*[*#@$]*")
_MASQUE = re.compile(r"[*#@$.]")
_CHIFFRES = str.maketrans("013457", "oieast")
CADRE = frozenset("""espece de bande t tes tu es vous etes un une des quel quelle quels quelles sale sales gros grosse grosses petit petite
petits petites pauvre pauvres vieux vieil vieille grand grande trop vraiment si tellement tres juste mais toi eh he et hey wesh putain oh ah
ptit ptite ptits ptites pti gro gros pov pauv""".split())
ARTICLES = frozenset("un une des".split())
FIN = frozenset("va toi vous la mec vraiment alors quoi koi hein ou".split())
ADRESSES = (("espece", "de"), ("bande", "de"), ("espece", "d"), ("bande", "d"), ("t", "es"), ("tu", "es"), ("vous", "etes"))
COLLES = frozenset(("tes", "t"))  # « tes con » : aussi un possessif, donc seulement si le mot finit la saisie


# Remplacements dans l'ordre ; mêmes expressions dans app/modele.js, sans regard en arrière (anciens iPhone).
SONS = (("ph", "f"), ("ch", "X"), ("h", ""), ("[ae]i(?=[nm](?:[^aeiouynm]|$))", "i"), ("eau|au", "o"), ("ei|ai", "e"), ("qu|q|c(?![eiy])", "k"),
        ("c", "s"), ("y", "i"), ("z", "s"), ("g(?=[ei])", "j"), ("e(?=[nm][^aeiouynm])", "a"), ("m(?=[bp])", "n"))
SON_MINIMUM = 5  # lettres ; en dessous, la prononciation rapproche trop de mots


def cle(mot):
    """Forme de comparaison : pluriel retiré, lettres doublées réduites dans les mots de six lettres ou plus."""
    if len(mot) >= 4 and mot[-1] in "sx":
        mot = mot[:-1]
    return re.sub(r"(.)\1", r"\1", mot) if len(mot) >= 6 else mot


def son(mot):
    """Prononciation approchée, pour « cretain » ou « enfoirrer ». Trop large pour les mots à double sens (« taré » et « tard »)."""
    for a, b in SONS:
        mot = re.sub(a, b, mot)
    return re.sub("(?:e[rzst]?|[tdsx])$", "", re.sub(r"(.)\1+", r"\1", mot))


def _suite(texte):
    return tuple(cle(m) for m in re.findall("[a-z0-9]+", texte))


@lru_cache(maxsize=4)
def _index(source):
    lex = json.loads(source)
    sortie = {"sauf": [_suite(x) for x in lex["sauf"]]}
    for code in ("A2", "H2"):
        l = lex[code]
        sortie[code] = {"forts": {cle(m) for m in l["forts"]}, "formes": l["forts"] + l["masques"], "expressions": [_suite(x) for x in l["expressions"]],
                        "seuls": [_suite(x) for x in l["seuls"]], "adresses": [_suite(x) for x in l["adresses"]],
                        "entiers": [_suite(x) for x in l["entiers"]], "sales": {cle(m) for m in l["sales"]}}
    listes = [sortie[c][n] for c in ("A2", "H2") for n in ("expressions", "seuls", "adresses", "entiers")]
    sortie["connus"] = {cle(m) for m in lex["sauf_sons"]} | sortie["H2"]["forts"] | {m for l in listes for s in l for m in s}
    sortie["sons"] = {son(m): cle(m) for m in reversed(lex["A2"]["forts"]) if len(m) >= SON_MINIMUM}
    return sortie


def _masque(mot, formes):
    """« c*nnard », « p*** » : même longueur, mêmes lettres visibles."""
    if len(mot) < (5 if "." in mot else 3) or not mot[0].isalpha():
        return False
    motif = re.compile("".join("[a-z]" if _MASQUE.match(c) else c for c in mot))
    return any(motif.fullmatch(f) or motif.fullmatch(f + "s") for f in formes)


def _commence(mots, i, suites):
    return any(mots[i:i + len(s)] == s for s in suites)


def reperer(texte, lexique):
    """Codes trouvés, parmi A2 et H2. `texte` a déjà perdu ses citations ; `lexique` est le contenu de injures.json."""
    lex = _index(json.dumps(lexique, ensure_ascii=False))
    # « b o u f f o n » : quatre lettres isolées ou plus sont recollées.
    colle_lettres = re.sub(r"\b[a-z](?: [a-z]){3,}\b", lambda m: m[0].replace(" ", ""), _plier(_LETTRES.sub(_reduire, nettoyer(texte))), flags=re.ASCII)
    bruts = _MOT.findall(colle_lettres)
    mots, masques = [], []
    for b in bruts:
        if _MASQUE.search(b) and any(_masque(b, lex[c]["formes"]) for c in ("A2", "H2")):
            masques.append(b)
            mots.append(b)
            continue
        # « b@tard » : hors des mots masqués connus, @ et $ valent a et s entre deux lettres.
        b = re.sub("(?<=[a-z])[@$](?=[a-z])", lambda m: "a" if m[0] == "@" else "s", b)
        for m in re.findall("[a-z0-9]+", b):
            m = m.translate(_CHIFFRES) if re.search("[a-z]", m) and re.search("[0-9]", m) else m
            c = cle(m)
            mots.append(lex["sons"].get(son(m), c) if len(m) >= SON_MINIMUM and c not in lex["connus"] and c not in lex["A2"]["forts"] else c)
    mots = tuple(mots)
    i, gardes = 0, []
    while i < len(mots):
        saut = next((len(s) for s in lex["sauf"] if mots[i:i + len(s)] == s), 0)
        gardes.append("" if saut else mots[i])
        i += saut or 1
    mots = tuple(gardes)

    def rapporte(i):
        """« il m'a traité de … », « on me prend pour un … »"""
        if i >= 2 and mots[i - 2] == "pour" and mots[i - 1] in ARTICLES_CLES:
            return True
        return i >= 2 and mots[i - 1] in ("de", "d") and any(m.startswith("trait") for m in mots[max(0, i - 4):i - 1])

    debut = 0
    while debut < len(mots) and mots[debut] in _CADRE_CLES:
        debut += 1
    codes = set()
    for code in ("A2", "H2"):
        l = lex[code]
        if any((m in l["forts"] or (m in masques and _masque(m, l["formes"]))) and not rapporte(i) for i, m in enumerate(mots)):
            codes.add(code)
        if any(_commence(mots, i, l["expressions"]) for i in range(len(mots))):
            codes.add(code)
        # Un mot du cadre peut aussi ouvrir une expression (« gros porc », « vieille peau »).
        for d in range(debut + 1):
            avant = mots[:d]

            def finit(suites):
                return any(mots[d:d + len(s)] == s and all(m in _FIN_CLES for m in mots[d + len(s):]) for s in suites)
            adresse = any(avant[k:k + len(a)] == a for a in _ADRESSES_CLES for k in range(d))
            colle = bool(_COLLES_CLES & set(avant))
            article = bool(ARTICLES_CLES & set(avant))
            if (adresse and _commence(mots, d, l["seuls"] + l["adresses"])
                    or colle and finit(l["seuls"] + l["adresses"])
                    or not article and finit(l["seuls"])
                    or not article and not adresse and finit(l["entiers"])
                    or d and avant[-1] == "sale" and d < len(mots) and mots[d] in l["sales"]):
                codes.add(code)
    return codes


_CADRE_CLES, ARTICLES_CLES, _FIN_CLES, _COLLES_CLES = (frozenset(map(cle, x)) for x in (CADRE, ARTICLES, FIN, COLLES))
_ADRESSES_CLES = tuple(tuple(map(cle, a)) for a in ADRESSES)


def lire():
    return json.loads(SOURCE.read_text(encoding="utf-8"))


if __name__ == "__main__":
    from entrainement.entrainer import exporter
    from entrainement.inference import charger_modele
    exporter({**charger_modele(sys.argv[1]), "injures": lire()}, sys.argv[2])
