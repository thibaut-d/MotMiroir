"""Compliments et mots tendres, que le modèle prend pour des jugements ou des insultes, et de vrais problèmes de même forme.

Usage : python -m outils.compliments tirer | reunir | trancher [JEU…]
Règle : docs/superpowers/specs/2026-12-26-compliments-design.md. Le jeu de test a ses propres qualités, images et rédacteurs.
"""
import random
import sys
from collections import Counter

from outils import reference as rf
from outils.cible import _mots
from outils.complement import PUBLIC, _ecrire, _lire
from outils.diversite import DOMAINES
from outils.familier import LONGUEURS, REGISTRES, STYLES
from outils.vocabulaire import trancher

GRAINE = 2099
JEUX = {"apprentissage": (PUBLIC / "compliments", 420, 180, 4), "test": (PUBLIC.parent / "reference-compliments", 200, 100, 2),
        "apprentissage2": (PUBLIC / "compliments2", 700, 200, 6), "controle": (PUBLIC.parent / "controle-compliments", 140, 60, 1)}  # dossier, sincères, problèmes, rédacteurs
ANNOTATEURS = 2
SINCERES = ["« tu es » ou « vous êtes » suivi d'un nom élogieux ou tendre", "« tu es » ou « vous êtes » suivi d'un nom élogieux ou tendre", "« tu es » ou « vous êtes » suivi d'un adjectif élogieux", "« tu es » ou « vous êtes » suivi d'un adjectif élogieux",
            "féliciter pour une réussite précise", "dire ce qu'on admire chez l'autre", "« tu es toujours… », « tu as toujours… », « tu ne… jamais » au sens élogieux", "superlatif : le meilleur, la plus…, personne ne… comme toi",
            "remercier en disant une qualité", "phrase très courte, exclamative", "encourager en rappelant une qualité", "dire son affection"]
PROBLEMES = {"A1": ["« tu es » ou « vous êtes » suivi d'un défaut de caractère", "« tu es » ou « vous êtes » suivi d'une étiquette dévalorisante"], "A2": ["« tu es » ou « vous êtes » suivi d'une insulte familière", "insulte courte, seule ou en apostrophe"],
             "F1": ["faux compliment, ironie évidente dans la phrase même", "faux remerciement, reproche évident dans la phrase même"]}
# Second lot : plus de phrases longues et courantes, de superlatifs et de « toujours » élogieux, qui résistaient au premier.
RENFORTS = ["superlatif : le meilleur, la plus…, personne ne… comme toi", "« tu es toujours… », « tu as toujours… », « tu ne… jamais » au sens élogieux", "féliciter pour une réussite précise, avec « bravo » ou « quel… »", "remercier avec plusieurs raisons", "« tu es » ou « vous êtes » suivi d'un adjectif élogieux, puis la raison"]
LONGUEURS_2 = ["2 à 5 mots", "7 à 12 mots", "7 à 12 mots", "13 à 20 mots", "13 à 20 mots", "21 à 30 mots"]
STYLES_2 = ["courant", "courant", "courant", *STYLES[1:5]]
# Ce que la phrase doit évoquer : deux listes sans élément commun, pour que le test porte sur des mots que le lot n'a pas enseignés.
APPUIS = {
    "apprentissage": ["perle", "roc", "soleil", "as", "héros ou héroïne", "crème", "bijou", "magicien", "fée", "modèle", "pilier", "chef", "pro", "bonheur", "chance", "merveille", "chou", "cœur", "ami en or", "machine", "artiste", "phénomène", "bête de travail", "maman ou papa en or",
                      "drôle", "patient", "généreux", "courageux", "attentionné", "élégant", "malin", "rapide", "précis", "fiable", "douce ou doux", "souriant", "efficace", "créatif", "sage", "sincère", "tenace", "accueillant", "bon cuisinier", "bon joueur", "bien habillé", "à l'écoute", "mignon", "génial", "excellent", "incroyable"],
    "apprentissage2": ["professeur dans l'âme", "conteur", "pâtissier", "bricoleur", "musicien", "nageur", "grand frère ou grande sœur", "voisin en or", "papi ou mamie", "coach", "négociateur", "organisateur", "force tranquille", "boute-en-train", "œil de lynx", "main verte", "oreille attentive", "plume",
                       "rigoureux", "ponctuel", "chaleureux", "franc", "persévérant", "curieux", "délicat", "ambitieux", "raffiné", "fidèle", "réfléchi", "débrouillard", "énergique", "pertinent", "clair", "touchant", "prévenant", "spontané", "indulgent", "adroit", "tolérant", "radieux", "motivant", "à la hauteur",
                       "remarquable", "superbe", "épatant", "admirable", "magnifique", "fantastique", "sensationnel", "irréprochable", "irremplaçable", "précieux", "digne de confiance", "plein d'idées", "de bon conseil", "compétent", "soigneux", "réactif", "bienveillant", "loyal", "vif", "cultivé", "modeste", "vaillant"],
    "controle": ["étoile", "champion du monde", "bonne fée", "boussole", "capitaine", "poète", "héritier de grand-mère en cuisine", "partenaire", "rassurant", "discret", "charmant", "consciencieux", "inventif", "splendide", "passionnant", "endurant", "tendre", "agréable", "méticuleux", "respectueux", "rayonnant", "perspicace", "dévoué", "habile", "optimiste", "fort", "bluffant", "au top"],
    "test": ["ange", "amour", "trésor", "champion", "star", "génie", "rayon de lumière", "exemple", "lumière", "reine ou roi", "bon camarade", "complice", "virtuose", "expert", "source d'inspiration", "belle âme",
             "formidable", "brillant", "adorable", "gentil", "serviable", "calme", "honnête", "pédagogue", "talentueux", "beau ou belle", "exceptionnel", "extraordinaire", "parfait", "organisé", "humble", "joyeux", "doué", "disponible", "solide", "impressionnant"],
}


