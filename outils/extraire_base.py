"""Tire de la base annotée ce que montre la page Contribuer et ce que le service accepte.

Le test gelé n'en fait jamais partie : le montrer l'userait.
Usage : python -m outils.extraire_base
"""
import json
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
BASE = RACINE / "donnees" / "v1" / "base.jsonl"
RELECTURES = RACINE / "donnees" / "v1" / "relectures.jsonl"  # sortie de « serveur.relecture exporter »
VERSION = "v1"


def lignes(chemin):
    return [json.loads(x) for x in chemin.read_text(encoding="utf-8").split("\n") if x.strip()] if chemin.exists() else []


def ecart(p):
    """« codes » si les deux IA n'ont pas vu les mêmes critères, « gravite » si seul le niveau change, sinon rien."""
    if p["a_relire"]:
        return "codes"
    a, b = ({k: x[k] for k in ("criteres", "atouts")} for x in p["annotations"].values())
    return "" if a == b else "gravite"


def extraire(messages, relectures=()):
    page, service, relues = [], {}, {}
    for r in relectures:
        if r["version"] == VERSION:
            relues.setdefault(r["phrase"], []).append(
                {"avis": r["avis"], "apres": r["apres"], "remarque": r["remarque"], "pseudonyme": r["pseudonyme"]})
    for m in messages:
        if m["split"] == "test":
            continue
        phrases = []
        for n, p in enumerate(m["phrases"], 1):
            cle, notes = f"{m['id']}-{n}", {k: p["consensus"][k] for k in ("criteres", "atouts")}
            service[cle] = {"texte": p["texte"], **notes}
            phrases.append({"texte": p["texte"], **notes, "ecart": ecart(p),
                            **({"relectures": relues[cle]} if cle in relues else {})})
        page.append({"id": m["id"], "registre": m["registre"], "situation": m["situation"], "phrases": phrases})
    inconnues = set(relues) - set(service)
    if inconnues:
        raise ValueError(f"relectures sans phrase publique : {sorted(inconnues)}")
    return page, service


def fichiers():
    page, service = extraire(lignes(BASE), lignes(RELECTURES))
    def compact(x):
        return json.dumps(x, ensure_ascii=False, separators=(",", ":"))
    return {
        RACINE / "app" / "base.js": "// Généré par outils/extraire_base.py : ne pas modifier.\nwindow.MOTMIROIR_BASE = "
                                    + compact({"version": VERSION, "messages": page}) + ";\n",
        RACINE / "serveur" / "phrases.json": compact({"version": VERSION, "phrases": service}) + "\n",
    }


if __name__ == "__main__":
    for chemin, contenu in fichiers().items():
        chemin.write_text(contenu, encoding="utf-8", newline="\n")
        print(chemin.relative_to(RACINE), len(contenu.encode()) // 1024, "Ko")
