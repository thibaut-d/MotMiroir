"""Augmentation qui conserve les étiquettes, pour les phrases d'entraînement.

Opérations : mots neutres remplacés, mots supprimés au hasard, faute de frappe
(deux lettres inversées ou une lettre omise). Les mots protégés, qui portent les
critères, ne sont jamais touchés. Le prétraitement retire déjà accents, majuscules
et prénoms : les modifier n'apprendrait rien. Si une variante a les mêmes traits que
l'original, une faute de frappe est ajoutée. Une phrase qui porte H1 garde ses mots
en capitales et sa ponctuation.
"""
import json
import re
from pathlib import Path

from entrainement.pretraitement import ETIRE, traits_v2 as traits

_LEXIQUE = json.loads(Path(__file__).with_name("synonymes.json").read_text(encoding="utf-8"))
SYNONYMES = _LEXIQUE["synonymes"]
PROTEGES = _LEXIQUE["proteges"]
_PROTEGES = re.compile(r"(?<!\w)(?:" + "|".join(
    re.escape(p) + ("" if p.endswith("'") else r"(?!\w)")
    for p in sorted(PROTEGES, key=len, reverse=True)) + ")", re.I)
_MAJ = re.compile(r"^[A-ZÀ-ÖØ-Þ'’]{2,}\W*$")


def _zones(texte):
    return [m.span() for m in _PROTEGES.finditer(texte.replace("’", "'"))]


def _touche(debut, fin, zones):
    return any(debut < b and a < fin for a, b in zones)


def _bouts(texte):
    """[(mot séparé par des espaces, protégé ?)]"""
    zones = _zones(texte)
    return [(m.group(), _touche(*m.span(), zones)) for m in re.finditer(r"[^ ]+", texte)]


def _synonymes(texte, rng):
    zones = _zones(texte)
    candidats = [m for m in re.finditer(r"[\w-]+", texte)
                 if m.group().lower() in SYNONYMES and not _touche(*m.span(), zones)
                 and not _MAJ.match(m.group())]
    choisis = rng.sample(candidats, min(len(candidats), rng.choice((1, 2))))
    for m in sorted(choisis, key=lambda m: -m.start()):
        mot = rng.choice(SYNONYMES[m.group().lower()])
        if m.group()[0].isupper():
            mot = mot[0].upper() + mot[1:]
        texte = texte[:m.start()] + mot + texte[m.end():]
    return texte


def _suppression(texte, rng, proteger_maj):
    bouts = _bouts(texte)
    if len(bouts) <= 4:
        return texte
    garde = [b for b, protege in bouts
             if protege or rng.random() >= 0.12 or not any(c.isalpha() for c in b)
             or (proteger_maj and (_MAJ.match(b) or not b.isalpha() or ETIRE.search(b)))]
    return " ".join(garde) if len(garde) >= 3 else texte


def _faute(texte, rng):
    marques = _bouts(texte)
    bouts = [b for b, _ in marques]
    candidats = [i for i, (b, protege) in enumerate(marques)
                 if not protege and len(b) >= 4 and b.isalpha() and not _MAJ.match(b) and not ETIRE.search(b)]
    if not candidats:
        return texte
    i = rng.choice(candidats)
    mot = bouts[i]
    k = rng.randrange(1, len(mot) - 1)
    if rng.random() < 0.5:
        mot = mot[:k] + mot[k + 1] + mot[k] + mot[k + 2:]
    else:
        mot = mot[:k] + mot[k + 1:]
    if ETIRE.search(mot):
        return texte
    bouts[i] = mot
    return " ".join(bouts)


def augmenter(ex, rng, n):
    if ex["split"] != "entrainement":
        raise ValueError("seules les phrases d'entraînement sont augmentées")
    h1 = "H1" in ex["criteres"]
    origine = traits(ex["texte"], ex["registre"])
    operations = {"suppression": lambda x: _suppression(x, rng, proteger_maj=h1),
                  "synonymes": lambda x: _synonymes(x, rng),
                  "faute": lambda x: _faute(x, rng)}
    variantes = []
    for _ in range(n):
        texte = ex["texte"]
        for op in rng.sample(sorted(operations), k=rng.choice((1, 2))):
            texte = operations[op](texte)
        for _ in range(20):  # une inversion de deux lettres égales ne change rien
            if traits(texte, ex["registre"]) != origine:
                break
            texte = _faute(texte, rng)
        variantes.append({**ex, "texte": texte, "augmente": True})
    return variantes


def variantes_regles(originaux, sources_rares, rng):
    """Une variante par phrase, trois de plus pour les phrases sources_rares."""
    return [v for e in originaux
            for v in augmenter(e, rng, 4 if (e["message"], e["index"]) in sources_rares else 1)]
