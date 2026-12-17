"""Contrôle du corpus de connaissances : plan des fiches, citations, sources.

Bibliothèque standard uniquement.
"""
import argparse
import re
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]
DOSSIER = RACINE / "docs" / "connaissances"

SECTIONS = (
    "En bref",
    "Modèle",
    "Ce que l’approche juge problématique dans une formulation",
    "Ce qu’elle conseille",
    "Gradation",
    "Limites et critiques",
    "Preuves disponibles",
    "Intérêt pour MotMiroir",
    "Sources",
    "À vérifier dans l’ouvrage",
)
STATUTS = (
    "lu en entier",
    "partiellement lu",
    "résumé ou notice seulement",
    "cité de seconde main par",
)
NIVEAUX = ("A", "B", "C", "D", "sans objet")
MOTS_MAX = 15
POINTS_MAX = 5

IDENTIFIANT = r"[A-Z][A-Z0-9]*(?:-[A-Z0-9]+)*-(?:\d{4}[a-z]?|SD)"
CROCHET = re.compile(r"\[([^\[\]]+)\](?!\()")
ID_SEUL = re.compile(rf"^\s*({IDENTIFIANT})\s*(?:,.*)?$")
ENTETE = re.compile(
    r"^> Fiche du corpus de connaissances MotMiroir · rédigée le \d{4}-\d{2}-\d{2}"
    r" · niveau de preuve : (.+)$", re.M)
GUILLEMETS = re.compile(r"«([^»]*)»|“([^”]*)”")


def _apostrophes(texte):
    return texte.replace("’", "'")


def citations(texte):
    """Identifiants de sources cités entre crochets."""
    trouves = set()
    for contenu in CROCHET.findall(texte):
        for morceau in contenu.split(";"):
            m = ID_SEUL.match(morceau)
            if m:
                trouves.add(m.group(1))
    return trouves


def lire_sources(chemin):
    sources, courant, dans_code = {}, None, False
    for ligne in chemin.read_text(encoding="utf-8").splitlines():
        if ligne.startswith("```"):
            dans_code = not dans_code
        elif dans_code:
            continue
        elif ligne.startswith("### "):
            courant = ligne[4:].strip()
            sources[courant] = {"statut": None, "cite_dans": set()}
        elif courant and ligne.startswith("- Statut :"):
            sources[courant]["statut"] = ligne.split(":", 1)[1].strip()
        elif courant and ligne.startswith("- Cité dans :"):
            noms = ligne.split(":", 1)[1].split(",")
            sources[courant]["cite_dans"] = {n.strip() for n in noms if n.strip()}
    return sources


def _citations_longues(nom, texte):
    erreurs = []
    for a, b in GUILLEMETS.findall(texte):
        mots = len((a or b).split())
        if mots > MOTS_MAX:
            erreurs.append(f"{nom} : citation de {mots} mots, plus de {MOTS_MAX} mots")
    return erreurs


def _verifier_fiche(nom, texte):
    erreurs = []
    if not texte.startswith("# "):
        erreurs.append(f"{nom} : doit commencer par un titre « # »")
    m = ENTETE.search(texte)
    if not m or m.group(1).strip() not in NIVEAUX:
        erreurs.append(f"{nom} : ligne d’en-tête ou niveau de preuve invalide")
    titres = [_apostrophes(l[3:].strip()) for l in texte.splitlines() if l.startswith("## ")]
    attendus = [_apostrophes(s) for s in SECTIONS]
    if titres != attendus:
        manquantes = [s for s in SECTIONS if _apostrophes(s) not in titres]
        detail = f"manquantes : {', '.join(manquantes)}" if manquantes else "ordre incorrect"
        erreurs.append(f"{nom} : sections non conformes ({detail})")
    partie = re.split(r"^## À v[ée]rifier dans l['’]ouvrage\s*$", texte, flags=re.M)
    if len(partie) > 1:
        points = [l for l in partie[1].split("\n## ")[0].splitlines()
                  if re.match(r"\s*[-*] ", l)]
        if len(points) > POINTS_MAX:
            erreurs.append(f"{nom} : À vérifier dans l’ouvrage compte {len(points)}"
                           f" points, au plus {POINTS_MAX}")
    return erreurs


def verifier(dossier):
    dossier = Path(dossier)
    erreurs, cites = [], {}
    textes = {}
    for chemin in sorted((dossier / "approches").glob("*.md")):
        textes[chemin.stem] = chemin.read_text(encoding="utf-8")
        erreurs += _verifier_fiche(f"approches/{chemin.name}", textes[chemin.stem])
    synthese = dossier / "synthese.md"
    if synthese.is_file():
        textes["synthese"] = synthese.read_text(encoding="utf-8")
    for nom, texte in textes.items():
        for ident in citations(texte):
            cites.setdefault(ident, set()).add(nom)
        erreurs += _citations_longues(nom, texte)
    readme = dossier / "README.md"
    if readme.is_file():
        erreurs += _citations_longues("README.md", readme.read_text(encoding="utf-8"))
    chemin_sources = dossier / "sources.md"
    sources = lire_sources(chemin_sources) if chemin_sources.is_file() else {}
    for ident in sorted(set(cites) - set(sources)):
        erreurs.append(f"{ident} : cité dans {', '.join(sorted(cites[ident]))}"
                       " mais absent de sources.md")
    for ident, info in sorted(sources.items()):
        if ident not in cites:
            erreurs.append(f"sources.md : {ident} jamais citée")
        elif info["cite_dans"] != cites[ident]:
            erreurs.append(f"sources.md : {ident}, Cité dans attendu "
                           f"« {', '.join(sorted(cites[ident]))} »")
        if not info["statut"] or not info["statut"].startswith(STATUTS):
            erreurs.append(f"sources.md : {ident}, Statut absent ou invalide")
    return erreurs


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dossier", type=Path, nargs="?", default=DOSSIER)
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    resultat = verifier(args.dossier)
    if resultat:
        print("\n".join(resultat))
        sys.exit(1)
    nb_fiches = len(list((args.dossier / "approches").glob("*.md")))
    nb_sources = len(lire_sources(args.dossier / "sources.md"))
    print(f"OK : {nb_fiches} fiches, {nb_sources} sources")
