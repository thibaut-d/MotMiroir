"""Copie des messages pour les annotateurs, sans les champs qui trahissent la cible.

Usage : python -m outils.copie_annotateurs DOSSIER
Écrit DOSSIER/a-annoter-<tranche>.json pour chaque DOSSIER/messages-<tranche>.json.
"""
import json
import sys
from pathlib import Path

VISIBLES = ("id", "registre", "relation", "situation", "phrases")


def copie(messages):
    return [{k: m[k] for k in VISIBLES} for m in messages]


def main(dossier):
    d = Path(dossier)
    for f in sorted(d.glob("messages-*.json")):
        tranche = f.stem[len("messages-"):]
        sortie = d / f"a-annoter-{tranche}.json"
        messages = json.loads(f.read_text(encoding="utf-8"))
        sortie.write_text(json.dumps(copie(messages), ensure_ascii=False, indent=1) + "\n",
                          encoding="utf-8", newline="\n")
        print(f"{len(messages)} messages -> {sortie}")


if __name__ == "__main__":
    main(sys.argv[1])
