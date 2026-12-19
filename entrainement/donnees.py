"""Lecture de la base fusionnée : un exemple par phrase, avec ses cibles."""
import json
from pathlib import Path

FAMILLES_ROUGES = set("ABCDEFH")


def exemples(chemin):
    sortie = []
    for ligne in Path(chemin).read_text(encoding="utf-8").splitlines():
        if not ligne.strip():
            continue
        m = json.loads(ligne)
        for p in m["phrases"]:
            sortie.append({
                "texte": p["texte"], "registre": m["registre"], "split": m["split"],
                "message": m["id"], "cible": m.get("cible", ""),
                "criteres": dict(p["consensus"]["criteres"]),
                "atouts": dict(p["consensus"]["atouts"]),
            })
    return sortie


def cibles(ex):
    """Étiquettes binaires d'une phrase : rouge, familles, critères, atouts."""
    c = set(ex["criteres"]) | set(ex["atouts"])
    familles = {code[0] for code in ex["criteres"]}
    c.update("fam:" + f for f in familles)
    if familles & FAMILLES_ROUGES:
        c.add("rouge")
    return c
