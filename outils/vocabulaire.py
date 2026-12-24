"""Enrichissement du vocabulaire : réunion des lots, annotation à l'aveugle de toutes les phrases, puis tri.

Usage :
  python -m outils.vocabulaire reunir [vocabulaire | classes]
  python -m outils.vocabulaire trancher [vocabulaire | classes]

Règle : docs/superpowers/specs/2026-12-23-vocabulaire-design.md. Aucune phrase n'est affichée.
"""
import json
import random
import sys
from collections import Counter

from entrainement.donnees import FAMILLES_ROUGES, exemples
from outils.cible import reunir
from outils.complement import PRIVE, PUBLIC, _ecrire, _lire

GRAINE = 2041
LOTS = {"vocabulaire": (10, 8), "classes": (4, 2)}  # rédacteurs, annotateurs
JEUX = {"vocabulaire": ("mesure", "controle"), "classes": ()}  # écrits à part, jamais appris


def _jsonl(f):
    return [json.loads(l) for l in f.read_text(encoding="utf-8").splitlines() if l.strip()]


def trancher(lignes, annotations):
    """Garde les phrases dont l'annotation confirme le statut, avec leurs critères et leurs codes incertains."""
    notes = {a["id"]: a for a in annotations}
    if len(notes) != len(annotations) or set(notes) != {l["id"] for l in lignes if not l["rejets"]}:
        raise ValueError("annotations manquantes, en double ou en trop")
    sortie = []
    for l in lignes:
        a = notes.get(l["id"])
        if a is None:
            sortie.append(l)
            continue
        rouge = any(c[0] in FAMILLES_ROUGES for c in a["criteres"])
        confirmee = rouge if l["groupe"] == "blessante" else not a["criteres"]
        sortie.append({**l, "criteres": a["criteres"], "incertain": a.get("incertain", []),
                       "rejets": [] if confirmee else ["désaccord"]})
    return sortie


def main(action, nom="vocabulaire"):
    dossier, (redacteurs, annotateurs) = PUBLIC / nom, LOTS[nom]
    if action == "reunir":
        reservees = (exemples("donnees/v1/base.jsonl") + _jsonl(PUBLIC / "controle.jsonl") + _jsonl(PRIVE / "controle-historique.jsonl")
                     + _jsonl(PUBLIC / "cible/mesure-brute.jsonl") + _jsonl(PUBLIC / "recours/mesure-brute.jsonl"))
        connues = reservees + _lire(PRIVE / "corpus.json") + [
            p for d in (".", "ajout", "cible", "cible2") for p in _jsonl(PUBLIC / d / "apprentissage.jsonl")]
        if nom == "classes":
            reservees += [l for j in JEUX["vocabulaire"] for l in _jsonl(PUBLIC / f"vocabulaire/{j}.jsonl")]
            reservees += _jsonl(PUBLIC / "parle/mesure-brute.jsonl")
            connues += reservees + [p for d in ("recours", "parle", "vocabulaire") for p in _jsonl(PUBLIC / d / "apprentissage.jsonl")]
        lots = [_lire(dossier / f"redaction-{k + 1:0{len(str(redacteurs))}d}.json") for k in range(redacteurs)]
        lignes, jeux = reunir(lots, [{**p, "jeu": j} for j in JEUX[nom] for p in _lire(dossier / f"redaction-{j}.json")], reservees, connues)
        toutes = [{c: v for c, v in l.items() if c != "verifiee"} | {"jeu": l.get("jeu", "apprentissage")} for l in lignes + jeux]
        _ecrire(dossier / "phrases.jsonl", toutes, lignes=True)
        s = [{c: l[c] for c in ("id", "registre", "texte")} for l in toutes if not l["rejets"]]
        random.Random(GRAINE).shuffle(s)
        for k in range(annotateurs):
            _ecrire(dossier / f"a-annoter-{k + 1}.json", s[k::annotateurs])
        print("à annoter", len(s), Counter((l["jeu"], l["groupe"], *l["rejets"]) for l in toutes))
    elif action == "trancher":
        finales = trancher(_jsonl(dossier / "phrases.jsonl"), [a for k in range(annotateurs) for a in _lire(dossier / f"annotations-{k + 1}.json")])
        for j in ("apprentissage", *JEUX[nom]):
            _ecrire(dossier / f"{j}.jsonl", [l for l in finales if l["jeu"] == j], lignes=True)
        print(Counter((l["jeu"], l["groupe"], *l["rejets"]) for l in finales))
        print("critères appris", sorted(Counter(c for l in finales if l["jeu"] == "apprentissage" and not l["rejets"] for c in l["criteres"]).items()))
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main(*sys.argv[1:])
