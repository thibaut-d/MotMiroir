"""Base de test de référence : tirage des cases, réunion des lots, tri après double annotation.

Usage : python -m outils.reference tirer | reunir | trancher
Règle : docs/superpowers/specs/2026-12-24-base-reference-design.md
"""
import json
import random
import re
import sys
from collections import Counter
from pathlib import Path

from entrainement.donnees import FAMILLES_ROUGES, exemples
from outils.cible import _mots, _proche
from outils.complement import PRIVE, PUBLIC, _ecrire, _lire

DOSSIER, GRAINE = Path("donnees/v1/reference"), 2050
REDACTEURS, ANNOTATEURS = 10, 5  # lots de rédaction ; lots par annotateur (A et B)
PAR_CRITERE, VOISINES, ORDINAIRES, MOTS = 40, 20, 640, 8
ARRETES = (6,)  # lots dont le rédacteur a été arrêté par les protections du modèle : jamais écrits
VECTEURS = "archives-locales/vecteurs/cc.fr.300.200k.vec"

DOMAINES = {
    "proche": ["vie de couple", "ex-conjoint et garde d'enfants", "parent et adolescent", "parents âgés", "frères et sœurs", "belle-famille", "amitié de longue date",
               "colocation", "vacances et voyages", "argent prêté", "fête, anniversaire, mariage", "santé et maladie", "deuil", "animaux", "cuisine et repas",
               "bricolage et déménagement", "sport ou jeu entre amis", "ménage et courses", "naissance et petite enfance", "groupe de discussion", "réseaux sociaux et téléphone", "études et examens"],
    "professionnel": ["réunion et planning", "relecture d'un travail", "hiérarchie", "équipe et entraide", "client mécontent", "fournisseur", "télétravail et messagerie",
                      "congés et absences", "salaire et prime", "recrutement et stage", "chantier et artisanat", "hôpital et soins", "enseignement entre collègues", "restaurant et cuisine",
                      "magasin et caisse", "association et bénévolat", "informatique et pannes", "transport et logistique", "agriculture", "spectacle et création", "départ ou licenciement", "sécurité au travail"],
    "formel": ["bailleur et locataire", "syndic et copropriété", "voisinage : bruit, travaux", "voisinage : stationnement, haie, animaux", "mairie", "impôts et caisses sociales",
               "banque", "assurance et sinistre", "école et professeurs", "crèche et cantine", "médecin et pharmacie", "opérateur téléphone ou énergie", "commande en ligne et livraison", "garage et voiture",
               "agence de voyages, hôtel", "train, avion, transports", "artisan et devis", "notaire et succession", "police, amende", "club de sport, abonnement", "annonce entre particuliers", "service client"],
}
LONGUEURS = ["3 à 6 mots", "7 à 12 mots", "7 à 12 mots", "13 à 20 mots", "13 à 20 mots", "21 à 35 mots"]
STYLES = ["courant", "courant", "soigné", "soigné", "familier, tournures parlées", "familier, tournures parlées", "texto : abréviations, sans majuscule", "tapé vite : fautes et ponctuation oubliée"]
FORMES = ["affirmation au présent", "affirmation au présent", "passé", "futur", "conditionnel ou « si »", "question", "impératif ou infinitif", "phrase nominale ou exclamative",
          "phrase à plusieurs propositions", "négation"]
AUTEURS = ["adolescent", "étudiant", "jeune parent", "artisan", "cadre", "soignant", "retraité", "personne pressée", "personne peu à l'aise à l'écrit", "enseignant", "commerçant", "personne très polie"]
ACTES = ["donner une information", "demander un service", "remercier", "s'excuser simplement", "refuser poliment", "dire un désaccord avec respect", "dire son émotion comme la sienne",
         "féliciter", "organiser un rendez-vous", "relancer avec des faits", "réclamer avec des faits et une demande précise", "poser une limite calmement", "poser une vraie question", "inviter",
         "raconter une anecdote", "donner des nouvelles", "encourager", "présenter ses condoléances ou soutenir", "décrire un problème matériel", "rapporter ce qu'a dit quelqu'un", "proposer un compromis",
         "plaisanter sans viser personne", "répondre brièvement", "annoncer un changement ou une mauvaise nouvelle"]


