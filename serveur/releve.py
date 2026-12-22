"""Affiche les dépenses et les compteurs du mois. Usage : python -m serveur.releve

N'importe pas le service : il chargerait les deux bibliothèques d'API dans le même conteneur.
"""
import os

from serveur.compteur import Compteur, budgets


def releve(compteur):
    lignes = [f"{f} : {compteur.depense(f) / 1e6:.2f} $ sur {b / 1e6:.2f} $" for f, b in compteur.budgets.items()]
    return "\n".join(lignes + [f"{nom} : {n}" for nom, n in sorted(compteur.evenements().items())])


if __name__ == "__main__":
    print(releve(Compteur(os.environ["MOTMIROIR_BASE"], b"", budgets(os.environ), 0)))
