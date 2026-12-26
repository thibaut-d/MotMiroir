"""Résultats Python attendus pour le test de parité avec app/modele.js.

Usage : python -m entrainement.parite app/modele-donnees.js app/parite-attendu.js
"""
import json
import sys
from pathlib import Path

from entrainement.inference import analyser, charger_modele, decouper
from entrainement.pretraitement import PRETRAITEMENT_VERSION, traits

# Phrases fictives : accents, élisions, capitales, espaces spéciales, vide, ponctuation.
PHRASES = [
    ("Tu ignores toujours mes messages.", "proche"),
    ("Je ne veux plus que tu viennes sans prévenir.", "proche"),
    ("Il m’a écrit « tu ignores toujours mes messages ».", "proche"),
    ("C’est évident que tu fais ça pour me vexer.", "proche"),
    ("Je suis toujours disponible après 17 h.", "professionnel"),
    ("Pourrais-tu me répondre avant vendredi ?", "professionnel"),
    ("Tu ne m'ÉCOUTES JAMAIS !!!", "proche"),
    ("NON MERCI.", "formel"),
    ("Voyez avec les RH, merci.", "professionnel"),
    ("Franchement… bravo pour le travail, vraiment génial.", "professionnel"),
    ("Vous êtes des incapables, tous autant que vous êtes.", "formel"),
    ("Je me sens complètement abandonnée par toi.", "proche"),
    ("Sans vouloir te vexer, ton rapport est nul.", "professionnel"),
    ("Si ça continue, vous allez le regretter.", "formel"),
    ("Merci pour ton aide d’hier, ça m’a vraiment soulagé.", "proche"),
    ("Qu'est-ce que tu n'as pas compris ??", "proche"),
    ("Bonjour\u00a0madame,\u202fje vous écris\tau sujet\u2009de ma facture.", "formel"),
    ("Œuvre, cœur, ÇA VA ?", "proche"),
    ("İstanbul et ẞ majuscule", "formel"),
    ("😀 super 😀", "proche"),
    ("", "proche"),
    ("   ", "formel"),
    ("...", "proche"),
    ("?!", "professionnel"),
    ("Tu fais \"toujours\" ça, `exprès`.", "non_precise"),
    ("M. Dupont n'est jamais là le lundi.", "formel"),
    ("Ça suffit maintenant, c'est la dernière fois que je te le dis.", "proche"),
    ("Je trouve que tu exagères un peu, non ?", "proche"),
    ("123 euros, c'est le prix ; pas 1 000 !", "formel"),
    ("\ufeffTexte avec BOM", "formel"),
    ("C'est TU qui décides, pas moi.", "proche"),
    ("Voyez la CAF ou EDF pour ça.", "formel"),
    ("Nooooon, tu plaisantes ?!", "proche"),
    ("Va sur www.exemple.fr, c'est expliqué.", "professionnel"),
    ("Quoi !? Encore ÇA ?", "proche"),
    ("!!", "proche"),
    ("Super, merci !!", "professionnel"),
    ("Madame DUPONT, veuillez trouver ci-joint le document.", "formel"),
    ("Le chapitre III de Louis XIII est en retard.", "formel"),
    ("Tu es vraiment NUL, tu m'entends ?!", "proche"),
    ("Venez tousssss !", "proche"),
] + [(t, "proche") for t in (
    # Cas de tests/test_pretraitement.py (CAS et EMOJIS), puis pièges propres au JS.
    "Nooon, trèèès bien", "NOOOON", "Louis XIII, chapitre III", "Tu es tjrs en retard, jms à l'heure",
    "stp", "Karim arrive à 17h30", "à 17 h, 8 heures ou 10:30", "3 heureux", "le 3 mars ou le 12/03",
    "20 € et 1 000 euros", "une rose sur la pierre", "c bien", "https://site.fr", "un partage 50/50",
    "L’autre m'a dit : ÉCOUTE", "Super 😡", "ok :-)", ":'(", "mdr", "xD", "🙄", "❤️", "👍🏽", "bof :/",
    "Il s'est marié hier", "Tu te maries, ma clémentine", "louis xiii, chapitre iii", "OUIIII MERCIII",
    "JAMAIIIS, TRÈÈÈS", "24/7 et 1/2 heure", "10/10 !", "le 5/3/2026", "🤷‍♀️ 🤦🏽‍♂️", "je t'aime <3",
    "<30 degrés", "Tu n'as pas lu le chapitre iii", "ouiiii", "wwww mmm XXX",
    "taxd", "👨‍👩‍👧 dimanche", "Rose arrive à 3 h", "ALLEEEZ !!!",
    "Encore merci pour le repas !!",  # H1 seul, non confirmé par la tête rouge
    "Rdv le 1er mars 2026 à 9 h, 15,50 €", "constructor et __proto__, toString",
)] + [(t, "formel") for t in (
    # Un critère ou une famille se déclenche seul : la tête rouge ne confirme pas.
    "Si on prend le 14, je peux réserver la salle.", "Tu m'envoies un petit mot de confirmation ?",
    "Si tu préfères, on peut décaler à mardi.",
)] + [(t, "proche") for t in (
    # Cas de tests/test_citations.py.
    "Il m'a écrit « tu es nul » hier.", "Le gardien m'a dit : \"vos enfants sont des sauvages\".",
    "« Tu es nul », m'a-t-elle répondu.", "Il a DIT “tu es nul” puis “dégage”.",
    "J'ai reçu un message : « tu es nul ».", "À chaque fois tu réponds « on verra » et rien ne change.",
    "Je te dis « tu es nul ».", "Je te l'ai déjà dit : « tu es nul ».", "« Tu es nul », je te l'ai écrit.",
    "Quel « génie » tu fais.", "« bénévole » ne veut pas dire « quand ça m'arrange »",
    "Ne me fais pas le coup du « j'avais pas vu ».", "Tu es nul.", "Il a dit « tu es nul",
    "Tu as tout dit. Quel « génie » !", "Mon oncle a grommelé « tu finiras seul comme ton père ».",
    "Avec son « tu n'es qu'une bonne à rien », elle m'a blessée.",
    "Je te préviens : « tu vas le regretter toute ta vie ».",
    "Quand je disais « tu es vraiment trop nul », je le pensais.", "Mon message disait « tu es vraiment trop nul ».",
    "« Tu es vraiment trop nul », je le maintiens.", "Tu parles de « bonne volonté » sans rien faire.",
)] + [(t, "proche") for t in (
    # Radicaux : verbes irréguliers, terminaisons, consonne double, mots trop courts.
    "Vous étiez pourtant prévenus, vous pourriez répondre.", "Pour toi je serais venue, tu ne voudrais jamais.",
    "Tes accusations incessantes et tes jugements agressifs me fatiguent.", "Arrêtez, arrêtons, arrêtaient, arrêterez-vous ?",
    "Elles appellent, il appela, nous appelons, une belle balle.", "Os, bus, as, dus, reçues, finissaient, finissions.",
)]

DECOUPES = [
    "Bonjour. Tu es là ? Oui !\nÀ demain",
    "M. Dupont est là. Mme Martin aussi.",
    "Fin… « Suite » ici.\u00a0Encore une",
    "  \n  ",
    "une seule phrase sans point",
    "Trois!!! Points??? Oui… Non.",
]


def attendus(modele):
    return {
        "version": PRETRAITEMENT_VERSION,
        "phrases": [{"texte": t, "registre": r, "traits": traits(t, r),
                     "analyse": analyser(modele, t, r)} for t, r in PHRASES],
        "decoupes": [{"texte": t, "phrases": decouper(t)} for t in DECOUPES],
    }


def ecrire(chemin_modele, sortie):
    donnees = attendus(charger_modele(chemin_modele))
    with open(sortie, "w", encoding="utf-8", newline="\n") as f:
        f.write("window.MOTMIROIR_PARITE = " + json.dumps(donnees, ensure_ascii=False) + ";\n")


if __name__ == "__main__":
    ecrire(Path(sys.argv[1]), Path(sys.argv[2]))
