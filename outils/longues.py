"""Phrases longues (22 à 65 mots) : tirage, réunion, tri. Un lot pour apprendre, un lot à part pour mesurer.

Usage : python -m outils.longues tirer | reunir | trancher
Règle : docs/superpowers/specs/2026-12-24-phrases-longues-design.md. Aucune phrase n'est affichée.
"""
import random
import sys
from collections import Counter

from entrainement.donnees import FAMILLES_ROUGES
from entrainement.inference import decouper
from outils import diversite as dv
from outils import reference as rf
from outils.cible import _mots
from outils.complement import PUBLIC, _ecrire, _lire
from outils.vocabulaire import trancher

DOSSIER, MESURE = PUBLIC / "longues", rf.DOSSIER.parent / "reference-longues"
GRAINE, MINIMUM = 2071, 20
LONGUEURS = ["22 à 30 mots", "31 à 45 mots", "31 à 45 mots", "46 à 65 mots"]
PLACES = ["au début, le reste est neutre", "au milieu, entouré de parties neutres", "à la fin, après un début neutre ou aimable", "réparti dans toute la phrase"]
# (par critère à problème, voisines par critère, ordinaires), rédacteurs, annotateurs, sujets, actes
LOTS = {"apprendre": ((25, 15, 720), 8, 4, dv.DOMAINES, dv.ACTES), "mesurer": ((8, 4, 128), 2, 1, rf.DOMAINES, rf.ACTES)}


def tirer(cas, lot, graine=GRAINE):
    """Le groupe et le sous-cas d'un côté ; longueur, place, registre, sujet, style, forme et auteur tirés sans les regarder."""
    (pb, vo, nb), _, _, domaines, actes = LOTS[lot]
    hasard, cases = random.Random(f"{graine}-{lot}"), []
    for c, liste in sorted(cas.items()):
        cases += [{"groupe": "probleme", "critere": c, "sous_cas": s} for s in rf.a_parts_egales(liste, pb, hasard)]
        cases += [{"groupe": "voisine", "critere": c, "sous_cas": f"anodine, proche de {c} sans en être"} for _ in range(vo)]
    cases += [{"groupe": "ordinaire", "critere": None, "sous_cas": a} for a in rf.a_parts_egales(actes, nb, hasard)]
    hasard.shuffle(cases)
    for groupe in ("ordinaire", "voisine", "probleme"):
        ici = [c for c in cases if c["groupe"] == groupe]
        for nom, valeurs in (("registre", list(domaines)), ("longueur", LONGUEURS), ("style", rf.STYLES), ("forme", rf.FORMES[:7] + rf.FORMES[8:]), ("auteur", rf.AUTEURS)):
            for c, v in zip(ici, rf.a_parts_egales(valeurs, len(ici), hasard)):
                c[nom] = v
        if groupe == "probleme":
            for c, v in zip(ici, rf.a_parts_egales(PLACES, len(ici), hasard)):
                c["place"] = v
        for r, liste in domaines.items():
            la = [c for c in ici if c["registre"] == r]
            for c, d in zip(la, rf.a_parts_egales(liste, len(la), hasard)):
                c["domaine"] = d
    return [{"id": i + 1, **c} for i, c in enumerate(cases)]


def verifier(phrases):
    """Écarte ce que la page couperait en plusieurs phrases, et ce qui est trop court pour ce lot."""
    for p in phrases:
        if not p["rejets"]:
            p["rejets"] = ["plusieurs phrases"] if len(decouper(p["texte"])) != 1 else ["trop courte"] if len(p["texte"].split()) < MINIMUM else []
    return phrases


def _dossier(lot):
    return DOSSIER if lot == "apprendre" else MESURE


def main(action):
    if action == "tirer":
        for lot in ("mesurer", "apprendre"):
            cases = tirer(rf.sous_cas(), lot)
            _ecrire(_dossier(lot) / "cases.jsonl", cases, lignes=True)
            for k in range(LOTS[lot][1]):
                _ecrire(_dossier(lot) / f"cases-{k + 1:02d}.json", cases[k::LOTS[lot][1]])
            print(lot, len(cases), Counter(c["groupe"] for c in cases))
    elif action == "reunir":
        connues, sorties = rf.connues() + rf._jsonl(rf.DOSSIER / "phrases.jsonl"), {}
        for lot in ("mesurer", "apprendre"):  # la mesure d'abord : rien d'appris ne doit lui ressembler
            d, redacteurs, annotateurs = _dossier(lot), LOTS[lot][1], LOTS[lot][2]
            textes = [t for k in range(redacteurs) for t in _lire(d / f"redaction-{k + 1:02d}.json")]
            phrases = verifier(rf.reunir(rf._jsonl(d / "cases.jsonl"), textes, [_mots(p) for p in connues]))
            if lot == "apprendre":
                phrases = [{**p, "groupe": "blessante" if p["groupe"] == "probleme" else "anodine", "sorte": p["groupe"]} for p in phrases]
            connues = connues + phrases
            _ecrire(d / "phrases.jsonl", phrases, lignes=True)
            s = [{c: p[c] for c in ("id", "registre", "texte")} for p in phrases if not p["rejets"]]
            for nom in ("",) if lot == "apprendre" else ("a", "b"):
                random.Random(f"{GRAINE}{nom}").shuffle(s)
                for k in range(annotateurs):
                    _ecrire(d / f"a-annoter-{nom}{k + 1}.json", s[k::annotateurs])
            n = sorted(len(p["texte"].split()) for p in phrases)
            print(lot, "à annoter", len(s), "mots : médiane", n[len(n) // 2], "max", n[-1], Counter((p.get("sorte", p["groupe"]), *p["rejets"]) for p in phrases))
    elif action == "trancher":
        notes = [a for k in range(LOTS["apprendre"][2]) for a in _lire(DOSSIER / f"annotations-{k + 1}.json")]
        finales = trancher(rf._jsonl(DOSSIER / "phrases.jsonl"), notes)
        _ecrire(DOSSIER / "apprentissage.jsonl", finales, lignes=True)
        print(Counter((p["sorte"], *p["rejets"]) for p in finales))
        print(sorted(Counter(c for p in finales if not p["rejets"] for c in p["criteres"] if c[0] in FAMILLES_ROUGES).items()))
        finales = rf.trancher(rf._jsonl(MESURE / "phrases.jsonl"), _lire(MESURE / "annotations-a1.json"), _lire(MESURE / "annotations-b1.json"))
        _ecrire(MESURE / "reference.jsonl", finales, lignes=True)
        print(Counter((p["groupe"], p.get("statut") or p["rejets"][0]) for p in finales))
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main(*sys.argv[1:])
