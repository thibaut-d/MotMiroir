"""Augmentation qui conserve les étiquettes, pour les phrases d'entraînement.

Opérations : mots supprimés au hasard, prénoms remplacés, faute de frappe
(deux lettres inversées ou une lettre omise). Le prétraitement retire déjà
accents et majuscules : les modifier n'apprendrait rien. Si une variante a
les mêmes traits que l'original, une faute de frappe est ajoutée. Une phrase
qui porte H1 garde ses mots en capitales et sa ponctuation.
"""
import re

from entrainement.pretraitement import ETIRE, traits

PRENOMS = (
    "Karim Élodie Sophie Thomas Nadia Julien Camille Yasmine Lucas Inès Hugo "
    "Léa Mehdi Chloé Antoine Fatou Pierre Manon Rachid Sarah Nicolas Amina "
    "Louis Clara Samir Emma Théo Aïcha Paul Julie Vincent Leïla Marc Laura "
    "Hélène Kevin Céline Bruno Mélanie Olivier Sylvie Jérôme Nathalie David "
    "Isabelle Mathieu Aurélie Romain Sandrine Bastien Marine Ibrahim Zoé"
).split()
_PRENOMS = set(PRENOMS)
_MAJ = re.compile(r"^[A-ZÀ-ÖØ-Þ'’]{2,}\W*$")


def _prenoms(texte, rng):
    def changer(m):
        return rng.choice([p for p in PRENOMS if p != m.group(0)])
    return re.sub(r"\b\w+\b", lambda m: changer(m) if m.group(0) in _PRENOMS else m.group(0), texte)


def _suppression(texte, rng, proteger_maj):
    bouts = texte.split(" ")
    if len(bouts) <= 4:
        return texte
    garde = [b for b in bouts
             if rng.random() >= 0.12 or not any(c.isalpha() for c in b)
             or (proteger_maj and (_MAJ.match(b) or not b.isalpha() or ETIRE.search(b)))]
    return " ".join(garde) if len(garde) >= 3 else texte


def _faute(texte, rng):
    bouts = texte.split(" ")
    candidats = [i for i, b in enumerate(bouts)
                 if len(b) >= 4 and b.isalpha() and not _MAJ.match(b) and not ETIRE.search(b)]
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
                  "prenoms": lambda x: _prenoms(x, rng),
                  "faute": lambda x: _faute(x, rng)}
    variantes = []
    for _ in range(n):
        texte = ex["texte"]
        for op in rng.sample(sorted(operations), k=rng.choice((1, 2))):
            texte = operations[op](texte)
        if traits(texte, ex["registre"]) == origine:
            texte = _faute(texte, rng)
        variantes.append({**ex, "texte": texte, "augmente": True})
    return variantes


def variantes_regles(originaux, sources_rares, rng):
    """Une variante par phrase, trois de plus pour les phrases sources_rares."""
    return [v for e in originaux
            for v in augmenter(e, rng, 4 if (e["message"], e["index"]) in sources_rares else 1)]
