"""Fabrique app/cours.html : le cours détaillé, dont les chiffres et les schémas viennent du modèle livré.

Usage : python -m outils.extraire_cours [--relu]

Le texte est dans outils/cours-gabarit.html. Deux garde-fous l'empêchent de vieillir :
- tests/test_extraits.py échoue si la page ne correspond plus au modèle ou aux mesures ;
- il échoue aussi si le code expliqué, le modèle ou ses mesures ont changé. Relire alors le gabarit, le corriger, puis lancer
  --relu. La commande refuse un nouveau modèle dont les mesures sont restées celles de l'ancien.
"""
import gzip
import hashlib
import json
import math
import re
import statistics
import sys
from html import escape
from pathlib import Path

from entrainement.decision import AVEC_ABSENTS, ENRICHI, PRUDENCE
from entrainement.donnees import cibles, exemples
from entrainement.entrainer import ELAGAGE
from entrainement.inference import analyser, charger_modele, probabilites
from entrainement.pretraitement import radical, traits
from entrainement.validation_croisee import REGLAGES, plis
from outils.preparer_site import lire_js
from outils.score import MOYEN, NIVEAU, POIDS, SEUIL, SOUTENU, score, teinte

RACINE = Path(__file__).resolve().parent.parent
GABARIT = RACINE / "outils" / "cours-gabarit.html"
EMPREINTES = RACINE / "outils" / "cours-relu.json"
PAGE = RACINE / "app" / "cours.html"
BANC, REGLAGE = RACINE / "entrainement/banc.json", RACINE / "app/langue/reglage.js"  # le second modèle
# Le code que le cours raconte.
EXPLIQUE = ("entrainement/pretraitement.py", "entrainement/citations.py", "entrainement/entrainer.py",
            "entrainement/inference.py", "entrainement/donnees.py", "entrainement/validation_croisee.py",
            "entrainement/finaliser.py", "entrainement/indices.py", "entrainement/decision.py", "entrainement/lexiques.json", "outils/score.py")
CONTROLE = RACINE / "entrainement/mesure-livre.json"
A, B = "Tu arrives toujours en retard.", "Le bus arrive toujours en retard."
SORCIER = "Tu es un sorcier du clavier."
CHIEN, HOMME = "Le chien mord l'homme.", "L'homme mord le chien."
REGISTRE = "non_precise"
FAMILLES = {"m": "Mots", "s": "Radicaux", "p": "Paires de radicaux voisins", "w": "Suites de trois mots", "e": "Émojis, par classe",
            "r": "Destinataire", "t": "Signes : capitales, « !! », « ? »…"}
MATRICE = ("m:tu", "m:bus", "m:toujours", "p:tu_arriv", "p:en_retard", "s:arriv", "m:merci", "t:?")
CARTE = ("m:tu", "m:toujours", "m:jamais", "m:si", "m:merci", "m:espece", "t:maj", "t:?")
QUESTIONS = (("rouge", "Problème"), ("A2", "Insulte"), ("B3", "Général."), ("D1", "Menace"), ("C1", "Reproche"))
AJOUTS = ("complement", "ajout", "cible", "polie", "recours", "parlee", "vocabulaire", "classe", "diverse", "longue", "familiere", "compliment", "jugement", "saisie")


def empreinte(octets):
    return hashlib.sha256(octets.replace(b"\r", b"")).hexdigest()[:16]


def mesures(variante):
    vc = json.loads((RACINE / "entrainement" / "validation-croisee.json").read_text(encoding="utf-8"))["mesures"][variante]
    # La durée d'un calcul change à chaque fois, pas la mesure.
    return {n: {c: x for c, x in m.items() if c != "secondes"} for n, m in vc.items()}


def empreintes():
    modele = (RACINE / "app" / "modele-donnees.js").read_bytes()
    variante = re.search(rb'"version": ?"[^/"]+/([^/"]+)/', modele)[1].decode()
    return {**{f: empreinte((RACINE / f).read_bytes()) for f in EXPLIQUE}, "modele": empreinte(modele),
            "validation croisée": empreinte(json.dumps(mesures(variante), sort_keys=True).encode()), "contrôle": empreinte(CONTROLE.read_bytes())}