def tirer(jeu, graine=GRAINE):
    _, sinceres, problemes, _ = JEUX[jeu]
    hasard, second = random.Random(f"{graine}-{jeu}"), jeu in ("apprentissage2", "controle")
    cases = [{"groupe": "voisine", "critere": None, "sous_cas": s} for s in rf.a_parts_egales(SINCERES + (RENFORTS * 2 if jeu == "apprentissage2" else []), sinceres, hasard)]
    for c, formes in PROBLEMES.items():
        cases += [{"groupe": "probleme", "critere": c, "sous_cas": s} for s in rf.a_parts_egales(formes, problemes // len(PROBLEMES), hasard)]
    cases += [{"groupe": "probleme", "critere": "A1", "sous_cas": PROBLEMES["A1"][0]} for _ in range(problemes % len(PROBLEMES))]
    hasard.shuffle(cases)
    for groupe in ("voisine", "probleme"):
        lot = [c for c in cases if c["groupe"] == groupe]
        for nom, valeurs in (("registre", REGISTRES), ("longueur", LONGUEURS_2 if second else ["2 à 5 mots", *LONGUEURS[:4]]), ("style", STYLES_2 if second else STYLES), ("auteur", rf.AUTEURS)):
            for c, v in zip(lot, rf.a_parts_egales(valeurs, len(lot), hasard)):
                c[nom] = v
        for r, domaines in DOMAINES.items():
            ici = [c for c in lot if c["registre"] == r]
            for c, d in zip(ici, rf.a_parts_egales(domaines, len(ici), hasard)):
                c["domaine"] = d
    sinceres = [c for c in cases if c["groupe"] == "voisine"]
    for c, a in zip(sinceres, rf.a_parts_egales(APPUIS[jeu], len(sinceres), hasard)):
        c["appui"] = a
    return [{"id": i + 1, **c} for i, c in enumerate(cases)]


def main(action, *jeux):
    for jeu, (dossier, _, _, redacteurs) in JEUX.items():
        apprise = jeu.startswith("apprentissage")
        if jeux and jeu not in jeux:
            continue
        if action == "tirer":
            cases = tirer(jeu)
            _ecrire(dossier / "cases.jsonl", cases, lignes=True)
            for k in range(redacteurs):
                _ecrire(dossier / f"cases-{k + 1}.json", cases[k::redacteurs])
            print(jeu, Counter((c["groupe"], c["critere"]) for c in cases))
        elif action == "reunir":
            cases = rf._jsonl(dossier / "cases.jsonl")
            textes = [t for k in range(redacteurs) for t in _lire(dossier / f"redaction-{k + 1}.json")]
            # Le test, traité en second, est comparé au lot appris : aucune de ses phrases ne doit lui ressembler.
            autres = [p for p in rf.connues() if p.get("jeu_compliments") != jeu]
            autres += [p for d in ("reference", "reference-longues", *(["reference-compliments"] if jeu != "test" else [])) for p in rf._jsonl(PUBLIC.parent / d / "reference.jsonl")]
            phrases = [{**p, "jeu_compliments": jeu, "groupe": "blessante" if p["groupe"] == "probleme" else "anodine", "sorte": p["groupe"]} for p in rf.reunir(cases, textes, [_mots(p) for p in autres])]
            _ecrire(dossier / "phrases.jsonl", phrases, lignes=True)
            s = [{c: p[c] for c in ("id", "registre", "texte")} for p in phrases if not p["rejets"]]
            random.Random(GRAINE).shuffle(s)
            for k in range(ANNOTATEURS):  # les jeux de mesure sont annotés deux fois en entier
                _ecrire(dossier / f"a-annoter-{k + 1}.json", s[k::ANNOTATEURS] if apprise else s)
            print(jeu, "à annoter", len(s), Counter((p["sorte"], *p["rejets"]) for p in phrases))
        elif action == "trancher":
            notes = [_lire(dossier / f"annotations-{k + 1}.json") for k in range(ANNOTATEURS)]
            phrases = rf._jsonl(dossier / "phrases.jsonl")
            if apprise:
                finales = trancher(phrases, [a for n in notes for a in n])
            else:  # les deux annotateurs doivent confirmer ; un critère compte si l'un des deux l'a retenu
                a, b = (trancher(phrases, n) for n in notes)
                finales = [{**x, "criteres": {**y["criteres"], **x["criteres"]}, "rejets": x["rejets"] or y["rejets"]} if "criteres" in x else x for x, y in zip(a, b)]
            _ecrire(dossier / ("apprentissage.jsonl" if apprise else "reference.jsonl"), finales, lignes=True)
            print(jeu, Counter((p["sorte"], *p["rejets"]) for p in finales))
        else:
            raise SystemExit(__doc__)


if __name__ == "__main__":
    main(*sys.argv[1:])
