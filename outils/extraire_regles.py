"""Tire de docs/taxonomie.md la page publique des règles d'annotation.

Les renvois aux sources, aux décisions internes et à l'historique sont retirés.
Usage : python -m outils.extraire_regles
"""
import re
from html import escape
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
TAXONOMIE = RACINE / "docs" / "taxonomie.md"
GABARIT = RACINE / "outils" / "regles-gabarit.html"
RE_FAMILLE = re.compile(r"^### ([A-H])\. (.+?)$(.*?)(?=^#{2,3} |\Z)", re.M | re.S)
RE_FICHE = re.compile(r"^#### ([A-HP][0-9]) — (.+?)$(.*?)(?=^#{2,4} |\Z)", re.M | re.S)
RE_CHAMP = re.compile(r"^- \*\*([^*]+?)\.?\*\*\.?[ ]?(.*?)(?=^- \*\*|\Z)", re.M | re.S)
RUBRIQUES = [("Inclut", "Ce qui en fait partie"), ("Règle", "Règle"), ("Cas", "Cas"), ("N'inclut pas", "Ce qui n'en fait pas partie"), ("Gravité", "Gravité"), ("Gravité (netteté)", "Netteté"),
             ("Exemples", "Exemples"), ("Contre-exemples", "Contre-exemples")]
# Preuves, historique et réglages de l'outil : utiles au projet, pas pour annoter.
ECARTEES = {"Définition", "Indices en français", "Appui et preuve", "Historique", "Conseil générique", "Effet sur le score",
            "Étude détaillée"}


def nettoyer(texte):
    t = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", texte)                       # liens vers le dépôt
    t = re.sub(r" ?\[[A-Z][^\]]*\b(?:\d{4}|SD)[^\]]*\]", "", t)                # sources
    t = re.sub(r" ?\((?:proposition, )?(?:voir )?(?:la |les )?décisions?(?: \d+(?:,| et| à)?)+\)", "", t)
    t = re.sub(r",? ?\(?conformément à la décision \d+\)?", "", t)
    t = re.sub(r" ?[;,:] décision \d+\)", ")", t)
    return t


def en_ligne(texte):
    t = escape(texte.strip(), quote=False)
    t = re.sub(r"(?<=«) | (?=[»:;?!])", "\u00a0", t)
    t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"`(.+?)`", r"<code>\1</code>", t)
    t = re.sub(r"\brègle (\d+)\b", lambda m: f'<a href="#r{m[1]}">{m[0]}</a>' if 1 <= int(m[1]) <= 20 else m[0], t)
    return re.sub(r"\b([A-H][1-5]|P[1-7])\b", r'<a href="#\1">\1</a>', t)


def tableau(lignes):
    cellules = [[c.strip() for c in x.strip().strip("|").split("|")] for x in lignes]
    tete = "".join(f'<th scope="col">{en_ligne(c)}</th>' for c in cellules[0])
    corps = "".join("<tr>" + "".join(f"<td>{en_ligne(c)}</td>" for c in x) + "</tr>" for x in cellules[2:])
    return f'<div class="tableau"><table><thead><tr>{tete}</tr></thead><tbody>{corps}</tbody></table></div>'


def blocs(texte):
    """Le peu de Markdown qu'emploie la taxonomie : paragraphes, listes d'un niveau et tableaux."""
    sortie, lignes, i = [], [x for x in texte.strip("\n").split("\n")], 0
    while i < len(lignes):
        x, genre = lignes[i].strip(), None
        if x.startswith("|"):
            genre = "|"
        elif re.match(r"(?:- |\d+\. )", x):
            genre = "-"
        if not x or x.startswith(">"):
            i += 1
        elif genre == "|":
            fin = i
            while fin < len(lignes) and lignes[fin].strip().startswith("|"):
                fin += 1
            sortie.append(tableau(lignes[i:fin]))
            i = fin
        elif genre == "-":
            balise, puces = "ul" if x.startswith("- ") else "ol", []
            while i < len(lignes) and (m := re.match(r"\s*(?:- |\d+\. )(.*)", lignes[i])):
                puces.append(f"<li>{en_ligne(m[1])}</li>")
                i += 1
            sortie.append(f"<{balise}>{''.join(puces)}</{balise}>")
        else:
            sortie.append(f"<p>{en_ligne(x)}</p>")
            i += 1
    return "".join(sortie)


def sans_renvoi_a_soi(html, code):
    return html.replace(f'<a href="#{code}">{code}</a>', code)


def fiche(code, titre, corps):
    champs = {n.strip(): v for n, v in RE_CHAMP.findall(corps)}
    inconnues = set(champs) - ECARTEES - {n for n, _ in RUBRIQUES}
    if inconnues:
        raise ValueError(f"rubriques ni affichées ni écartées en {code} : {sorted(inconnues)}")
    parties = [f'<details class="critere" id="{code}"><summary><b>{code}</b> {escape(titre.strip(), quote=False)}</summary>',
               f"<p>{en_ligne(champs['Définition'])}</p>"]
    if code in ("A2", "H2"):
        parties.append('<p class="note">Cette fiche cite de vraies grossièretés, pour régler la gravité.</p>')
    for nom, affiche in RUBRIQUES:
        if champs.get(nom, "").strip():
            parties.append(f"<h4>{affiche}</h4>{blocs(champs[nom])}")
    return sans_renvoi_a_soi("".join(parties), code) + "</details>"


def section(texte, titre):
    m = re.search(rf"^### {re.escape(titre)}$(.*?)(?=^#{{2,3}} |\Z)", texte, re.M | re.S)
    if not m:
        raise ValueError(f"section absente : {titre}")
    return m[1]


def regles(texte):
    trouvees = re.findall(r"^(\d+)\. (.*?)(?=^\d+\. |\Z)", section(texte, "Règles générales d'annotation"), re.M | re.S)
    if [int(n) for n, _ in trouvees] != list(range(1, 21)):
        raise ValueError("les vingt règles ne se suivent pas")
    return "".join(f'<li id="r{n}">{blocs(corps)}</li>' for n, corps in trouvees)


def page():
    texte = nettoyer(TAXONOMIE.read_text(encoding="utf-8"))
    criteres = []
    for f, titre, corps in RE_FAMILLE.findall(texte):
        fiches = "".join(fiche(*x) for x in RE_FICHE.findall(texte) if x[0][0] == f)
        criteres.append(f'<section class="famille"><h3>{f}. {escape(titre, quote=False)}</h3>{fiches}</section>')
    atouts = "".join(fiche(*x) for x in RE_FICHE.findall(texte) if x[0][0] == "P")
    html = GABARIT.read_text(encoding="utf-8")
    for nom, contenu in {"REGLES": regles(texte), "CRITERES": "\n".join(criteres), "ATOUTS": atouts,
                         "REGISTRES": blocs(section(texte, "Annotation par registre")),
                         "GRAVITE": blocs(section(texte, "Échelle générale de gravité"))}.items():
        if html.count(f"<!--{nom}-->") != 1:
            raise ValueError(f"repère absent du gabarit : {nom}")
        html = html.replace(f"<!--{nom}-->", contenu)
    return html


if __name__ == "__main__":
    (RACINE / "app" / "regles.html").write_text(page(), encoding="utf-8", newline="\n")