def verifier_mesures(avant, apres):
    """Un modèle qui change sans que ses mesures bougent : la page citerait celles de l'ancien."""
    figees = [m for m in ("validation croisée", "contrôle") if avant.get(m) == apres[m]]
    if avant.get("modele") not in (None, apres["modele"]) and figees:
        raise ValueError("le modèle a changé, mais pas : " + ", ".join(figees) + ". Refaire ces mesures d'abord.")


def entier(n):
    return f"{n:,}".replace(",", "\u00a0")


def nombre(x, d=2, signe=False):
    t = f"{abs(x):.{d}f}".replace(".", ",")
    return ("−" if x < 0 and float(f"{x:.{d}f}") else "+" if signe else "") + t


def pour_cent(x, d=0):
    return nombre(100 * x, d) + "\u00a0%"


def nommer(trait):
    genre, reste = trait[0], trait[2:]
    if genre in "mw":
        return "«\u00a0" + reste.replace("_", " ").replace("espece", "espèce") + "\u00a0»"
    if genre in "sp":
        return ("radical" if genre == "s" else "radicaux") + " «\u00a0" + reste.replace("_", " ") + "\u00a0»"
    return {"r:non_precise": "destinataire non précisé", "t:maj": "capitales", "t:?": "un «\u00a0?\u00a0»"}[trait]


class Modele:
    def __init__(self):
        self.m = charger_modele(RACINE / "app" / "modele-donnees.js")
        self.poids = {n: dict(t["poids"]) for n, t in self.m["tetes"].items()}
        self.seuil, self.raisons = (self.m["tetes"][n]["seuil"] for n in ("rouge", "A2"))

    def w(self, trait, tete="rouge"):
        i = self.m["traits"].get(trait)
        return 0.0 if i is None else self.poids[tete].get(i, 0.0)

    def mot(self, mot, tete="rouge"):
        """Le mot et son radical, ensemble."""
        return self.w("m:" + mot, tete) + self.w("s:" + radical(mot), tete)

    def p(self, texte, tete="rouge"):
        return probabilites(self.m, texte, REGISTRE)[tete]

    def analyse(self, texte):
        return analyser(self.m, texte, REGISTRE)


# --- Schémas. Largeur 360 : lisibles sur un téléphone sans zoom. ---

def svg(nom, hauteur, titre, description, corps):
    return (f'<svg viewBox="-2 0 364 {hauteur}" role="img" aria-labelledby="{nom}-t {nom}-d"><title id="{nom}-t">{escape(titre)}</title>'
            f'<desc id="{nom}-d">{escape(description)}</desc>{corps}</svg>')


def texte(x, y, contenu, classe="", ancre="middle"):
    c = f' class="{classe}"' if classe else ""
    return f'<text{c} x="{x}" y="{y}" text-anchor="{ancre}">{escape(contenu, quote=False)}</text>'


def boite(x, y, l, h, classe, lignes, classe_texte=""):
    debut = y + h / 2 + 5 - 9 * (len(lignes) - 1)
    return (f'<rect class="{classe}" x="{x}" y="{y}" width="{l}" height="{h}" rx="12"/>'
            + "".join(texte(x + l / 2, debut + 18 * i, t, classe_texte) for i, t in enumerate(lignes)))


def fig_chaine(mo):
    d, k = entier(len(mo.m["traits"])), len(mo.m["tetes"])
    etapes = [("boite", ["la phrase, du texte"], ""), ("question", [f"x : {d} cases", "à 0 ou à 1"], ""),
              ("question", [f"z : {k} totaux", "z = Wx + b"], ""), ("question", [f"p : {k} probabilités", "p = σ(z)"], ""),
              ("resultat", ["une couleur, un nom, un conseil"], "sur")]
    liens = ["nettoyer, découper", "multiplier, additionner", "ramener entre 0 et 1", "appliquer des règles"]
    corps, y = "", 4
    for i, (classe, lignes, ct) in enumerate(etapes):
        h = 44 if len(lignes) == 1 else 58
        corps += boite(60, y, 240, h, classe, lignes, ct)
        y += h
        if i < len(liens):
            corps += f'<path class="fil" d="M180 {y + 2}v32"/>' + texte(192, y + 23, liens[i], "rang", "start")
            y += 36
    return svg("chaine", y + 4, "La chaîne de calcul",
               f"Le texte devient {d} cases à 0 ou 1, puis {k} totaux, puis {k} probabilités, puis une couleur et un conseil.", corps)


