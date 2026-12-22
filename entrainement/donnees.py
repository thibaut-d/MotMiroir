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
        for i, p in enumerate(m["phrases"]):
            sortie.append({
                "texte": p["texte"], "registre": m["registre"], "split": m["split"],
                "message": m["id"], "index": i, "cible": m.get("cible", ""),
                "criteres": dict(p["consensus"]["criteres"]),
                "atouts": dict(p["consensus"]["atouts"]),
            })
    return sortie


def variantes_llm(chemin):
    """{(message, index): variantes} ; les variantes rejetées ou écartées sont ignorées."""
    sortie = {}
    for ligne in Path(chemin).read_text(encoding="utf-8").splitlines():
        v = json.loads(ligne)
        if v["rejets"] or v["ecartee_pour"]:
            continue
        sortie.setdefault((v["message"], v["index"]), []).append({
            "texte": v["texte"], "registre": v["registre"], "message": v["message"],
            "index": v["index"], "cible": "", "criteres": dict(v["consensus"]["criteres"]),
            "atouts": dict(v["consensus"]["atouts"]), "augmente": True,
        })
    return sortie


def paires_retenues(chemin):
    """Phrases des paires minimales retenues. Elles ne viennent d'aucun message de la
    base ; les deux moitiés comptent comme une seule source pour le vocabulaire."""
    lignes = [json.loads(l) for l in Path(chemin).read_text(encoding="utf-8").splitlines()]
    return [{"texte": l["texte"], "registre": l["registre"], "message": f"paire-{l['paire']}",
             "index": 0, "cible": "", "criteres": dict(l["consensus"]["criteres"]),
             "atouts": dict(l["consensus"]["atouts"]), "augmente": True}
            for l in lignes if not l["rejets"]]


def courtes_retenues(chemin):
    """Phrases courtes retenues pour l'apprentissage. Elles ne viennent d'aucun
    message de la base ; chacune est sa propre source."""
    lignes = [json.loads(l) for l in Path(chemin).read_text(encoding="utf-8").splitlines()]
    if any(l["usage"] != "apprentissage" for l in lignes):
        raise ValueError("les phrases de contrôle ne servent jamais à l'apprentissage")
    return [{"texte": l["texte"], "registre": l["registre"], "message": f"courte-{l['id']}",
             "index": 0, "cible": "", "criteres": dict(l["consensus"]["criteres"]),
             "atouts": dict(l["consensus"]["atouts"]), "augmente": True}
            for l in lignes if not l["rejets"]]


def cibles(ex):
    """Étiquettes binaires d'une phrase : rouge, familles, critères, atouts."""
    c = set(ex["criteres"]) | set(ex["atouts"])
    familles = {code[0] for code in ex["criteres"]}
    c.update("fam:" + f for f in familles)
    if familles & FAMILLES_ROUGES:
        c.add("rouge")
    return c
