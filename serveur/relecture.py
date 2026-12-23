"""Décider des propositions reçues, dans le conteneur, jamais par le web.

Usage : python -m serveur.relecture lister | accepter <n> | refuser <n> [motif] | supprimer <n> | exporter
        python -m serveur.relecture supprimer <n>-<m>   (seulement celles en attente)
"""
import json
import os
import re
import sys
from pathlib import Path

from serveur.propositions import Propositions


def chemin(env):
    return Path(env.get("MOTMIROIR_BASE") or "motmiroir.sqlite").with_name("propositions.sqlite")


def _notes(notes):
    return ", ".join(f"{c} {g}" for v in (notes["criteres"], notes["atouts"]) for c, g in v.items()) or "rien"


def decrire(p):
    lignes = [f"n° {p['id']} · phrase {p['phrase']} · {p['recue_le'][:10]} · {p['pseudonyme'] or 'anonyme'}",
              f"  « {p['texte']} »", f"  avis : {p['avis']} · actuel : {_notes(p['avant'])}"]
    if p["avis"] == "autre":
        lignes[-1] += f" · proposé : {_notes(p['apres'])}"
    if p["remarque"]:
        lignes.append("  remarque : " + p["remarque"].replace("\n", " / "))
    return "\n".join(lignes)


def main(arguments, env):
    commande, *reste = arguments or [""]
    if commande in ("lister", "exporter") and not reste:
        s = Propositions(chemin(env))
        if commande == "exporter":
            return 0, "".join(json.dumps(p, ensure_ascii=False) + "\n" for p in s.exporter())
        attente = s.lister()
        return 0, "\n\n".join([f"{len(attente)} en attente", *map(decrire, attente)]) + "\n"
    plage = re.fullmatch(r"([0-9]{1,17})-([0-9]{1,17})", reste[0]) if commande == "supprimer" and len(reste) == 1 else None
    if plage:
        n = Propositions(chemin(env)).supprimer_attente(int(plage[1]), int(plage[2]))
        return 0, f"{n} supprimée(s)\n"
    if commande in ("accepter", "refuser", "supprimer") and reste and reste[0].isdecimal() and len(reste[0]) < 18:
        numero, motif, s = int(reste[0]), " ".join(reste[1:]), Propositions(chemin(env))
        fait = s.supprimer(numero) if commande == "supprimer" else \
            s.decider(numero, {"accepter": "acceptee", "refuser": "refusee"}[commande], motif)
        return (0, f"n° {numero} : fait\n") if fait else (3, "Numéro inconnu ou déjà décidé.\n")
    return 2, __doc__.split("\n\n")[1]


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    code, texte = main(sys.argv[1:], os.environ)
    sys.stdout.write(texte)
    sys.exit(code)