def fig_matrice(mo):
    ta, tb = set(traits(A, REGISTRE)), set(traits(B, REGISTRE))
    corps = texte(222, 16, "Tu arrives…", "rang") + texte(314, 16, "Le bus arrive…", "rang")
    for i, t in enumerate(MATRICE):
        y = 28 + 36 * i
        corps += texte(0, y + 21, nommer(t), "", "start")
        for x, presents in ((190, ta), (282, tb)):
            un = t in presents
            corps += f'<rect class="{"un" if un else "zero"}" x="{x}" y="{y}" width="64" height="32" rx="6"/>'
            corps += texte(x + 32, y + 21, "1" if un else "0", "inverse" if un else "rang")
    y = 28 + 36 * len(MATRICE)
    corps += texte(0, y + 18, f"… et {entier(len(mo.m['traits']) - len(MATRICE))} autres lignes, presque toutes à 0", "rang", "start")
    return svg("matrice", y + 28, "Deux phrases, deux colonnes de 0 et de 1",
               "Les deux phrases partagent « toujours », « en retard » et le radical « arriv ». Seule la première contient « tu ».", corps)


def fig_sigmoide(mo):
    def px(z):
        return 180 + z * 28

    def py(p):
        return 210 - 180 * p

    courbe = " ".join(f"{px(z / 4):.1f},{py(1 / (1 + math.exp(-z / 4))):.1f}" for z in range(-24, 25))
    corps = f'<path class="axe" d="M12 210H348M180 210V24"/><path class="fil pointille" d="M12 {py(mo.seuil):.1f}H348"/>'
    corps += texte(12, f"{py(mo.seuil) - 6:.1f}", "seuil : " + nombre(mo.seuil, 3), "rang", "start") + f'<polyline class="courbe" points="{courbe}"/>'
    for z in (-6, -3, 0, 3, 6):
        corps += texte(px(z), 229, nombre(z, 0) if z else "0", "rang")
    corps += texte(186, 34, "p = 1", "rang", "start") + texte(348, 248, "total z", "rang", "end")
    for phrase, nom, dx, dy, ancre in ((A, "« Tu arrives… »", 10, 18, "start"), (B, "« Le bus arrive… »", -10, -1, "end")):
        p = mo.p(phrase)
        z = math.log(p / (1 - p))
        corps += f'<circle class="{"point-oui" if p >= mo.seuil else "point-non"}" cx="{px(z):.1f}" cy="{py(p):.1f}" r="6"/>'
        corps += texte(f"{px(z) + dx:.1f}", f"{py(p) + dy:.1f}", nom, "", ancre)
    return svg("sigmoide", 256, "La fonction logistique",
               f"Courbe en S. La première phrase tombe à {pour_cent(mo.p(A))}, au-dessus du seuil ; la seconde à {pour_cent(mo.p(B))}, en dessous.", corps)


def fig_reseau(mo):
    entrees = ["« tu »", "« toujours »", "« arriv- »", "…", f"n° {entier(len(mo.m['traits']))}"]
    sorties = ["Problème ?", "Insulte ?", "Menace ?", "…", f"n° {len(mo.m['tetes'])}"]
    ye, ys = [46 + 48 * i for i in range(5)], [46 + 48 * i for i in range(5)]
    corps = '<g class="reseau">' + "".join(
        f'<path d="M118 {a}L242 {b}"/>' for i, a in enumerate(ye) if i != 3 for j, b in enumerate(ys) if j != 3) + "</g>"
    corps += texte(58, 14, "indices x", "rang") + texte(302, 14, "réponses p", "rang")
    for x, ys_, noms in ((0, ye, entrees), (242, ys, sorties)):
        for y, n in zip(ys_, noms):
            corps += texte(x + 59, y + 5, n) if n == "…" else boite(x, y - 17, 118, 34, "indice" if not x else "question", [n])
    corps += texte(180, 268, "un trait = un poids", "rang")
    return svg("reseau", 276, "Le modèle vu comme un réseau à une seule couche",
               "Chaque indice, à gauche, est relié directement à chaque question, à droite. Il n'y a aucune couche entre les deux.", corps)


