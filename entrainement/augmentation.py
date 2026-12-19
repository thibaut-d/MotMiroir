"""Augmentation qui conserve les étiquettes, pour les phrases d'entraînement.

Opérations : accents retirés (saisie sur téléphone), mots supprimés au hasard,
prénoms remplacés, ponctuation finale retirée et minuscule initiale. Une
phrase qui porte H1 garde sa casse et sa ponctuation, et ses mots en
capitales ne sont jamais supprimés.
"""
import re
import unicodedata

PRENOMS = (
    "Karim Élodie Sophie Thomas Nadia Julien Camille Yasmine Lucas Inès Hugo "
    "Léa Mehdi Chloé Antoine Fatou Pierre Manon Rachid Sarah Nicolas Amina "
    "Louis Clara Samir Emma Théo Aïcha Paul Julie Vincent Leïla Marc Laura "
    "Hélène Kevin Céline Bruno Mélanie Olivier Sylvie Jérôme Nathalie David "
    "Isabelle Mathieu Aurélie Romain Sandrine Bastien Marine Ibrahim Zoé"
).split()
_PRENOMS = set(PRENOMS)
_MAJ = re.compile(r"^[A-ZÀ-ÖØ-Þ'’]{2,}\W*$")


def _sans_accents(texte):
    return "".join(c for c in unicodedata.normalize("NFD", texte)
                   if unicodedata.category(c) != "Mn")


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
             or (proteger_maj and _MAJ.match(b))]
    return " ".join(garde) if len(garde) >= 3 else texte


def _ponctuation(texte):
    t = texte.rstrip(".")
    return t[:1].lower() + t[1:] if t else t


def augmenter(ex, rng, n):
    if ex["split"] != "entrainement":
        raise ValueError("seules les phrases d'entraînement sont augmentées")
    h1 = "H1" in ex["criteres"]
    operations = ["suppression", "prenoms"] if h1 else \
        ["accents", "suppression", "prenoms", "ponctuation"]
    variantes = []
    for _ in range(n):
        texte = ex["texte"]
        for op in rng.sample(operations, k=rng.choice((1, 2))):
            if op == "accents":
                texte = _sans_accents(texte)
            elif op == "suppression":
                texte = _suppression(texte, rng, proteger_maj=h1)
            elif op == "prenoms":
                texte = _prenoms(texte, rng)
            else:
                texte = _ponctuation(texte)
        variantes.append({**ex, "texte": texte, "augmente": True})
    return variantes
