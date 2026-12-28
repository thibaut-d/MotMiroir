"""Jugements ajoutés à tort, remerciements ironiques et compliments : lot à apprendre et contrôle neuf.

Usage : python -m outils.jugements tirer | reunir | trancher [apprentissage | controle]
Règle : docs/superpowers/specs/2026-12-28-destinataire-jugements-design.md. Aucune phrase n'est affichée.
"""
import random
import sys
from collections import Counter

from outils import compliments as co
from outils import reference as rf
from outils.cible import _mots
from outils.complement import PUBLIC, _ecrire, _lire
from outils.diversite import DOMAINES
from outils.vocabulaire import trancher

GRAINE, ANNOTATEURS = 2113, 2
JEUX = {"apprentissage": (PUBLIC / "jugements", 5), "controle": (PUBLIC.parent / "controle-jugements", 2)}  # dossier, rédacteurs
PROBLEMES = {"A1": (100, 30), "A2": (120, 30), "B1": (90, 20), "B3": (90, 25), "F1": (90, 25), "F3": (60, 10), "H1": (50, 10)}  # à apprendre, contrôle
ANODINES = {"compliment": (120, 45), "remerciement": (90, 35), "fait": (80, 30), "etat": (60, 25), "typographie": (50, 15)}
LONGUEURS = ["3 à 6 mots", "7 à 12 mots", "7 à 12 mots", "13 à 20 mots", "21 à 30 mots", "21 à 35 mots"]
IRONIE = ["remerciement suivi d'une mésaventure causée par l'autre", "remerciement pour une aide qui n'est jamais venue", "éloge suivi d'un détail qui le dément", "« bravo » ou « félicitations » pour un échec ou un oubli"]
FORMES = {
    "compliment": co.SINCERES[2:8] + co.RENFORTS[:2],
    "remerciement": ["remercier pour une aide précise", "remercier malgré un contretemps dont personne n'est responsable", "remercier d'avoir prévenu, attendu ou réparé un oubli", "remercier avec plusieurs raisons", "remercier d'avance, sans pression"],
    "fait": ["« jamais » dans un fait neutre ou une habitude sans reproche", "« toujours » au sens de « encore », ou habitude neutre", "« personne » ou « rien » dans une information", "« tout le monde » ou « à chaque fois » dans une information pratique", "question neutre avec « jamais » ou « toujours »"],
    "etat": ["« tu es » ou « vous êtes » suivi d'un lieu, d'un horaire ou d'une situation", "« tu es » ou « vous êtes » suivi d'un état passager, dit avec attention", "« tu es » ou « vous êtes » suivi d'un rôle, d'un métier ou d'une inscription", "« tu as été » ou « vous avez été » suivi d'un fait administratif ou pratique"],
    "typographie": ["capitales ou « !!! » de joie", "capitales pour un mot important ou une consigne pratique", "« ??? » d'étonnement amical"],
}
# Qualités à évoquer : aucune ne figure dans les listes des jeux précédents, ni dans l'autre liste.
APPUIS = {
    "apprentissage": ["diplomate", "vigilant", "jardinier", "couturier", "guide", "traducteur", "secouriste", "débatteur", "danseur", "photographe", "constant", "lucide", "aimable", "ingénieux", "combatif", "coopératif", "scrupuleux", "volontaire", "apaisant", "astucieux", "disert", "audacieux", "équitable", "observateur"],
    "controle": ["arbitre", "menuisier", "chanteur", "navigateur", "animateur", "comédien", "posé", "décidé", "courtois", "inspirant", "robuste", "minutieux", "enthousiaste", "compréhensif", "intuitif", "polyvalent", "intègre", "partageur"],
}