def fig_carte(mo):
    corps = ""
    for j, (_, nom) in enumerate(QUESTIONS):
        corps += texte(121 + 53 * j, 14 if j % 2 == 0 else 30, nom, "rang petit")
    for i, t in enumerate(CARTE):
        y = 38 + 36 * i
        corps += texte(0, y + 21, nommer(t), "", "start")
        for j, (q, _) in enumerate(QUESTIONS):
            w = mo.w(t, q)
            force = min(1, abs(w) / 1.2)
            corps += f'<rect class="zero" x="{96 + 53 * j}" y="{y}" width="50" height="32" rx="5"/>'
            corps += f'<rect class="{"case-plus" if w > 0 else "case-moins"}" fill-opacity="{0.55 * force:.2f}" x="{96 + 53 * j}" y="{y}" width="50" height="32" rx="5"/>'
            corps += texte(121 + 53 * j, y + 21, nombre(w, 2, True), "chiffre")
    return svg("carte", 38 + 36 * len(CARTE), "Un extrait de la matrice des poids",
               "Huit indices en lignes, cinq questions en colonnes. " + " ; ".join(
                   f"{nommer(t)} : " + ", ".join(f"{n} {nombre(mo.w(t, q), 2, True)}" for q, n in QUESTIONS) for t in CARTE), corps)


def fig_perte():
    def px(p):
        return 40 + 300 * p

    def py(v):
        return 190 - 40 * v

    def courbe(f):
        return " ".join(f"{px(i / 50):.1f},{py(f(i / 50)):.1f}" for i in range(1, 50) if f(i / 50) <= 4)

    corps = '<path class="axe" d="M40 190H346M40 190V24"/>'
    corps += f'<polyline class="courbe oui" points="{courbe(lambda p: -math.log(p))}"/><polyline class="courbe non" points="{courbe(lambda p: -math.log(1 - p))}"/>'
    corps += texte(68, 44, "la réponse était « oui »", "", "start") + texte(300, 68, "la réponse était « non »", "", "end")
    for p in (0, .5, 1):
        corps += texte(px(p), 208, nombre(p, 1) if p == .5 else str(p), "rang")
    corps += texte(346, 228, "probabilité donnée p", "rang", "end") + texte(48, 14, "erreur", "rang", "end")
    return svg("perte", 236, "Le coût d'une erreur",
               "Si la réponse était oui, le coût monte quand p approche de 0. Si elle était non, il monte quand p approche de 1.", corps)


def fig_regles(mo):
    s, r = nombre(mo.seuil, 3), nombre(mo.raisons, 2)
    corps = boite(60, 4, 240, 44, "boite", ["48 probabilités"])
    corps += '<path class="fil" d="M180 50v28"/>' + boite(40, 80, 280, 44, "question", [f"« Problème ? » atteint {s} ?"])
    corps += '<path class="fil" d="M90 126v44M270 126v44"/>' + texte(80, 152, "non", "", "end") + texte(280, 152, "oui", "", "start")
    corps += boite(0, 172, 172, 76, "boite", ["Aucun reproche.", "Une demande effacée", "reste signalée."])
    corps += boite(188, 172, 172, 76, "question", ["Garder les critères", f"qui atteignent {r}", "(familles : 0,5)"])
    corps += '<path class="fil" d="M274 250v28"/>' + boite(188, 280, 172, 58, "question", ["Capitales, « !! » ?", "Ajouter H1"])
    corps += '<path class="fil" d="M274 340v28"/>' + boite(188, 370, 172, 44, "resultat", ["Score, puis couleur"], "sur")
    return svg("regles", 420, "Des probabilités à la couleur",
               f"Si la question « problème » n'atteint pas {s}, aucun reproche n'est affiché. Sinon, on garde les critères qui atteignent {r} et les familles qui atteignent 0,5, on ajoute H1 en cas de capitales ou de ponctuation répétée, puis on calcule le score.", corps)


def fig_plis():
    corps = ""
    for i in range(5):
        y = 26 + 36 * i
        corps += texte(0, y + 20, f"Tour {i + 1}", "rang", "start")
        for j in range(5):
            juge = i == j
            corps += f'<rect class="{"evalue" if juge else "appris"}" x="{62 + 60 * j}" y="{y}" width="56" height="30" rx="6"/>'
            corps += texte(90 + 60 * j, y + 20, "mesure" if juge else "apprend", "inverse" if juge else "rang petit")
    corps += texte(210, 14, "les messages, en cinq paquets", "rang")
    return svg("plis", 208, "La validation croisée",
               "Cinq tours. À chaque tour, le modèle apprend sur quatre paquets de messages et il est mesuré sur le cinquième.", corps)


