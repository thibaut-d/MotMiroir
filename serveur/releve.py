"""Affiche les dépenses et les compteurs du mois. Usage : python -m serveur.releve"""
import os

from serveur.compteur import Compteur
from serveur.service import lire_reglages


def releve(compteur):
    lignes = [f"{f} : {compteur.depense(f) / 1e6:.2f} $ sur {b / 1e6:.2f} $" for f, b in compteur.budgets.items()]
    return "\n".join(lignes + [f"{nom} : {n}" for nom, n in sorted(compteur.evenements().items())])


if __name__ == "__main__":
    r = lire_reglages(os.environ)
    print(releve(Compteur(r["base"], r["secret"], r["budgets"], r["quota"])))
