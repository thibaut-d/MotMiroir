"""Plan de génération des messages de la base du démonstrateur.

Usage : python -m outils.plan_generation N GRAINE SORTIE.json
        python -m outils.plan_generation --cible GRAINE DEBUT SORTIE.json

Chaque emplacement fixe le registre, la relation, le thème, la cible (type de
difficulté attendu) et la longueur. Le rédacteur écrit un message par
emplacement ; le plan garantit la répartition et limite les doublons.

Le mode ciblé (base v1) ajoute des emplacements qui demandent chacun un
phénomène rare, décrit en langage courant : le rédacteur ne voit ni code ni
terme du guide. `phenomene_code` sert au contrôle et n'est jamais montré.
"""
import json
import random
import sys
from pathlib import Path

RELATIONS = {
    "proche": {
        "couple": ["tâches ménagères", "argent du ménage", "belle-famille", "vacances",
                   "retards et oublis", "temps passé ensemble", "écrans et téléphone",
                   "projet de déménagement"],
        "famille": ["enfant adolescent et règles", "parent âgé", "fratrie et héritage",
                    "fêtes de famille", "garde des enfants", "prêt d'argent",
                    "choix de vie critiqués", "visites"],
        "amis": ["argent avancé", "annulations", "organisation d'un week-end",
                 "objet prêté", "message resté sans réponse", "colocation",
                 "groupe d'amis", "anniversaire oublié"],
    },
    "professionnel": {
        "travail": ["délai non tenu", "répartition des tâches", "réunion", "erreur sur un dossier",
                    "demande de congés", "retour sur un travail", "relance d'un client",
                    "conflit entre collègues", "consigne de la hiérarchie", "surcharge",
                    "télétravail", "fournisseur en retard", "recrutement", "facturation"],
        "association": ["bénévoles absents", "trésorerie", "organisation d'un événement",
                        "assemblée générale", "répartition des rôles"],
    },
    "formel": {
        "administration": ["dossier d'allocation", "impôts", "carte grise", "inscription scolaire",
                           "mairie et voirie", "retraite", "santé et remboursement"],
        "entreprise": ["colis non livré", "facture contestée", "résiliation d'abonnement",
                       "garantie et réparation", "remboursement", "rendez-vous manqué"],
        "voisinage": ["bruit", "stationnement", "parties communes", "travaux", "animaux",
                      "haie et clôture", "charges de copropriété"],
        "inconnu": ["annonce de vente", "réservation", "objet trouvé", "covoiturage",
                    "réponse à un avis en ligne"],
    },
}
# Proportions des types de difficulté attendus.
CIBLES = {
    "sans problème": 0.35,
    "léger": 0.15,
    "net": 0.30,
    "fort": 0.10,
    "sous-affirmation": 0.10,
}
# Phénomènes rares visés par la v1 : ce que fait l'auteur, en langage courant.
PHENOMENES = {
    "A2": ["l'auteur traite le destinataire d'un nom injurieux ou grossier",
           "l'auteur, à bout, lâche une insulte directe à la personne",
           "l'auteur qualifie la personne d'un mot vexant et vulgaire"],
    "A3": ["l'auteur se moque de la personne et la tourne en ridicule",
           "l'auteur rabaisse la personne, comme si elle ne valait pas grand-chose",
           "l'auteur traite de haut ce que la personne a fait, avec mépris"],
    "A4": ["l'auteur explique les choses comme à un enfant, sur un ton supérieur",
           "l'auteur se pose en sachant et propose son aide de façon condescendante",
           "l'auteur sous-entend, sous couvert de gentillesse, que l'autre n'est pas capable"],
    "A5": ["l'auteur compare la personne à un frère, une sœur ou un collègue nommé, à son désavantage",
           "l'auteur dit que quelqu'un d'autre, qu'il nomme, fait bien mieux que le destinataire",
           "l'auteur oppose le destinataire à une autre personne présentée comme exemplaire"],
    "B4": ["l'auteur annonce comme certain que ça finira mal",
           "l'auteur prédit que la personne ne changera jamais ou échouera forcément",
           "l'auteur affirme que la relation ou le projet est voué à l'échec"],
    "B5": ["l'auteur dit qu'il se sent mis de côté ou trahi, comme si c'était un sentiment, alors que le mot décrit ce que l'autre lui a fait",
           "l'auteur écrit qu'il se sent utilisé, manipulé ou pris pour un idiot",
           "l'auteur dit qu'il se sent ignoré ou abandonné par la personne"],
    "C2": ["l'auteur rend la personne responsable de son humeur (« tu me rends dingue »), sans dire ce qu'elle a fait",
           "l'auteur écrit que l'autre l'énerve ou le déprime, sans préciser par quel acte",
           "l'auteur reproche à la personne de lui gâcher le moral"],
    "C3": ["l'auteur rappelle tout ce qu'il a fait ou sacrifié pour obtenir quelque chose",
           "l'auteur fait sentir à la personne qu'elle lui doit bien ça",
           "l'auteur met en avant sa souffrance pour faire céder l'autre"],
    "C4": ["l'auteur répond à un reproche en retournant la faute contre l'autre (la situation contient ce reproche)",
           "l'auteur se défend d'une critique en rappelant les torts de l'autre",
           "l'auteur répond à un reproche par « et toi alors ? » ou en rappelant qui a commencé"],
    "C5": ["l'auteur présente sa décision comme imposée par les autres ou les règles, en niant qu'il a le choix",
           "l'auteur se dit impuissant (« je n'y peux rien ») pour faire culpabiliser l'autre",
           "l'auteur dit que c'est l'autre qui l'oblige à agir ainsi"],
    "D2": ["l'auteur ferme toute discussion : c'est à prendre ou à laisser",
           "l'auteur pose une alternative binaire et refuse d'en parler davantage",
           "l'auteur conclut que sa position n'est pas négociable, point final"],
    "D5": ["l'auteur décide à la place de l'autre sur un sujet qui le regarde, sans qu'on lui ait rien demandé",
           "l'auteur impose sa solution pour la vie privée ou le travail de l'autre",
           "l'auteur dit à l'autre ce qu'il doit faire de sa propre vie, sans y être invité"],
    "E1": ["l'auteur répond à une personne qui a confié une difficulté en minimisant ce qu'elle vit (la situation contient cette confidence)",
           "l'auteur dit à l'autre qu'il exagère ou qu'il n'y a pas de quoi être triste",
           "l'auteur coupe court à une plainte par une réassurance rapide qui ferme le sujet"],
    "E3": ["l'auteur esquive la question ou la demande que l'autre lui a faite (la situation la contient) et parle d'autre chose",
           "l'auteur répond à côté et repousse le sujet à plus tard, sans date",
           "l'auteur oppose une fin de non-recevoir à ce que l'autre demande"],
    "F1": ["l'auteur fait un reproche sous forme ironique, en disant le contraire de ce qu'il pense",
           "l'auteur remercie ou félicite de façon sarcastique pour quelque chose de raté",
           "l'auteur glisse une pique ironique au milieu d'un message par ailleurs normal"],
    "F2": ["l'auteur laisse deviner un reproche par une allusion, sans nommer la personne",
           "l'auteur écrit un constat lourd de sous-entendus au lieu de dire ce qui le gêne",
           "l'auteur pose une fausse question qui contient un reproche"],
    "F3": ["l'auteur commence par une précaution ou un compliment, aussitôt contredit par une critique blessante",
           "l'auteur dit « sans vouloir te vexer » puis vexe",
           "l'auteur dit qu'il ne veut pas juger, puis juge"],
    "F4": ["l'auteur appuie son reproche sur l'avis des autres (« tout le monde trouve que… »)",
           "l'auteur dit que d'autres personnes pensent comme lui, pour donner du poids à sa critique",
           "l'auteur prend des tiers à témoin pour montrer qu'il a raison"],
    "G1": ["l'auteur se plaint d'une situation sans dire ce qu'il attend concrètement",
           "l'auteur demande que « les choses changent » ou qu'on « fasse un effort », sans préciser quoi",
           "l'auteur exprime un souhait vague que personne ne pourra vraiment satisfaire"],
    "G3": ["l'auteur a un vrai problème à signaler mais le noie tellement dans les compliments qu'on risque de ne pas le voir",
           "l'auteur réduit à « un petit détail » un problème qui est en réalité important",
           "l'auteur empile les précautions au point que la critique devient presque invisible"],
    "H1": ["l'auteur écrit un ou plusieurs mots en majuscules pour crier",
           "l'auteur répète les points d'exclamation ou d'interrogation sous le coup de l'agacement",
           "l'auteur insiste par la typographie (majuscules, lettres répétées, ponctuation multiple)"],
    "H2": ["l'auteur emploie un juron ou un mot grossier dans son message",
           "l'auteur s'exprime de façon vulgaire sous le coup de l'énervement",
           "l'auteur lâche un gros mot à propos de la situation"],
}
LONGUEURS = {"1 à 3 phrases": 0.45, "4 à 6 phrases": 0.40, "7 à 10 phrases": 0.15}


