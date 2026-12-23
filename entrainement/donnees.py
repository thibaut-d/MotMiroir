"""Lecture de la base fusionnée : un exemple par phrase, avec ses cibles."""
import json
from pathlib import Path

FAMILLES_ROUGES = set("ABCDEFH")
CRITERES = [f + str(i) for f, n in zip("ABCDEFGH", (5, 5, 5, 5, 3, 4, 3, 2)) for i in range(1, n + 1)]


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


def courtes_retenues(chemin, nom="courte"):
    """Phrases courtes retenues pour l'apprentissage. Elles ne viennent d'aucun
    message de la base ; chacune est sa propre source."""
    lignes = [json.loads(l) for l in Path(chemin).read_text(encoding="utf-8").splitlines()]
    if any(l["usage"] != "apprentissage" for l in lignes):
        raise ValueError("les phrases de contrôle ne servent jamais à l'apprentissage")
    return [{"texte": l["texte"], "registre": l["registre"], "message": f"{nom}-{l['id']}",
             "index": 0, "cible": "", "criteres": dict(l["consensus"]["criteres"]),
             "atouts": dict(l["consensus"]["atouts"]), "augmente": True}
            for l in lignes if not l["rejets"]]


def historiques(phrases, bilan):
    """Phrases du corpus de 2021, aux étiquettes partielles : `cibles` donne les têtes positives,
    `connus` celles dont la réponse est connue. Les autres têtes ignorent la phrase."""
    lignes = json.loads(Path(phrases).read_text(encoding="utf-8"))
    gardees = {n: c["tete"] for n, c in
               json.loads(Path(bilan).read_text(encoding="utf-8"))["correspondances"].items() if c["gardee"]}
    sortie = []
    for p in lignes:
        if p["usage"] not in ("apprentissage", "verification") or p.get("exclue"):
            continue
        if p["groupe"] == "anodine":
            positives, connus = set(), {"rouge", *CRITERES, *("fam:" + f for f in "ABCDEFGH")}
        else:
            positives = {"rouge"} | {gardees[t] for t in p["tips"] if t in gardees}
            positives |= {"fam:" + t[0] for t in positives if t in CRITERES}
            connus = positives | set(gardees.values())
        sortie.append({"texte": p["texte"], "registre": "non_precise", "message": f"historique-{p['id']}",
                       "index": 0, "cible": "", "criteres": {}, "atouts": {}, "augmente": True,
                       "cibles": positives, "connus": connus})
    return sortie


def ajoutees(chemin, nom="ajout"):
    """Phrases ajoutées, aux étiquettes partielles : leur statut, et le critère visé s'il est sûr."""
    sortie = []
    for l in map(json.loads, Path(chemin).read_text(encoding="utf-8").splitlines()):
        if l["rejets"]:
            continue
        positives = {"rouge"} if l["groupe"] == "blessante" else set()
        if l.get("critere"):
            positives |= {l["critere"], "fam:" + l["critere"][0]}
        sortie.append({"texte": l["texte"], "registre": l["registre"], "message": f"{nom}-{l['id']}", "index": 0, "cible": "",
                       "criteres": {}, "atouts": {}, "augmente": True, "type": l.get("type"),
                       "cibles": positives, "connus": positives | {"rouge"}})
    return sortie


def equilibrer(historique):
    """Ajoute `part` : les questions anodines pèsent en tout autant que les questions à problème, et de
    même pour les phrases de plus de 20 mots. Une phrase des deux sortes prend la plus petite part."""
    sortes = (lambda h: "?" in h["texte"], lambda h: len(h["texte"].split()) > 20)
    parts = []
    for sorte in sortes:
        n = [sum(sorte(h) and bool(h["cibles"]) == p for h in historique) for p in (True, False)]
        parts.append(min(1, n[0] / n[1]) if n[1] else 1)
    return [{**h, "part": 1 if h["cibles"] else min([p for s, p in zip(sortes, parts) if s(h)], default=1)}
            for h in historique]


def cibles(ex):
    """Étiquettes binaires d'une phrase : rouge, familles, critères, atouts."""
    if "cibles" in ex:
        return set(ex["cibles"])
    c = set(ex["criteres"]) | set(ex["atouts"])
    familles = {code[0] for code in ex["criteres"]}
    c.update("fam:" + f for f in familles)
    if familles & FAMILLES_ROUGES:
        c.add("rouge")
    return c
