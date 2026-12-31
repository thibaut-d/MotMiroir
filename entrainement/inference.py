"""Inférence de référence, en Python standard.

app/modele.js reproduit exactement ces fonctions ; le test de parité le vérifie.
"""
import json
import math
import re
from itertools import accumulate
from pathlib import Path

from entrainement.citations import sans_citations
from entrainement.eloges import elogieuse
from entrainement.injures import reperer
from entrainement.pretraitement import BLANCS, ESPACES, traits
from outils.score import SEUIL, score, teinte

_FIN = re.compile(f"(?<=[.!?…])[{ESPACES}]+(?=[A-ZÀ-ÖØ-Þ\"«])")
_ABREV = re.compile(f"(?:^|[{ESPACES}])(?:M|Mme|Mlle|Dr|Pr|St|[A-Z])\\.$")
_CRITERE = re.compile(r"^[A-H][0-9]$")
_ATOUT = re.compile(r"^P[0-9]$")
_LETTRE_OU_CHIFFRE = re.compile(r"[0-9A-Za-zÀ-ÖØ-öø-ÿ]")
# H1 est défini par la graphie (taxonomie) : les traits typographiques l'ajoutent
# à une phrase déjà jugée problématique (tête rouge ou critère A à F). Seuls, ils
# ne suffisent pas : l'enthousiasme, les noms et les sigles en capitales ne sont
# pas H1.
TRAITS_H1 = ("t:!!", "t:?!", "t:??", "t:etire", "t:maj")


def charger_modele(chemin):
    texte = Path(chemin).read_text(encoding="utf-8").strip()
    if texte.startswith("window."):
        texte = texte.split("=", 1)[1].strip().rstrip(";")
    return deployer(json.loads(texte))


def deployer(modele):
    """Inverse de entrainer.compacter ; un modèle déjà déployé est rendu tel quel."""
    if isinstance(modele["traits"], dict):
        return modele
    tetes = {nom: {**{c: v for c, v in t.items() if c not in ("indices", "valeurs")},
                   "poids": [[i, v / 1000] for i, v in zip(accumulate(t["indices"]), t["valeurs"])]}
             for nom, t in modele["tetes"].items()}
    return {**modele, "traits": {nom: i for i, nom in enumerate(modele["traits"])}, "tetes": tetes}


def decouper(texte):
    """Phrases d'un texte : fins de phrase suivies d'une majuscule, ou retours à la ligne."""
    phrases = []
    for ligne in texte.split("\n"):
        morceaux = []
        for m in _FIN.split(ligne.strip(BLANCS)):
            if morceaux and _ABREV.search(morceaux[-1]):
                morceaux[-1] += " " + m
            else:
                morceaux.append(m)
        phrases.extend(m for m in morceaux if m.strip(BLANCS))
    return phrases


def _sigmoide(z):
    return 1 / (1 + math.exp(-z)) if z >= 0 else math.exp(z) / (1 + math.exp(z))


_CACHE = {}


def _inverse(modele):
    """Poids rangés par trait : {indice: [(tête, poids), ...]}, mis en cache."""
    tetes = modele["tetes"]
    entree = _CACHE.get(id(tetes))
    if entree is None or entree[0] is not tetes:
        inverse = {}
        for nom, tete in tetes.items():
            for i, w in tete["poids"]:
                inverse.setdefault(i, []).append((nom, w))
        if len(_CACHE) > 64:
            _CACHE.clear()
        entree = _CACHE[id(tetes)] = (tetes, inverse)
    return entree[1]


def probabilites(modele, texte, registre, traits_de=traits):
    """z = biais + somme des poids des traits actifs, pris par indice croissant."""
    index = modele["traits"]
    actifs = sorted({index[t] for t in traits_de(texte, registre) if t in index})
    z = {nom: tete["biais"] for nom, tete in modele["tetes"].items()}
    inverse = _inverse(modele)
    for i in actifs:
        for nom, w in inverse.get(i, ()):
            z[nom] += w
    if "denses" in modele:  # essai sur les vecteurs de mots, voir entrainement/vecteurs.py
        v = modele["dense_de"](texte)
        for nom, w in modele["denses"].items():
            z[nom] += sum(a * b for a, b in zip(v, w))
    if modele.get("langue_seule"):  # le modèle de langue répond à tout, sans le sac de mots
        z = dict(modele["langue"](texte, registre))
    elif "langue" in modele:  # modèle de langue : la couleur, et les raisons s'il les nomme mieux ; voir langue.py
        notes = modele["langue"](texte, registre)
        for nom in [n for n in z if n == "rouge" or modele.get("raisons_melangees") and _colore(n)]:
            z[nom] = notes[nom] + modele["part_du_sac"] * z[nom]
    return {nom: _sigmoide(v) for nom, v in z.items()}


def seuil_de(tete, registre):
    """Une tête peut avoir un seuil propre au destinataire non précisé."""
    return tete.get("seuil_non_precise", tete["seuil"]) if registre == "non_precise" else tete["seuil"]


def _colore(nom):
    """Critère ou famille de A à F ou H : ceux qui colorent la phrase en rouge."""
    famille = nom[4:] if nom.startswith("fam:") else nom[0] if _CRITERE.match(nom) else ""
    return famille != "" and famille in "ABCDEFH"


def analyser(modele, texte, registre, traits_de=traits, confirmation=True, citations=True, certitude=None):
    """Critères, familles, score et teinte d'une phrase. Avec confirmation, rien n'est
    coloré si la tête rouge dit non ; la famille G et les atouts n'en dépendent pas.
    Avec certitude, un critère coloré qui atteint ce score se passe de confirmation.
    Avec citations, les propos rapportés entre guillemets sont ignorés."""
    if citations:
        texte = sans_citations(texte)
    if not _LETTRE_OU_CHIFFRE.search(texte):
        return {"criteres": {}, "atouts": {}, "familles": [], "score": 0.0,
                "teinte": "aucune", "rouge": 0.0}
    p = probabilites(modele, texte, registre, traits_de)
    retenu = {n for n, v in p.items() if v >= seuil_de(modele["tetes"][n], registre)}
    if certitude is not None and any(_CRITERE.match(n) and _colore(n) and p[n] >= certitude for n in p):
        retenu.add("rouge")
    if confirmation and "rouge" not in retenu:
        retenu = {n for n in retenu if not _colore(n)}
    if "injures" in modele:  # liste d'injures : une règle en plus du modèle, voir injures.py
        injures = reperer(texte, modele["injures"])
        for c in injures:
            retenu.update((c, "fam:" + c[0], "rouge"))
        if "eloges" in modele and not injures and "rouge" in retenu and elogieuse(texte, modele):  # voir eloges.py
            retenu = {n for n in retenu if n != "rouge" and not _colore(n)}
    signale = "rouge" in retenu or any(_CRITERE.match(c) and c[0] in "ABCDEF" for c in retenu)
    if signale and any(x in TRAITS_H1 for x in traits_de(texte, registre)):
        retenu.update(("H1", "fam:H"))
    gravites = {"H1": 2, **modele["gravites"]}
    criteres = {c: gravites[c] for c in sorted(retenu) if _CRITERE.match(c)}
    atouts = {c: gravites[c] for c in sorted(retenu) if _ATOUT.match(c)}
    familles = sorted(n[4:] for n in retenu if n.startswith("fam:"))
    s = score(criteres, atouts)
    if s < SEUIL and "rouge" in retenu:
        s = SEUIL
    return {"criteres": criteres, "atouts": atouts, "familles": familles,
            "score": s, "teinte": teinte(s), "rouge": p.get("rouge", 0.0)}
