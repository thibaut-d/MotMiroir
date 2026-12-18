"""Plan de génération des messages de la base du démonstrateur.

Usage : python -m outils.plan_generation N GRAINE SORTIE.json

Chaque emplacement fixe le registre, la relation, le thème, la cible (type de
difficulté attendu) et la longueur. Le rédacteur écrit un message par
emplacement ; le plan garantit la répartition et limite les doublons.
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


if __name__ == "__main__":
    n, graine, sortie = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
    p = plan(n, graine)
    Path(sortie).write_text(
        "[\n" + ",\n".join("  " + json.dumps(e, ensure_ascii=False) for e in p) + "\n]\n",
        encoding="utf-8")
    print(f"{len(p)} emplacements -> {sortie}")