# --- Chiffres et tableaux ---

def tableau(tete, lignes, nombres=()):
    th = "".join(f'<th scope="col">{x}</th>' for x in tete)
    tr = "".join("<tr>" + "".join(f'<td class="nombre">{x}</td>' if i in nombres else f"<td>{x}</td>" for i, x in enumerate(l)) + "</tr>" for l in lignes)
    return f'<div class="tableau"><table><thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table></div>'


def verifier(affirmations):
    """Le gabarit raconte ces faits en toutes lettres : s'ils changent, il faut le réécrire."""
    faux = [t for t, vrai in affirmations.items() if not vrai]
    if faux:
        raise ValueError("le cours affirme des choses devenues fausses, corriger outils/cours-gabarit.html : " + " ; ".join(faux))


def valeurs():
    mo = Modele()
    m = mo.m
    livre = json.loads((RACINE / "entrainement" / "livre.json").read_text(encoding="utf-8"))
    if livre["modele"] != empreinte((RACINE / "app" / "modele-donnees.js").read_bytes()):
        raise ValueError("entrainement/livre.json ne décrit pas le modèle livré : relancer entrainement.finaliser")
    variante = m["version"].split("/")[1]
    vc = mesures(variante)
    controle = json.loads(CONTROLE.read_text(encoding="utf-8"))
    toutes = exemples(RACINE / "donnees/v1/base.jsonl")
    base = [e for e in toutes if e["split"] != "test"]
    a_probleme = sum("rouge" in cibles(e) for e in base)
    ra, rb = mo.analyse(A), mo.analyse(B)
    nb_poids = sum(len(t["poids"]) for t in m["tetes"].values())
    cases = len(m["traits"]) * len(m["tetes"])
    genres = {g: sum(t[0] == g for t in m["traits"]) for g in FAMILLES}

    # Le calcul complet de la première phrase.
    actifs = sorted(((t, mo.w(t)) for t in traits(A, REGISTRE) if t in m["traits"]), key=lambda x: -abs(x[1]))
    connus, inconnus = len(actifs), len(traits(A, REGISTRE)) - len(actifs)
    biais = m["tetes"]["rouge"]["biais"]
    grands, autres = actifs[:8], sum(w for _, w in actifs[8:])
    total = biais + sum(w for _, w in actifs)
    calcul = [("départ, le biais <i>b</i>", nombre(biais, 2, True)), *((nommer(t), nombre(w, 2, True)) for t, w in grands),
              (f"les {connus - 8} autres indices", nombre(autres, 2, True)), ("<strong>total <i>z</i></strong>", f"<strong>{nombre(total, 2, True)}</strong>")]

    def moyenne(cle):
        return statistics.mean(x[cle] for x in vc.values())

    # Toutes les phrases à ne pas colorer, pas seulement celles des messages sans problème.
    a_tort = []
    for i, (_, evalues) in enumerate(plis({e["message"] for e in base})):
        juges = ["rouge" in cibles(e) for e in base if e["message"] in evalues]
        trouvees = vc[str(i)]["rouge_rappel"] * sum(juges)
        a_tort.append(trouvees * (1 / vc[str(i)]["rouge_precision"] - 1) / (len(juges) - sum(juges)))
    effectifs = {c: sum(c in e["criteres"] for e in base) for c in m["libelles"] if len(c) == 2}

    s = livre["sources"]
    ajout = {c: sum(s[n][c] for n in AJOUTS) for c in ("phrases", "poids")}
    tous = {c: sum(x[c] for x in s.values()) for c in ("phrases", "poids")}
    sources = [("Messages fictifs, annotés phrase par phrase", s["base"]), ("Variantes écrites pour les critères rares", s["variante"]),
               ("Phrases écrites pour corriger des erreurs", ajout), ("Corpus de 2021, non publié", s["historique"]), ("<strong>Total</strong>", tous)]
    parcourus = {}
    for code in sorted(c for c in m["libelles"] if len(c) == 2 and c[0] != "P"):
        f1 = [x["tetes"][code]["f1"] for x in vc.values() if x["tetes"].get(code, {}).get("positifs")]
        parcourus[code] = statistics.mean(f1)
    ordre = sorted(parcourus, key=parcourus.get, reverse=True)
    assez = [c for c in ordre if effectifs[c] >= 30]
    (colorees, total_b), nommees = controle["reperees"], controle["nommees"][0]
    exemple = {"A2": 2, "B3": 1}
    p_chien, p_homme, p_sorcier = mo.p(CHIEN), mo.p(HOMME), mo.p(SORCIER)
    prenom = mo.mot("<prenom>")
    paires = {t: mo.w(t) for t in sorted(set(traits(CHIEN, REGISTRE)) ^ set(traits(HOMME, REGISTRE)))}
    radicaux_a, mots_a = (sum(w for t, w in actifs if t[0] == g) for g in "sm")
    schema = {("m:tu", "rouge"): 1, ("m:tu", "B3"): 1, ("m:tu", "D1"): 1, ("p:tu_arriv", "rouge"): -1, ("p:tu_arriv", "B3"): -1, ("p:tu_arriv", "D1"): -1,
              ("m:toujours", "rouge"): 1, ("m:toujours", "B3"): 1, ("m:toujours", "D1"): -1, ("s:arriv", "rouge"): 1, ("s:arriv", "B3"): 1, ("s:arriv", "D1"): -1}

    verifier({
        "la première phrase est colorée en clair, avec le seul critère B3": (ra["teinte"], list(ra["criteres"])) == ("clair", ["B3"]),
        "la seconde n'est pas colorée": rb["teinte"] == "aucune",
        "« Tu es un sorcier du clavier. » est colorée": p_sorcier >= mo.seuil,
        "le chien et l'homme ont la même probabilité": abs(p_chien - p_homme) < 1e-9 and set(traits(CHIEN, REGISTRE)) != set(traits(HOMME, REGISTRE)),
        "« tu » pousse vers oui": mo.w("m:tu") > 0,
        "« toujours » compte quatre fois moins pour le problème que pour la généralisation": 0 < 4 * mo.mot("toujours") < mo.mot("toujours", "B3"),
        "« ? » écarte la menace": mo.w("t:?", "D1") < -0.4,
        "« si » pousse vers la menace": mo.w("m:si", "D1") > 0.2,
        "un prénom rassure nettement": prenom < -1,
        "les paires et suites du chien et de l'homme n'ont pas de poids": not any(paires.values()),
        "les mots et les radicaux de l'exemple poussent vers oui": min(radicaux_a, mots_a) > 0,
        "le corpus de 2021 pèse la moitié des messages fictifs": abs(livre["sources"]["historique"]["poids"] / livre["sources"]["base"]["poids"] - 0.5) < 0.01,
        "« Tu es un sorcier du clavier. » passe pour un jugement sur la personne": list(mo.analyse(SORCIER)["criteres"]) == ["A1"],
        "une liste d'injures et une liste d'éloges accompagnent le modèle": bool(m.get("injures")) and bool(m.get("eloges")),
        "la liste d'éloges lève l'alerte sur « Tu es un puits de science. »": mo.p("Tu es un puits de science.") >= mo.seuil and mo.analyse("Tu es un puits de science.")["teinte"] == "aucune",
        "les traits du schéma de L'essentiel ont le bon signe": all(mo.w(t, q) * s > 0 for (t, q), s in schema.items()),
        "le seuil du problème et celui des critères sont calibrés, les autres valent 0,5": mo.seuil == livre["calibrage"]["seuil"] != 0.5 and mo.raisons == livre["calibrage"]["seuil_des_raisons"] < 0.5
            and all(t["seuil"] == (mo.raisons if n in parcourus and n != "H1" else 0.5) for n, t in m["tetes"].items() if n != "rouge" and not n.startswith("G")),
        "48 questions : 1, 8, 32 et 7": (len(m["tetes"]), len(parcourus)) == (48, 32),
        "les phrases ajoutées disent aussi non": variante in (*AVEC_ABSENTS, ENRICHI),
        "25 mesures": len(vc) == 25,
        "le contrôle est celui du modèle livré": controle["modele"] == livre["modele"],
    })
    banc = json.loads(BANC.read_text(encoding="utf-8"))
    melange, (rapide, deux) = lire_js(REGLAGE)["melange"], (banc["qualite"][n] for n in ("rapide", "deux-vitesses"))
    part = lambda n, sur: pour_cent(n / sur)
    court = lambda x, k: part(x["contrôle 11"][k]["colorees"], x["contrôle 11"][k]["total"])
    varie = lambda x, k: part(x["reference, non_precise"][k], x["reference, non_precise"]["problemes"])
    comparer = [("Messages courts sans problème, colorés à tort", *(court(x, "innocent") for x in (rapide, deux))),
                ("Messages courts désagréables, repérés", *(court(x, "desagreable") for x in (rapide, deux))),
                ("Phrases variées sans problème, colorées à tort", *(part(*x["reference, non_precise"]["anodines"]) for x in (rapide, deux))),
                ("Phrases variées à problème, repérées", *(varie(x, "reperees") for x in (rapide, deux))),
                ("Phrases variées à problème, bien nommées", *(varie(x, "nommees") for x in (rapide, deux)))]
    poids_ko = sum(len(gzip.compress((RACINE / "app" / f).read_bytes(), 9)) for f in ("modele-donnees.js", "lexiques.js")) / 1024
    f1_simple = lambda p, r: 2 * p * r / (p + r)
    v = {
        "version": escape(m["version"]), "indices": entier(len(m["traits"])), "poids": entier(nb_poids),
        "cases": entier(cases), "densite": pour_cent(nb_poids / cases), "min_df": REGLAGES["min_df"],
        "tableau_indices": tableau(("Sorte d'indice", "Combien", "Dans la phrase"), [
            (FAMILLES[g], entier(genres[g]), entier(sum(t[0] == g for t, _ in actifs))) for g in sorted(genres, key=lambda g: -genres[g])], (1, 2)),
        "connus": connus, "inconnus": f"{inconnus} indice inconnu" if inconnus == 1 else f"{inconnus} indices inconnus", "calcul": tableau(("Indice", "Poids"), calcul, (1,)),
        "z": nombre(total, 2), "p_a": pour_cent(mo.p(A)), "p_b": pour_cent(mo.p(B)), "p_a_dec": nombre(mo.p(A), 2),
        "w_tu": nombre(mo.w("m:tu"), 2), "cote_tu": nombre(math.exp(mo.w("m:tu")), 1),
        "mot_tu": nombre(mo.mot("tu"), 2), "cote_mot_tu": nombre(math.exp(mo.mot("tu")), 1), "radicaux_a": nombre(radicaux_a, 1), "nb_paires": entier(genres["p"]), "nb_triples": entier(genres["w"]), "seuil_raisons": nombre(mo.raisons, 2), "mots_a": nombre(mots_a, 1),
        "w_toujours": nombre(mo.mot("toujours"), 2, True), "w_toujours_b3": nombre(mo.mot("toujours", "B3"), 2, True),
        "p_b3": pour_cent(mo.p(A, "B3")), "score_a": nombre(ra["score"], 2),
        "sources": tableau(("Source", "Phrases", "Poids total"), [(n, entier(x["phrases"]), entier(round(x["poids"]))) for n, x in sources], (1, 2)),
        "phrases": entier(tous["phrases"]), "a2_oui": entier(livre["reponses"]["A2"]["oui"]), "a2_connues": entier(livre["reponses"]["A2"]["connues"]),
        "alpha": nombre(1 / PRUDENCE, 0), "C": nombre(PRUDENCE, 0), "elagage": nombre(ELAGAGE, 2),
        "f1_1": nombre(NIVEAU[1], 2), "f1_2": nombre(NIVEAU[2], 2), "seuil": nombre(SEUIL, 2), "moyen": nombre(MOYEN, 2), "soutenu": nombre(SOUTENU, 2),
        "w_b3": nombre(POIDS["B3"], 1), "w_a2": nombre(POIDS["A2"], 0),
        "ex_score": nombre(score(exemple), 2), "ex_teinte": teinte(score(exemple)),
        "ex_a": nombre(1 - POIDS["A2"] * NIVEAU[2], 2), "ex_b": nombre(1 - POIDS["B3"] * NIVEAU[1], 2),
        "rappel": pour_cent(moyenne("rouge_rappel")), "precision": pour_cent(moyenne("rouge_precision")), "f1": nombre(moyenne("rouge_f1"), 2),
        "alertes": pour_cent(moyenne("fausses_alertes")), "a_tort": pour_cent(statistics.mean(a_tort)),
        "rappel_min": pour_cent(min(x["rouge_rappel"] for x in vc.values())), "rappel_max": pour_cent(max(x["rouge_rappel"] for x in vc.values())),
        "part_anodines": pour_cent(1 - a_probleme / len(base)),
        "phrases_base": entier(len(base)), "messages": len({e["message"] for e in base}), "geles": len({e["message"] for e in toutes if e["split"] == "test"}),
        "colorees": entier(colorees), "nommees": entier(nommees), "blessantes": entier(total_b), "seuil_rouge": nombre(mo.seuil, 3), "seuil_defaut": nombre(m["tetes"]["rouge"]["seuil_non_precise"], 2),
        "colorees_defaut": entier(controle["sans_destinataire"]["reperees"][0]), "a_tort_defaut": entier(sum(controle["sans_destinataire"]["anodines_colorees"][:1])), "anodines": entier(controle["anodines_colorees"][1]), "plafond": pour_cent(livre["calibrage"]["plafond"], 1), "nommees_pc": pour_cent(nommees / total_b),
        "voisines_colorees": controle["voisines"][0], "voisines": controle["voisines"][1], "ordinaires_colorees": controle["ordinaires"][0], "ordinaires": controle["ordinaires"][1],
        "affiches_justes": pour_cent(controle["affiches"][0] / controle["affiches"][1]),
        "meilleurs": ", ".join(f"{m['libelles'][c].split(' (')[0].split(',')[0].lower()} ({nombre(parcourus[c], 2)})" for c in assez[:3]),
        "pires": ", ".join(f"{m['libelles'][c].split(' (')[0].split(',')[0].lower()} ({nombre(parcourus[c], 2)})" for c in assez[-3:]),
        "tableau_f1": tableau(("Critère", "Phrases", "F1"), [(f"{c} · {escape(m['libelles'][c], quote=False)}", effectifs[c], nombre(parcourus[c], 2)) for c in ordre], (1, 2)),
        "p_sorcier": pour_cent(p_sorcier), "p_chien": pour_cent(p_chien), "w_prenom": nombre(prenom, 2, True),
        "ex_rappel": pour_cent(47 / 60), "ex_precision": pour_cent(47 / 62), "ex_f1": nombre(f1_simple(47 / 62, 47 / 60), 2), "ex_alertes": pour_cent(15 / 140),
        "ko": entier(round(poids_ko)),
        "l_morceaux": entier(32768),
        "l_phrases": entier(tous["phrases"] + 967), "l_part": nombre(melange["part"], 1), "l_exemple": pour_cent(1 / (1 + math.exp(3 - melange["part"]))),
        "l_seuil": nombre(melange["seuil_non_precise"], 2), "l_raisons": nombre(melange["raisons"], 2),
        "l_tableau": tableau(("Mesuré sur", "Rapide seul", "Les deux"), comparer, (1, 2)),
        "l_mo": entier(round(banc["vitesse"]["modes"]["deux-vitesses"]["mo"])), "l_mo_sac": nombre(banc["vitesse"]["modes"]["rapide"]["mo"], 1),
        "l_ms": entier(round(banc["vitesse"]["modes"]["deux-vitesses"]["ms"])),
        "fig_chaine": fig_chaine(mo), "fig_matrice": fig_matrice(mo), "fig_sigmoide": fig_sigmoide(mo), "fig_reseau": fig_reseau(mo),
        "fig_carte": fig_carte(mo), "fig_perte": fig_perte(), "fig_regles": fig_regles(mo), "fig_plis": fig_plis(),
    }
    return {k: str(x) for k, x in v.items()}


def page():
    html, v = GABARIT.read_text(encoding="utf-8"), valeurs()
    demandes = set(re.findall(r"\{\{(\w+)\}\}", html))
    if demandes != set(v):
        raise ValueError(f"repères sans valeur : {sorted(demandes - set(v))} ; valeurs inutilisées : {sorted(set(v) - demandes)}")
    html = re.sub(r"\{\{(\w+)\}\}", lambda r: v[r[1]], html)
    return re.sub(r"(?<=«) | (?=[»:;?!](?:[\s<]|$))", "\u00a0", html)


if __name__ == "__main__":
    if "--relu" in sys.argv[1:]:
        verifier_mesures(json.loads(EMPREINTES.read_text(encoding="utf-8")) if EMPREINTES.exists() else {}, empreintes())
    PAGE.write_text(page(), encoding="utf-8", newline="\n")
    if "--relu" in sys.argv[1:]:
        EMPREINTES.write_text(json.dumps(empreintes(), indent=1) + "\n", encoding="utf-8", newline="\n")