def _repartir(n, parts, rng):
    """Liste de n étiquettes respectant les proportions, mélangée."""
    etiquettes = []
    for nom, part in parts.items():
        etiquettes += [nom] * round(n * part)
    noms = list(parts)
    while len(etiquettes) < n:
        etiquettes.append(noms[len(etiquettes) % len(noms)])
    etiquettes = etiquettes[:n]
    rng.shuffle(etiquettes)
    return etiquettes


def plan(n, graine):
    rng = random.Random(graine)
    registres = list(RELATIONS)
    par_registre = [n // 3 + (i < n % 3) for i in range(3)]
    emplacements = []
    for registre, k in zip(registres, par_registre):
        couples = [(rel, th) for rel, themes in RELATIONS[registre].items() for th in themes]
        rng.shuffle(couples)
        for i in range(k):
            rel, theme = couples[i % len(couples)]
            emplacements.append({"registre": registre, "relation": rel, "theme": theme})
    cibles = _repartir(n, CIBLES, rng)
    longueurs = _repartir(n, LONGUEURS, rng)
    rng.shuffle(emplacements)
    for i, (e, c, l) in enumerate(zip(emplacements, cibles, longueurs), 1):
        e.update(id=i, cible=c, longueur=l)
    return [{k: e[k] for k in ("id", "registre", "relation", "theme", "cible", "longueur")}
            for e in emplacements]


def plan_cible(n_libres, graine, debut, par_critere=None):
    """200 emplacements ciblés (sauf `par_critere`) et `n_libres` tirés comme `plan`."""
    rng = random.Random(graine)
    if par_critere is None:
        codes = list(PHENOMENES)
        base, reste = divmod(200, len(codes))
        bonus = set(rng.sample(codes, reste))
        par_critere = {c: base + (c in bonus) for c in codes}
    registres = list(RELATIONS)
    longueurs = _repartir(sum(par_critere.values()), LONGUEURS, rng)
    cibles = []
    for code, k in par_critere.items():
        depart = rng.randrange(3)
        for i in range(k):
            registre = registres[(depart + i) % 3]
            couples = [(rel, th) for rel, themes in RELATIONS[registre].items() for th in themes]
            rel, theme = rng.choice(couples)
            descr = PHENOMENES[code][i % len(PHENOMENES[code])]
            cibles.append({"registre": registre, "relation": rel, "theme": theme,
                           "cible": "ciblé", "longueur": longueurs[len(cibles)],
                           "phenomene": descr, "phenomene_code": code})
    libres = [{k: v for k, v in e.items() if k != "id"} for e in plan(n_libres, graine)]
    tous = cibles + libres
    rng.shuffle(tous)
    ordre = ("id", "registre", "relation", "theme", "cible", "longueur",
             "phenomene", "phenomene_code")
    return [{k: e[k] for k in ordre if k in e} for e in
            (dict(e, id=debut + i) for i, e in enumerate(tous))]


def _ecrire(p, sortie):
    Path(sortie).write_text(
        "[\n" + ",\n".join("  " + json.dumps(e, ensure_ascii=False) for e in p) + "\n]\n",
        encoding="utf-8", newline="\n")
    print(f"{len(p)} emplacements -> {sortie}")


if __name__ == "__main__":
    if sys.argv[1] == "--cible":
        graine, debut, sortie = int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
        _ecrire(plan_cible(100, graine, debut), sortie)
    else:
        n, graine, sortie = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
        _ecrire(plan(n, graine), sortie)