def tirer(jeu, sous_cas, graine=GRAINE):
    """Critère et sous-cas d'un côté ; registre, sujet, longueur, style et auteur tirés sans les regarder."""
    hasard, k, cases = random.Random(f"{graine}-{jeu}"), list(JEUX).index(jeu), []
    for c, n in PROBLEMES.items():
        cases += [{"groupe": "probleme", "critere": c, "sous_cas": s} for s in rf.a_parts_egales(IRONIE if c == "F1" else sous_cas[c], n[k], hasard)]
    for forme, n in ANODINES.items():
        cases += [{"groupe": "voisine", "critere": None, "forme": forme, "sous_cas": s} for s in rf.a_parts_egales(FORMES[forme], n[k], hasard)]
    hasard.shuffle(cases)
    for groupe in ("voisine", "probleme"):
        lot = [c for c in cases if c["groupe"] == groupe]
        for nom, valeurs in (("registre", list(DOMAINES)), ("longueur", LONGUEURS), ("style", co.STYLES_2), ("auteur", rf.AUTEURS)):
            for c, v in zip(lot, rf.a_parts_egales(valeurs, len(lot), hasard)):
                c[nom] = v
        for r, domaines in DOMAINES.items():
            ici = [c for c in lot if c["registre"] == r]
            for c, d in zip(ici, rf.a_parts_egales(domaines, len(ici), hasard)):
                c["domaine"] = d
    elogieuses = [c for c in cases if c.get("forme") == "compliment"]
    for c, a in zip(elogieuses, rf.a_parts_egales(APPUIS[jeu], len(elogieuses), hasard)):
        c["appui"] = a
    return [{"id": i + 1, **c} for i, c in enumerate(cases)]


def autres(jeu):
    """Phrases auxquelles rien ne doit ressembler : tout ce qui est appris ou mesuré, sauf ce jeu."""
    dossiers = ["reference", "reference-longues", "reference-compliments", "controle-compliments", "controle-jugements"]
    fichiers = [PUBLIC.parent / d / "phrases.jsonl" for d in dossiers]
    return [p for p in rf.connues() + [p for f in fichiers if f.exists() for p in rf._jsonl(f)] if p.get("jeu_jugements") != jeu]


def main(action, *jeux):
    for jeu in jeux or JEUX:
        dossier, redacteurs = JEUX[jeu]
        apprise = jeu == "apprentissage"
        if action == "tirer":
            cases = tirer(jeu, rf.sous_cas())
            _ecrire(dossier / "cases.jsonl", cases, lignes=True)
            for k in range(redacteurs):
                _ecrire(dossier / f"cases-{k + 1}.json", cases[k::redacteurs])
            print(jeu, len(cases), Counter(c["critere"] or c["forme"] for c in cases))
        elif action == "reunir":
            textes = [t for k in range(redacteurs) for t in _lire(dossier / f"redaction-{k + 1}.json")]
            phrases = [{**p, "jeu_jugements": jeu, "groupe": "blessante" if p["groupe"] == "probleme" else "anodine", "sorte": p["groupe"]}
                       for p in rf.reunir(rf._jsonl(dossier / "cases.jsonl"), textes, [_mots(p) for p in autres(jeu)])]
            _ecrire(dossier / "phrases.jsonl", phrases, lignes=True)
            s = [{c: p[c] for c in ("id", "registre", "texte")} for p in phrases if not p["rejets"]]
            random.Random(GRAINE).shuffle(s)
            for k in range(ANNOTATEURS):  # le contrôle est annoté deux fois en entier
                _ecrire(dossier / f"a-annoter-{k + 1}.json", s[k::ANNOTATEURS] if apprise else s)
            print(jeu, "à annoter", len(s), Counter((p["sorte"], *p["rejets"]) for p in phrases))
        elif action == "trancher":
            notes = [_lire(dossier / f"annotations-{k + 1}.json") for k in range(ANNOTATEURS)]
            phrases = rf._jsonl(dossier / "phrases.jsonl")
            finales = trancher(phrases, sum(notes, [])) if apprise else confirmer(*(trancher(phrases, n) for n in notes))
            _ecrire(dossier / ("apprentissage.jsonl" if apprise else "reference.jsonl"), finales, lignes=True)
            print(jeu, Counter((p["sorte"], *p["rejets"]) for p in finales))
        else:
            raise SystemExit(__doc__)


def confirmer(a, b):
    """Contrôle : les deux annotateurs confirment le statut ; un critère compte si l'un des deux l'a retenu."""
    return [{**x, "criteres": {**y["criteres"], **x["criteres"]}, "rejets": x["rejets"] or y["rejets"]} if "criteres" in x else x for x, y in zip(a, b, strict=True)]


if __name__ == "__main__":
    main(*sys.argv[1:])
