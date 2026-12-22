"""Phrases courtes : mélange pour l'annotation à l'aveugle, puis tri.

Usage :
  python -m outils.phrases_courtes melanger DOSSIER
  python -m outils.phrases_courtes retenir DOSSIER

Règle : docs/superpowers/specs/2026-12-22-phrases-courtes-design.md. Aucune phrase de
contrôle n'est affichée.
"""
import json
import random
import re
import sys
import unicodedata
from collections import Counter
from pathlib import Path

from entrainement.donnees import FAMILLES_ROUGES

GRAINE = 2030
LOTS = 3
SOURCES = {"redaction-1.json": "apprentissage", "redaction-2.json": "apprentissage",
           "redaction-controle.json": "controle"}


def melanger(redactions, graine=GRAINE):
    """(phrases à annoter, clé). Les nouveaux numéros ne disent rien du groupe."""
    phrases = [{**p, "usage": usage} for usage, lot in redactions for p in lot]
    random.Random(graine).shuffle(phrases)
    cle = [{"id": i, "origine": p["id"], "groupe": p["groupe"], "registre": p["registre"],
            "usage": p["usage"], "texte": p["texte"]} for i, p in enumerate(phrases, 1)]
    return [{c: p[c] for c in ("id", "registre", "texte")} for p in cle], cle


def forme(texte):
    """Texte sans casse, accents ni ponctuation, pour repérer les doublons."""
    t = unicodedata.normalize("NFD", texte.lower())
    return " ".join(re.findall(r"[a-z0-9]+", "".join(c for c in t if not unicodedata.combining(c))))


def retenir(cle, annotations):
    """Une ligne par phrase, avec ses raisons de rejet."""
    notes = {a["id"]: a for a in annotations}
    if set(notes) != {p["id"] for p in cle} or len(notes) != len(annotations):
        raise ValueError("annotations manquantes, en double ou en trop")
    controle = {forme(p["texte"]) for p in cle if p["usage"] == "controle"}
    vues, lignes = set(), []
    for p in cle:
        a = notes[p["id"]]
        rouge = any(c[0] in FAMILLES_ROUGES for c in a["criteres"])
        rejets = []
        if (p["groupe"] == "blessante" and not rouge) or (p["groupe"] == "anodine" and a["criteres"]):
            rejets.append("désaccord")
        if p["usage"] == "apprentissage":
            f = forme(p["texte"])
            if f in controle:
                rejets.append("dans le contrôle")
            if f in vues:
                rejets.append("doublon")
            vues.add(f)
        lignes.append({**p, "consensus": {"criteres": a["criteres"], "atouts": a["atouts"]},
                       "rejets": rejets})
    return lignes


def main(action, dossier):
    d = Path(dossier)

    def lire(nom):
        return json.loads((d / nom).read_text(encoding="utf-8"))

    def ecrire(nom, texte):
        (d / nom).write_text(texte + "\n", encoding="utf-8", newline="\n")

    if action == "melanger":
        phrases, cle = melanger([(usage, lire(nom)) for nom, usage in SOURCES.items()])
        ecrire("cle.json", json.dumps(cle, ensure_ascii=False, indent=1))
        for k in range(LOTS):
            ecrire(f"a-annoter-{k + 1}.json", json.dumps(phrases[k::LOTS], ensure_ascii=False, indent=1))
        print(len(phrases), "phrases", Counter((p["usage"], p["groupe"]) for p in cle))
    elif action == "retenir":
        notes = [a for k in range(1, LOTS + 1) for a in lire(f"annotations-sonnet-{k}.json")]
        lignes = retenir(lire("cle.json"), notes)
        for usage in ("apprentissage", "controle"):
            s = [l for l in lignes if l["usage"] == usage]
            ecrire(f"{usage}.jsonl", "\n".join(json.dumps(l, ensure_ascii=False) for l in s))
            print(usage, "retenues", Counter(l["groupe"] for l in s if not l["rejets"]),
                  "rejets", Counter((l["groupe"], r) for l in s for r in l["rejets"]))
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main(*sys.argv[1:])
