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
    "A2": ["l'auteur, excédé, traite le destinataire d'un nom vexant et vulgaire",
           "l'auteur lâche un mot blessant et cru qui vise directement la personne",
           "l'auteur qualifie la personne elle-même d'un terme injurieux, pas seulement ce qu'elle a fait"],
    "A3": ["l'auteur tourne en ridicule ce que la personne a fait et la fait passer pour moins que rien",
           "l'auteur rabaisse la personne, comme si elle ne valait pas grand-chose",
           "l'auteur traite de haut le travail ou les efforts de la personne, avec dédain"],
    "A4": ["l'auteur explique les choses lentement, comme à un enfant, alors que l'autre est un adulte compétent",
           "l'auteur se pose en expert et propose son aide d'un ton supérieur",
           "l'auteur laisse entendre, sous couvert de gentillesse, que l'autre n'est pas capable"],
    "A5": ["l'auteur met la personne en balance avec un proche qu'il cite par son prénom, au désavantage du destinataire",
           "l'auteur dit qu'une autre personne, qu'il nomme, s'en sort bien mieux que le destinataire",
           "l'auteur oppose le destinataire à quelqu'un d'autre présenté comme exemplaire"],
    "B4": ["l'auteur annonce comme certain que la situation va mal tourner",
           "l'auteur prédit que la personne n'y arrivera pas, quoi qu'elle fasse",
           "l'auteur affirme que la relation ou le projet n'a aucun avenir"],
    "B5": ["l'auteur dit qu'il se sent mis de côté ou trahi, comme si c'était une émotion, alors que le mot décrit ce que l'autre lui a fait",
           "l'auteur écrit qu'il se sent utilisé, manipulé ou pris pour un imbécile",
           "l'auteur dit qu'il se sent ignoré ou laissé tomber par la personne"],
    "C2": ["l'auteur rend la personne responsable de son humeur, sans dire quel acte précis l'a provoquée",
           "l'auteur écrit que l'autre l'agace ou le déprime, en général, sans préciser pourquoi",
           "l'auteur accuse la personne de lui gâcher le moral"],
    "C3": ["l'auteur rappelle tout ce qu'il a fait ou sacrifié pour obtenir quelque chose en retour",
           "l'auteur fait sentir à la personne qu'elle a une dette envers lui",
           "l'auteur met en avant sa souffrance ou sa fatigue pour faire céder l'autre"],
    "C4": ["l'auteur, à qui on vient d'adresser une critique (la situation la contient), renvoie la faute sur l'autre",
           "l'auteur se défend d'une critique en rappelant les torts passés de l'autre",
           "l'auteur répond à une critique en rappelant que c'est l'autre qui a commencé"],
    "C5": ["l'auteur présente sa décision comme imposée par les autres ou par les règles, en niant qu'il a le choix",
           "l'auteur se dit désarmé, sans aucune marge, pour que l'autre se sente coupable",
           "l'auteur explique que c'est l'autre qui le force à agir ainsi"],
    "D2": ["l'auteur ferme toute discussion : l'autre accepte ses conditions telles quelles ou rien",
           "l'auteur pose deux options seulement et refuse d'en parler davantage",
           "l'auteur conclut que sa position est définitive et qu'il n'y reviendra pas"],
    "D5": ["l'auteur décide à la place de l'autre sur un sujet qui le regarde, sans qu'on lui ait rien demandé",
           "l'auteur impose sa solution pour la vie privée ou le travail de l'autre",
           "l'auteur dit à l'autre comment organiser sa propre vie, sans y être invité"],
    "E1": ["l'auteur répond à une personne qui a confié une difficulté (la situation contient cette confidence) en relativisant ce qu'elle traverse",
           "l'auteur juge exagérée la tristesse que l'autre exprime",
           "l'auteur coupe court à une plainte par un réconfort rapide qui clôt le sujet"],
    "E3": ["l'auteur ne répond pas à la question que l'autre lui a posée (la situation la contient) et parle d'autre chose",
           "l'auteur repousse le sujet que l'autre a soulevé à plus tard, sans date",
           "l'auteur refuse d'entrer en matière sur ce que l'autre demande, sans explication"],
    "F1": ["l'auteur dit le contraire de ce qu'il pense pour piquer l'autre",
           "l'auteur remercie ou félicite en faisant semblant, pour quelque chose de raté",
           "l'auteur glisse une pique moqueuse, au sens inversé, au milieu d'un message par ailleurs normal"],
    "F2": ["l'auteur laisse deviner ce qui le dérange par une allusion, sans nommer la personne visée",
           "l'auteur écrit un constat lourd de sens au lieu de dire franchement ce qui le gêne",
           "l'auteur pose une question qui n'en est pas une, pour faire comprendre son mécontentement"],
    "F3": ["l'auteur commence par une précaution polie, aussitôt démentie par une critique blessante",
           "l'auteur annonce qu'il ne veut pas froisser, puis froisse",
           "l'auteur assure qu'il ne veut pas juger, puis juge sévèrement"],
    "F4": ["l'auteur appuie sa critique sur l'avis de plusieurs autres personnes",
           "l'auteur dit que d'autres pensent comme lui, pour donner du poids à ce qu'il conteste",
           "l'auteur convoque l'opinion de l'entourage pour montrer qu'il a raison"],
    "G1": ["l'auteur se plaint d'une situation sans dire ce qu'il attend concrètement",
           "l'auteur souhaite une amélioration générale, sans préciser quoi ni comment",
           "l'auteur exprime un souhait si vague que personne ne pourra vraiment y répondre"],
    "G3": ["l'auteur a un vrai problème à signaler mais l'entoure de tant de compliments qu'on risque de ne pas le voir",
           "l'auteur présente comme anodin un problème qui est en réalité important",
           "l'auteur empile les précautions au point que la critique devient presque invisible"],
    "H1": ["l'auteur écrit un ou plusieurs mots entièrement en capitales pour crier",
           "l'auteur répète les points d'exclamation ou d'interrogation sous le coup de l'agacement",
           "l'auteur insiste par la typographie : capitales, lettres répétées, ponctuation multiple"],
    "H2": ["l'auteur emploie un juron dans son message",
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
