"""Saisies très courtes : lot à apprendre et contrôle neuf.

Usage : python -m outils.saisies reunir-lot | reunir-controle | trancher [2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11]   (2 : second lot et second contrôle ; 3 : contrôle du seuil, sans lot ; 4 : compliments et rejets ; 5 : contrôle des éloges, sans lot ; 6 : images élogieuses, sans lot ; 7 : images à apprendre et leur contrôle)
Règles : docs/superpowers/specs/2026-12-29-saisies-courtes-design.md 2026-12-29-saisies-courtes-2-design.md et 2026-12-29-compliments-rejets-courts-design.md. N'affiche que des décomptes.
"""
import random
import sys
from collections import Counter
from pathlib import Path

from outils import reference as rf
from outils.cible import _mots, _proche, forme
from outils.complement import PUBLIC, _ecrire, _lire

ESSAIS = PUBLIC.parent / "premiers-essais"
VUS = {"": [], "2": [PUBLIC / "saisies", PUBLIC.parent / "controle-saisies"],
       "7": [PUBLIC.parent / d for d in ("reference", "reference-longues", "reference-compliments", "controle-compliments", "controle-jugements")]}
VUS["8"] = [*VUS["7"], PUBLIC / "saisies7"]
VUS["9"] = [*VUS["8"], PUBLIC / "saisies8", *(PUBLIC.parent / f"controle-saisies{n}" for n in range(3, 11))]  # jeux courts qu'un lot ne doit pas répéter
DEJA = {"": [], "2": ["controle-saisies"], "3": ["controle-saisies", "controle-saisies2"], "4": ["controle-saisies", "controle-saisies2", "controle-saisies3"],
        "5": ["controle-saisies", "controle-saisies2", "controle-saisies3", "controle-saisies4"],
        "6": ["controle-saisies", "controle-saisies2", "controle-saisies3", "controle-saisies4", "controle-saisies5"],
        "7": ["controle-saisies", "controle-saisies2", "controle-saisies3", "controle-saisies4", "controle-saisies5", "controle-saisies6"],
        "8": [f"controle-saisies{n}" for n in ("", 2, 3, 4, 5, 6, 7)], "9": [f"controle-saisies{n}" for n in ("", 2, 3, 4, 5, 6, 7, 8)],
        "10": [f"controle-saisies{n}" for n in ("", 2, 3, 4, 5, 6, 7, 8, 9)], "11": [f"controle-saisies{n}" for n in ("", *range(2, 11))]}  # contrôles déjà ouverts
SANS_PROBLEME = ("premiers mots", "sens propre", "juron joyeux", "bureau", "innocente voisine", "compliment", "affection", "image élogieuse", "constat", "habitude", "destinataire", "ferme et correct")
EN_SERVICE = ("reference", "reference-longues", "reference-compliments", "controle-compliments", "controle-jugements")  # bases qui jugent encore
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


def reprises(lots):
    """Phrases des lots précédents écartées parce qu'un banc, depuis ouvert, les contenait : les plus courantes, justement."""
    return [{**p, "id": 1000 * n + p["id"], "rejets": []} for n, l in enumerate(lots, 1) for p in l if p["rejets"] == ["déjà connue"]]


def melanger(phrases, graine=2129):
    """(phrases, liste à étiqueter) : nouveaux numéros après le mélange, car l'ordre du rédacteur trahit son intention."""
    s = [p for p in phrases if not p["rejets"]]
    random.Random(graine).shuffle(s)
    numeros = {p["id"]: n for n, p in enumerate(s, 1)}
    return ([{**p, "numero": numeros[p["id"]]} if p["id"] in numeros else p for p in phrases],
            [{"id": numeros[p["id"]], "texte": p["texte"]} for p in s])


def accorder(phrases, notes):
    """Seules comptent les saisies où l'étiqueteur, qui ignore l'intention, s'accorde avec le rédacteur."""
    par_id = {n["id"]: n for n in notes}
    if set(par_id) != {p["id"] for p in phrases if not p["rejets"]}:
        raise ValueError("étiquettes manquantes ou en trop")
    return [p if p["rejets"] else {**p, "etiqueteur": {c: v for c, v in par_id[p["id"]].items() if c in ("attendu", "critere", "criteres")},
                                   "rejets": [] if par_id[p["id"]]["attendu"] == p["attendu"] else ["désaccord"]} for p in phrases]


def main(action, numero=""):
    lot, controle = PUBLIC / f"saisies{numero}", PUBLIC.parent / f"controle-saisies{numero}"
    if action == "reunir-lot":
        nouvelles = [p for f in sorted(lot.glob("redaction*.json")) for p in _lire(f)]
        if numero == "4":  # les bancs déjà ouverts n'écartent plus rien ; ce qui est appris et ce qui juge encore, si
            lots = [rf._jsonl(PUBLIC / d / "apprentissage.jsonl") for d in ("saisies", "saisies2")]
            vus = [p for l in lots for p in l if not p["rejets"]] + [p for d in EN_SERVICE for f in (PUBLIC.parent / d).glob("*.jsonl") for p in rf._jsonl(f) if "texte" in p]
            nouvelles += reprises(lots)
        else:
            vus = [p for d in (ESSAIS, *VUS[numero]) for f in d.glob("*.jsonl") for p in rf._jsonl(f) if "texte" in p]
        phrases = trier(nouvelles, vus)
        for p in phrases:
            if bool(p["criteres"]) == (p["famille"] in SANS_PROBLEME):
                raise ValueError(f"critères incohérents : {p['id']}")
        _ecrire(lot / "apprentissage.jsonl", phrases, lignes=True)
        print(Counter((p["famille"], *p["rejets"]) for p in phrases))
    elif action == "reunir-controle":
        # Tout ce qui est appris (lot « saisies » compris, à réunir d'abord), puis tout ce qui a déjà servi à mesurer.
        mesurees = [f for d in ("premiers-essais", "reference", "reference-longues", "reference-compliments", "controle-compliments", "controle-jugements", *DEJA[numero])
                    for f in (PUBLIC.parent / d).glob("*.jsonl")]
        phrases = trier(_lire(controle / "redaction.json"), rf.connues() + [p for f in mesurees for p in rf._jsonl(f) if "texte" in p])
        phrases, s = melanger(phrases)
        _ecrire(controle / "phrases.json", phrases)
        _ecrire(controle / "a-etiqueter.json", s)
        print(Counter((p["attendu"], p["famille"], *p["rejets"]) for p in phrases))
    elif action == "trancher":
        phrases = _lire(controle / "phrases.json")
        ids = {p.get("numero", p["id"]): p["id"] for p in phrases if not p["rejets"]}
        phrases = accorder(phrases, [{**n, "id": ids[n["id"]]} for n in _lire(controle / "etiquettes.json")])
        _ecrire(controle / "controle.jsonl", phrases, lignes=True)
        print(Counter((p["attendu"], *p["rejets"]) for p in phrases))
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main(*sys.argv[1:])
