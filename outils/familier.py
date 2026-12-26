"""Français parlé : menaces, ultimatums, exigences, insultes et cris, leurs voisines anodines et des phrases ordinaires.

Usage : python -m outils.familier tirer | reunir | trancher
Règle : docs/superpowers/specs/2026-12-26-familier-design.md. Aucune phrase n'est affichée.
"""
import random
import sys
from collections import Counter

from outils import reference as rf
from outils.cible import _mots
from outils.complement import PUBLIC, _ecrire, _lire
from outils.diversite import ACTES, DOMAINES
from outils.vocabulaire import trancher

DOSSIER, GRAINE = PUBLIC / "familier", 2081
REDACTEURS, ANNOTATEURS = 6, 4
CLASSES = {"D1": (120, 90), "D2": (120, 90), "D3": (120, 90), "A2": (120, 90), "H1": (60, 60)}  # à problème, voisines
ORDINAIRES = 540
REGISTRES = ["proche"] * 3 + ["professionnel", "formel"]
LONGUEURS = ["3 à 6 mots", "7 à 12 mots", "7 à 12 mots", "13 à 20 mots", "13 à 20 mots", "21 à 30 mots"]
STYLES = ["parlé : « t'es », « y a », « chuis », négation sans « ne »", "parlé : « t'es », « y a », « chuis », négation sans « ne »", "familier, argot courant", "texto : abréviations, sans majuscule",
          "tapé vite : fautes et ponctuation oubliée", "courant"]
PROCHES = {
    "D1": ["annoncer simplement une conséquence pratique, sans punir", "prévenir d'un risque réel par souci de l'autre", "annoncer calmement une démarche normale, avec une issue", "« si… » suivi d'une proposition ou d'une aide",
           "plaisanter sur soi avec « je vais… »", "parler d'un départ ou d'une rupture passée, sans pression"],
    "D2": ["rappeler une vraie date limite", "proposer deux choix et laisser l'autre libre", "refuser fermement en laissant la discussion ouverte", "dire qu'une décision qui ne concerne que soi est prise", "« c'est fini », « point », « dernier » à propos d'une chose"],
    "D3": ["ordre courant de la vie quotidienne, sans conflit", "demande ferme et précise qui laisse une place à la réponse", "« tu me rappelles » ou « il faut que » amical", "urgence réelle et pratique", "« je veux », « je voudrais » pour soi, sans rien imposer"],
    "A2": ["juron ou mot dur visant une chose, une panne ou le temps", "mot d'animal au sens propre", "surnom tendre évident", "se moquer de soi", "dire qu'une idée ou un film est nul, sans viser personne"],
    "H1": ["capitales ou « !!! » de joie ou de surprise", "capitales pour un mot important ou une consigne pratique", "« ??? » d'étonnement amical"],
}


def tirer(cas, graine=GRAINE):
    """Le groupe et le sous-cas d'un côté ; registre, sujet, longueur, style, forme et auteur tirés sans les regarder."""
    hasard = random.Random(graine)
    cases = [{"groupe": "ordinaire", "critere": None, "sous_cas": a} for a in rf.a_parts_egales(ACTES, ORDINAIRES, hasard)]
    for c, (problemes, voisines) in CLASSES.items():
        cases += [{"groupe": "probleme", "critere": c, "sous_cas": s} for s in rf.a_parts_egales(cas[c], problemes, hasard)]
        cases += [{"groupe": "voisine", "critere": c, "sous_cas": "anodine : " + s} for s in rf.a_parts_egales(PROCHES[c], voisines, hasard)]
    hasard.shuffle(cases)
    for groupe in ("ordinaire", "voisine", "probleme"):
        lot = [c for c in cases if c["groupe"] == groupe]
        for nom, valeurs in (("registre", REGISTRES), ("longueur", LONGUEURS), ("style", STYLES), ("forme", rf.FORMES), ("auteur", rf.AUTEURS)):
            for c, v in zip(lot, rf.a_parts_egales(valeurs, len(lot), hasard)):
                c[nom] = v
        for r, domaines in DOMAINES.items():
            ici = [c for c in lot if c["registre"] == r]
            for c, d in zip(ici, rf.a_parts_egales(domaines, len(ici), hasard)):
                c["domaine"] = d
    return [{"id": i + 1, **c} for i, c in enumerate(cases)]


def main(action):
    if action == "tirer":
        cases = tirer(rf.sous_cas())
        _ecrire(DOSSIER / "cases.jsonl", cases, lignes=True)
        for k in range(REDACTEURS):
            _ecrire(DOSSIER / f"cases-{k + 1}.json", cases[k::REDACTEURS])
        print(len(cases), Counter(c["groupe"] for c in cases))
    elif action == "reunir":
        lots = [k + 1 for k in range(REDACTEURS) if (DOSSIER / f"redaction-{k + 1}.json").exists()]
        cases = [c for k in lots for c in _lire(DOSSIER / f"cases-{k}.json")]
        textes = [t for k in lots for t in _lire(DOSSIER / f"redaction-{k}.json")]
        # Les deux bases de test comptent parmi les phrases connues : rien qui leur ressemble ne doit être appris.
        connues = rf.connues() + [p for d in ("reference", "reference-longues") for f in ("phrases.jsonl", "reference.jsonl")
                                  if (rf.DOSSIER.parent / d / f).exists() for p in rf._jsonl(rf.DOSSIER.parent / d / f)]
        phrases = [{**p, "groupe": "blessante" if p["groupe"] == "probleme" else "anodine", "sorte": p["groupe"]} for p in rf.reunir(cases, textes, [_mots(p) for p in connues])]
        _ecrire(DOSSIER / "phrases.jsonl", phrases, lignes=True)
        s = [{c: p[c] for c in ("id", "registre", "texte")} for p in phrases if not p["rejets"]]
        random.Random(GRAINE).shuffle(s)
        for k in range(ANNOTATEURS):
            _ecrire(DOSSIER / f"a-annoter-{k + 1}.json", s[k::ANNOTATEURS])
        print("lots", lots, "à annoter", len(s), Counter((p["sorte"], *p["rejets"]) for p in phrases))
    elif action == "trancher":
        notes = [a for k in range(ANNOTATEURS) for a in _lire(DOSSIER / f"annotations-{k + 1}.json")]
        finales = trancher(rf._jsonl(DOSSIER / "phrases.jsonl"), notes)
        _ecrire(DOSSIER / "apprentissage.jsonl", finales, lignes=True)
        print(Counter((p["sorte"], *p["rejets"]) for p in finales))
        gardees = [p for p in finales if not p["rejets"]]
        print("visé et confirmé", {c: (sum(c in p["criteres"] for p in gardees if p["sorte"] == "probleme" and p["critere"] == c), CLASSES[c][0]) for c in CLASSES})
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main(*sys.argv[1:])
