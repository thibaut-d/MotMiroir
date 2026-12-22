"""Tire de docs/taxonomie.md la grille lue par le service et par la page.

Usage : python -m outils.extraire_grille
"""
import json
import re
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
TAXONOMIE = RACINE / "docs" / "taxonomie.md"
FAMILLES = RACINE / "docs" / "conseils-familles.json"
COURTS = RACINE / "docs" / "conseils-courts.json"  # une ligne chacun, pour la page

RE_FICHE = re.compile(r"^#### ([A-H][0-9]) — (.+?)$(.*?)(?=^#{2,4} |\Z)", re.M | re.S)
RE_FAMILLE = re.compile(r"^### ([A-H])\. (.+?)$", re.M)


def champ(fiche, nom):
    m = re.search(rf"^- \*\*{nom}\.\*\* (.+?)$", fiche, re.M)
    if not m:
        raise ValueError(f"« {nom} » absent : {fiche[:80]!r}")
    return m.group(1).strip()


def extraire(taxonomie, familles):
    criteres = {
        code: {"libelle": titre.strip(), "definition": champ(corps, "Définition"),
               "conseil": champ(corps, "Conseil générique")}
        for code, titre, corps in RE_FICHE.findall(taxonomie)
    }
    titres = {code: titre.strip() for code, titre in RE_FAMILLE.findall(taxonomie)}
    return {
        "criteres": criteres,
        "familles": {f: {"libelle": titres[f], "conseil": c} for f, c in familles["familles"].items()},
        "general": familles["general"],
    }


def ajouter_courts(grille, courts):
    """La même grille, avec un conseil d'une ligne partout. Un code absent ou en trop est une erreur."""
    for partie in ("criteres", "familles"):
        if set(grille[partie]) != set(courts[partie]):
            raise ValueError(f"conseils courts incomplets : {partie}")
    return {**{partie: {c: {**v, "court": courts[partie][c]} for c, v in grille[partie].items()}
               for partie in ("criteres", "familles")}, "general": courts["general"]}


def fichiers():
    grille = extraire(TAXONOMIE.read_text(encoding="utf-8"), json.loads(FAMILLES.read_text(encoding="utf-8")))
    texte = json.dumps(grille, ensure_ascii=False, indent=1)
    page = json.dumps(ajouter_courts(grille, json.loads(COURTS.read_text(encoding="utf-8"))), ensure_ascii=False, indent=1)
    return {
        RACINE / "serveur" / "grille.json": texte + "\n",
        RACINE / "app" / "grille.js":
            "// Généré par outils/extraire_grille.py : ne pas modifier.\nwindow.MOTMIROIR_GRILLE = " + page + ";\n",
    }


if __name__ == "__main__":
    for chemin, contenu in fichiers().items():
        chemin.write_text(contenu, encoding="utf-8", newline="\n")
        print(chemin.relative_to(RACINE))
