"""Lexiques du nettoyage, partagés avec app/modele.js.

Usage : python -m entrainement.lexiques   (réécrit app/lexiques.js)

Les prénoms viennent du fichier des prénoms de l'INSEE (Licence Ouverte) : les 1 000
plus donnés depuis 1940, moins ceux qui sont aussi des mots courants une fois
les accents retirés (« marié » et « Marie » se confondent). Le reste est
écrit pour le projet. Toutes les formes sont en minuscules et sans accents.
"""
import json
from pathlib import Path

LEXIQUES = json.loads(Path(__file__).with_name("lexiques.json").read_text(encoding="utf-8"))
SORTIE = Path(__file__).resolve().parent.parent / "app" / "lexiques.js"


def javascript():
    return ("// Généré par python -m entrainement.lexiques. Ne pas modifier à la main.\n"
            "window.MOTMIROIR_LEXIQUES = "
            + json.dumps(LEXIQUES, ensure_ascii=False, separators=(",", ":")) + ";\n")


if __name__ == "__main__":
    with open(SORTIE, "w", encoding="utf-8", newline="\n") as f:
        f.write(javascript())