def sous_cas(chemin="docs/taxonomie.md"):
    """{code: rubrique « Inclut »}, pour les 32 critères de phrase."""
    sortie = {}
    for bloc in re.split(r"\n(?=#### )", Path(chemin).read_text(encoding="utf-8"))[1:]:
        code = bloc[5:7]
        if code[0] in "ABCDEFGH":
            inclut = re.search(r"- \*\*Inclut\.\*\*(.*?)- \*\*N", bloc, re.S)[1]
            sortie[code] = [l for l in re.findall(r"^  - (.*)", inclut, re.M) if "n'en fait pas partie" not in l]
    return sortie


def a_parts_egales(valeurs, n, hasard):
    valeurs = list(valeurs)
    hasard.shuffle(valeurs)
    sortie = (valeurs * (n // len(valeurs) + 1))[:n]
    hasard.shuffle(sortie)
    return sortie


def mots_neutres(chemin=VECTEURS, premiers=40_000):
    mots = []
    with open(chemin, encoding="utf-8") as f:
        next(f)
        for l, _ in zip(f, range(premiers)):
            mots.append(l.split(" ", 1)[0])
    return [m for m in mots[300:] if re.fullmatch(r"[a-zàâäçéèêëîïôöùûüœ]{4,13}", m)]


def tirer(cas, mots, graine=GRAINE):
    """Les cases : la classe et le sous-cas d'un côté, tout le reste tiré sans les regarder."""
    hasard, cases = random.Random(graine), []
    for code, liste in sorted(cas.items()):
        cases += [{"groupe": "probleme", "critere": code, "sous_cas": s} for s in a_parts_egales(liste, PAR_CRITERE, hasard)]
        cases += [{"groupe": "voisine", "critere": code, "sous_cas": f"anodine, proche de {code} sans en être"} for _ in range(VOISINES)]
    cases += [{"groupe": "ordinaire", "critere": None, "sous_cas": a} for a in a_parts_egales(ACTES, ORDINAIRES, hasard)]
    n = len(cases)
    # Registre et longueur à parts égales dans chaque critère et chaque groupe ; le reste sur l'ensemble.
    for cle in sorted({(c["groupe"], c["critere"] or "") for c in cases}):
        lot = [c for c in cases if (c["groupe"], c["critere"] or "") == cle]
        for c, r, l in zip(lot, a_parts_egales(list(DOMAINES), len(lot), hasard), a_parts_egales(LONGUEURS, len(lot), hasard)):
            c.update(registre=r, longueur=l)
    for r, domaines in DOMAINES.items():
        lot = [c for c in cases if c["registre"] == r]
        for c, d in zip(lot, a_parts_egales(domaines, len(lot), hasard)):
            c["domaine"] = d
    for nom, valeurs in (("style", STYLES), ("forme", FORMES), ("auteur", AUTEURS)):
        for c, v in zip(cases, a_parts_egales(valeurs, n, hasard)):
            c[nom] = v
    tires = hasard.sample(mots, n * MOTS)
    hasard.shuffle(cases)
    return [{"id": i + 1, **c, "mots": tires[i * MOTS:(i + 1) * MOTS]} for i, c in enumerate(cases)]


def trancher(phrases, a, b):
    """Statut donné par les deux annotateurs ; critères donnés par deux avis sur trois."""
    def notes(l):
        n = {x["id"]: x for x in l}
        if len(n) != len(l) or set(n) != {p["id"] for p in phrases if not p["rejets"]}:
            raise ValueError("annotations manquantes, en double ou en trop")
        return n
    a, b, sortie = notes(a), notes(b), []
    for p in phrases:
        if p["rejets"]:
            sortie.append(p)
            continue
        avis = [set(a[p["id"]]["criteres"]), set(b[p["id"]]["criteres"])]
        rouges = [any(c[0] in FAMILLES_ROUGES for c in x) for x in avis]
        voix = Counter(c for x in avis for c in x) + Counter([p["critere"]] if p["groupe"] == "probleme" else [])
        retenus = sorted(c for c, n in voix.items() if n >= 2)
        statut = "probleme" if all(rouges) else "effacee" if not any(rouges) and all(avis) else "anodine" if not any(avis) else None
        sortie.append({**p, "statut": statut, "criteres": retenus, "rejets": [] if statut else ["désaccord"]})
    return sortie


def _jsonl(f):
    return [json.loads(l) for l in Path(f).read_text(encoding="utf-8").splitlines() if l.strip()]


def connues():
    """Toutes les phrases apprises ou déjà mesurées, contrôles fermés compris (comparées, jamais affichées)."""
    fichiers = [f for f in sorted(PUBLIC.rglob("*.jsonl"))]
    return (exemples("donnees/v1/base.jsonl") + [l for f in fichiers for l in _jsonl(f) if "texte" in l]
            + _jsonl("donnees/v1/augmentation/positifs/positifs.jsonl") + _lire(PRIVE / "corpus.json"))


def reunir(cases, textes, mots_connus):
    par_id = {t["id"]: t["texte"].strip() for t in textes}
    if len(par_id) != len(textes) or set(par_id) != {c["id"] for c in cases}:
        raise ValueError(f"textes manquants ou en trop : {sorted(set(par_id) ^ {c['id'] for c in cases})[:20]}")
    vues, sortie = [], []
    for c in cases:
        m = _mots({"texte": par_id[c["id"]]})
        rejets = ["proche d'une phrase connue"] if _proche(m, mots_connus) else ["proche d'une autre"] if _proche(m, vues) else []
        vues.append(m)
        sortie.append({**c, "texte": par_id[c["id"]], "rejets": rejets})
    return sortie


def main(action):
    if action == "tirer":
        cases = tirer(sous_cas(), mots_neutres())
        _ecrire(DOSSIER / "cases.jsonl", cases, lignes=True)
        for k in range(REDACTEURS):
            _ecrire(DOSSIER / f"cases-{k + 1:02d}.json", cases[k::REDACTEURS])
        print(len(cases), Counter(c["groupe"] for c in cases))
    elif action == "reunir":
        textes = [t for f in sorted(DOSSIER.glob("redaction-*.json")) for t in _lire(f)]
        absentes = {c["id"] for k in ARRETES for c in _lire(DOSSIER / f"cases-{k:02d}.json")}
        phrases = reunir([c for c in _jsonl(DOSSIER / "cases.jsonl") if c["id"] not in absentes], textes, [_mots(p) for p in connues()])
        _ecrire(DOSSIER / "phrases.jsonl", phrases, lignes=True)
        s = [{c: p[c] for c in ("id", "registre", "texte")} for p in phrases if not p["rejets"]]
        for nom, graine in (("a", 1), ("b", 2)):
            random.Random(GRAINE + graine).shuffle(s)
            for k in range(ANNOTATEURS):
                _ecrire(DOSSIER / f"a-annoter-{nom}{k + 1}.json", s[k::ANNOTATEURS])
        print("à annoter", len(s), Counter(r for p in phrases for r in p["rejets"]))
    elif action == "trancher":
        a, b = ([x for f in sorted(DOSSIER.glob(f"annotations-{nom}*.json")) for x in _lire(f)] for nom in "ab")
        finales = trancher(_jsonl(DOSSIER / "phrases.jsonl"), a, b)
        _ecrire(DOSSIER / "reference.jsonl", finales, lignes=True)
        print(Counter((p["groupe"], p.get("statut") or p["rejets"][0]) for p in finales))
        print("par critère retenu", sorted(Counter(c for p in finales if p.get("statut") for c in p["criteres"]).items()))
        print("visé et confirmé", sorted(Counter(p["critere"] for p in finales if p.get("statut") and p["groupe"] == "probleme" and p["critere"] in p["criteres"]).items()))
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main(*sys.argv[1:])
