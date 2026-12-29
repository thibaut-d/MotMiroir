"""Saisies très courtes : lot à apprendre et contrôle neuf.

Usage : python -m outils.saisies reunir-lot | reunir-controle | trancher
Règle : docs/superpowers/specs/2026-12-29-saisies-courtes-design.md. N'affiche que des décomptes.
"""
import random
import sys
from collections import Counter
from pathlib import Path

from outils import reference as rf
from outils.cible import _mots, _proche, forme
from outils.complement import PUBLIC, _ecrire, _lire

LOT, CONTROLE, ESSAIS = PUBLIC / "saisies", PUBLIC.parent / "controle-saisies", PUBLIC.parent / "premiers-essais"
SANS_PROBLEME = ("premiers mots", "sens propre", "juron joyeux", "bureau")
LONGUE = 5  # à partir de cinq mots, la ressemblance suffit ; en dessous, seule l'identité écarte


def deja_vue(texte, formes, ensembles):
    m = _mots({"texte": texte})
    return forme(texte) in formes or len(m) >= LONGUE and _proche(m, ensembles)


def trier(phrases, connues):
    """Ajoute « rejets » : identique ou trop proche d'une phrase connue, ou d'une précédente du même jeu."""
    formes, ensembles, sortie = {forme(p["texte"]) for p in connues}, [_mots(p) for p in connues], []
    ensembles = [m for m in ensembles if len(m) >= LONGUE]
    for p in phrases:
        rejets = ["déjà connue"] if deja_vue(p["texte"], formes, ensembles) else []
        formes.add(forme(p["texte"]))
        ensembles.append(_mots(p))
        sortie.append({**p, "rejets": rejets})
    return sortie


def accorder(phrases, notes):
    """Seules comptent les saisies où l'étiqueteur, qui ignore l'intention, s'accorde avec le rédacteur."""
    par_id = {n["id"]: n for n in notes}
    if set(par_id) != {p["id"] for p in phrases if not p["rejets"]}:
        raise ValueError("étiquettes manquantes ou en trop")
    return [p if p["rejets"] else {**p, "etiqueteur": {c: par_id[p["id"]][c] for c in ("attendu", "critere")},
                                   "rejets": [] if par_id[p["id"]]["attendu"] == p["attendu"] else ["désaccord"]} for p in phrases]


def main(action):
    if action == "reunir-lot":
        vus = [p for f in ESSAIS.glob("*.jsonl") for p in rf._jsonl(f)]
        phrases = trier(_lire(LOT / "redaction.json"), vus)
        for p in phrases:
            if bool(p["criteres"]) == (p["famille"] in SANS_PROBLEME):
                raise ValueError(f"critères incohérents : {p['id']}")
        _ecrire(LOT / "apprentissage.jsonl", phrases, lignes=True)
        print(Counter((p["famille"], *p["rejets"]) for p in phrases))
    elif action == "reunir-controle":
        # Tout ce qui est appris (lot « saisies » compris, à réunir d'abord), puis tout ce qui a déjà servi à mesurer.
        mesurees = [f for d in ("premiers-essais", "reference", "reference-longues", "reference-compliments", "controle-compliments", "controle-jugements")
                    for f in (PUBLIC.parent / d).glob("*.jsonl")]
        phrases = trier(_lire(CONTROLE / "redaction.json"), rf.connues() + [p for f in mesurees for p in rf._jsonl(f) if "texte" in p])
        _ecrire(CONTROLE / "phrases.json", phrases)
        s = [{"id": p["id"], "texte": p["texte"]} for p in phrases if not p["rejets"]]
        random.Random(2129).shuffle(s)
        _ecrire(CONTROLE / "a-etiqueter.json", s)
        print(Counter((p["attendu"], p["famille"], *p["rejets"]) for p in phrases))
    elif action == "trancher":
        phrases = accorder(_lire(CONTROLE / "phrases.json"), _lire(CONTROLE / "etiquettes.json"))
        _ecrire(CONTROLE / "controle.jsonl", phrases, lignes=True)
        print(Counter((p["attendu"], *p["rejets"]) for p in phrases))
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main(*sys.argv[1:])
