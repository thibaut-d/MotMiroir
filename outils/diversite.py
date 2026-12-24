"""Phrases ordinaires variées, voisines de chaque critère et capitales : tirage, réunion, tri après annotation à l'aveugle.

Usage : python -m outils.diversite tirer | reunir | trancher
Règle : docs/superpowers/specs/2026-12-24-diversite-design.md. Aucune phrase n'est affichée.
"""
import random
import sys
from collections import Counter

from entrainement.donnees import FAMILLES_ROUGES
from outils import reference as rf
from outils.cible import _mots
from outils.complement import PUBLIC, _ecrire, _lire
from outils.vocabulaire import trancher

DOSSIER, GRAINE = PUBLIC / "diversite", 2061
REDACTEURS, ANNOTATEURS, MOTS = 10, 6, 6
ORDINAIRES, PROBLEMES, VOISINES, CAPITALES = 1520, 15, 25, 120  # au total ; par critère sauf H1 ; H1 de chaque côté

# Autres sujets et autres actes que ceux de la base de référence, pour qu'elle garde sa valeur de test.
DOMAINES = {
    "proche": ["covoiturage et trajets quotidiens", "jardin et potager", "film, série, livre ou musique", "photos et souvenirs", "recherche d'un logement", "vêtements et coiffure", "permis de conduire",
               "jeux de société ou jeux vidéo", "grands-parents et petits-enfants", "cadeau commun", "sommeil et rythme de vie", "météo et sorties", "sortie entre voisins devenus amis",
               "nouveau travail d'un proche", "projet de créer quelque chose", "objets perdus ou empruntés", "repas de famille à préparer", "ami qui vit à l'étranger"],
    "professionnel": ["compte rendu et documents partagés", "formation", "passation de dossier", "bureau partagé et matériel", "budget et factures", "présentation à préparer", "accueil d'un nouveau collègue",
                      "coiffure et esthétique", "bibliothèque et médiathèque", "nettoyage et entretien", "aide à domicile", "journal et rédaction", "laboratoire et mesures", "accueil et standard",
                      "architecture et plans", "traduction", "hôtellerie", "marché et vente en plein air"],
    "formel": ["inscription à une activité", "bibliothèque municipale", "déchets et tri", "location de salle", "réservation de restaurant", "demande de document officiel", "eau et compteur",
               "conservatoire ou école de musique", "colis et poste", "travaux publics dans la rue", "vétérinaire", "mutuelle et remboursement", "camping et location saisonnière", "musée et billetterie",
               "université et dossier", "association de quartier", "consommation : garantie et retour", "élections et démarches"],
}
ACTES = ["décrire ce qu'on voit ou ce qu'on fait", "expliquer comment faire", "dire ce qu'on préfère", "donner son accord", "signaler une erreur de sa propre part", "signaler sans reproche une erreur dans un document",
         "demander une précision", "prévenir d'un retard ou d'un empêchement", "comparer deux solutions", "rappeler une date ou une règle avec neutralité", "faire un compliment précis", "exprimer une inquiétude pour quelqu'un",
         "dire sa fatigue ou sa déception sans accuser", "raconter une dispute ou un incident passé sans attaquer le lecteur", "parler d'un objet, d'un lieu ou d'un animal en mal", "parler d'une maladresse à soi avec humour",
         "transmettre un message", "confirmer ou annuler", "poser une question ouverte", "faire une hypothèse", "évoquer un projet", "demander de l'aide franchement", "répondre non avec une raison", "conclure un message"]


def _cases(cas, hasard):
    codes = [c for c in sorted(cas) if c != "H1"]
    joie = "anodine : capitales, « !!! » ou « ??? » de joie, de surprise, d'urgence pratique ou d'insistance gentille"
    cases = [{"groupe": "ordinaire", "critere": None, "sous_cas": a} for a in rf.a_parts_egales(ACTES, ORDINAIRES, hasard)]
    for c in codes:
        cases += [{"groupe": "probleme", "critere": c, "sous_cas": s} for s in rf.a_parts_egales(cas[c], PROBLEMES, hasard)]
        cases += [{"groupe": "voisine", "critere": c, "sous_cas": f"anodine, proche de {c} sans en être"}] * VOISINES
    cases += [{"groupe": "probleme", "critere": "H1", "sous_cas": s} for s in rf.a_parts_egales(cas["H1"], CAPITALES, hasard)]
    return cases + [{"groupe": "voisine", "critere": "H1", "sous_cas": joie}] * CAPITALES


def tirer(cas, mots, interdits, graine=GRAINE):
    """Le groupe et le sous-cas d'un côté ; registre, sujet, longueur, style, forme, auteur et mots tirés sans les regarder."""
    hasard = random.Random(graine)
    cases = [dict(c) for c in _cases(cas, hasard)]
    hasard.shuffle(cases)
    for groupe in ("ordinaire", "voisine", "probleme"):
        lot = [c for c in cases if c["groupe"] == groupe]
        for nom, valeurs in (("registre", list(DOMAINES)), ("longueur", rf.LONGUEURS), ("style", rf.STYLES), ("forme", rf.FORMES), ("auteur", rf.AUTEURS)):
            for c, v in zip(lot, rf.a_parts_egales(valeurs, len(lot), hasard)):
                c[nom] = v
        for r, domaines in DOMAINES.items():
            ici = [c for c in lot if c["registre"] == r]
            for c, d in zip(ici, rf.a_parts_egales(domaines, len(ici), hasard)):
                c["domaine"] = d
    tires = hasard.sample([m for m in mots if m not in interdits], len(cases) * MOTS)
    return [{"id": i + 1, **c, "mots": tires[i * MOTS:(i + 1) * MOTS]} for i, c in enumerate(cases)]


def main(action):
    if action == "tirer":
        deja = {m for f in ("cases.jsonl", "cases-complement.jsonl") for c in rf._jsonl(rf.DOSSIER / f) for m in c["mots"]}
        cases = tirer(rf.sous_cas(), rf.mots_neutres(premiers=100_000), deja)
        _ecrire(DOSSIER / "cases.jsonl", cases, lignes=True)
        for k in range(REDACTEURS):
            _ecrire(DOSSIER / f"cases-{k + 1:02d}.json", cases[k::REDACTEURS])
        print(len(cases), Counter(c["groupe"] for c in cases))
    elif action == "reunir":
        lots = [k + 1 for k in range(REDACTEURS) if (DOSSIER / f"redaction-{k + 1:02d}.json").exists()]
        cases = [c for k in lots for c in _lire(DOSSIER / f"cases-{k:02d}.json")]
        textes = [t for k in lots for t in _lire(DOSSIER / f"redaction-{k:02d}.json")]
        # La base de référence compte parmi les phrases connues : rien qui lui ressemble ne doit être appris.
        connues = rf.connues() + [p for p in rf._jsonl(rf.DOSSIER / "phrases.jsonl")]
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
        print(sorted(Counter(c for p in finales if not p["rejets"] and p["sorte"] == "probleme" for c in p["criteres"] if c[0] in FAMILLES_ROUGES).items()))
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main(*sys.argv[1:])
