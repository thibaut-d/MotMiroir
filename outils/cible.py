"""Enrichissement ciblé : réunion des lots et du jeu de mesure, annotation à l'aveugle, puis tri.

Usage :
  python -m outils.cible reunir [cible | cible2 | recours | parle]
  python -m outils.cible trancher [cible | cible2 | recours | parle]

Règle : docs/superpowers/specs/2026-12-23-complement-base-design.md, « Quatrième essai » et « Cinquième essai ». Aucune phrase n'est affichée.
"""
import json
import random
import sys
from collections import Counter

from entrainement.donnees import FAMILLES_ROUGES, exemples
from outils.complement import PRIVE, PUBLIC, _ecrire, _lire
from outils.corpus_historique import SEUIL_PROCHE
from outils.phrases_courtes import forme

GRAINE, PAR_TYPE = 2034, 40
LOTS = {"cible": (6, 4), "cible2": (3, 2), "recours": (3, 2), "parle": (3, 2)}  # rédacteurs, annotateurs
JEUX = {"cible": ("mesure",), "cible2": (), "recours": ("mesure", "controle"), "parle": ("mesure", "controle")}  # écrits à part, jamais appris
SEUIL_STATUT, SEUIL_CRITERE = 0.9, 0.6


def _mots(p):
    return set(forme(p["texte"]).split())


def _proche(m, autres):
    # Deux ensembles de tailles trop différentes ne peuvent pas atteindre le seuil : on évite le calcul.
    n = len(m)
    return any(len(m & a) / len(m | a) >= SEUIL_PROCHE for a in autres
               if n and min(n, len(a)) >= SEUIL_PROCHE * max(n, len(a)))


def reunir(lots, mesure, reservees, connues, par_type=PAR_TYPE, graine=GRAINE):
    """(apprentissage, mesure) : numéros uniques, rejets, et tirage des phrases à vérifier."""
    vues, mots_connus = [], [_mots(p) for p in connues]
    lignes_mesure = []
    for p in mesure:
        m = _mots(p)
        lignes_mesure.append({**p, "rejets": ["proche de l'apprentissage"] if _proche(m, mots_connus) else
                              ["proche d'une autre"] if _proche(m, vues) else []})
        vues.append(m)
    interdites, vues, lignes = vues + [_mots(p) for p in reservees], [], []
    for p in (p for lot in lots for p in lot):
        m = _mots(p)
        lignes.append({**p, "verifiee": False, "rejets": ["proche d'une phrase réservée"] if _proche(m, interdites) else
                       ["proche d'une autre"] if _proche(m, vues + mots_connus) else []})
        vues.append(m)
    for i, l in enumerate(lignes + lignes_mesure, 1):
        l["id"] = i
    hasard = random.Random(graine)
    for t in sorted({l["type"] for l in lignes}):
        libres = [l for l in lignes if l["type"] == t and not l["rejets"]]
        for l in hasard.sample(libres, min(par_type, len(libres))):
            l["verifiee"] = True
    return lignes, lignes_mesure


def trancher(lignes, mesure, annotations):
    """(apprentissage, mesure, bilan). `critere` est le code visé quand le type est assez souvent retrouvé."""
    notes = {a["id"]: a["criteres"] for a in annotations}
    attendus = {l["id"] for l in lignes if l["verifiee"]} | {l["id"] for l in mesure if not l["rejets"]}
    if set(notes) != attendus or len(notes) != len(annotations):
        raise ValueError("annotations manquantes, en double ou en trop")

    def confirmee(l):
        c = notes[l["id"]]
        return any(x[0] in FAMILLES_ROUGES for x in c) if l["groupe"] == "blessante" else not c
    bilan = {}
    for t in sorted({l["type"] for l in lignes}):
        s = [l for l in lignes if l["type"] == t and l["verifiee"]]
        n, k = sum(map(confirmee, s)), sum(t in notes[l["id"]] for l in s)
        bilan[t] = {"verifiees": len(s), "confirmees": n, "retrouvees": k, "statut": n / len(s) >= SEUIL_STATUT,
                    "critere": t != "anodine" and k / len(s) >= SEUIL_CRITERE}
    finales = []
    for l in lignes:
        b = bilan[l["type"]]
        desaccord = l["verifiee"] and not confirmee(l)
        # Une phrase vérifiée dont l'annotateur n'a pas retrouvé le critère ne garde que son statut.
        critere = b["critere"] and not (l["verifiee"] and l["type"] not in notes[l["id"]])
        finales.append({**l, "critere": l["type"] if critere else None,
                        "rejets": l["rejets"] + ([] if b["statut"] else ["type écarté"]) + (["désaccord"] if desaccord else [])})
    return finales, [{**l, "rejets": l["rejets"] or ([] if confirmee(l) else ["désaccord"])} for l in mesure], bilan


def main(action, nom="cible"):
    dossier, (redacteurs, annotateurs) = PUBLIC / nom, LOTS[nom]

    def jsonl(f):
        return [json.loads(l) for l in f.read_text(encoding="utf-8").splitlines() if l.strip()]
    if action == "reunir":
        reservees = exemples("donnees/v1/base.jsonl") + jsonl(PUBLIC / "controle.jsonl") + jsonl(PRIVE / "controle-historique.jsonl")
        connues = (reservees + jsonl(PUBLIC / "apprentissage.jsonl") + jsonl(PUBLIC / "ajout/apprentissage.jsonl")
                   + _lire(PRIVE / "corpus.json"))
        if nom == "cible2":
            reservees += jsonl(PUBLIC / "cible/mesure-brute.jsonl")
            connues += jsonl(PUBLIC / "cible/apprentissage.jsonl")
        if nom in ("recours", "parle"):
            reservees += jsonl(PUBLIC / "cible/mesure-brute.jsonl")
            connues += jsonl(PUBLIC / "cible/apprentissage.jsonl") + jsonl(PUBLIC / "cible2/apprentissage.jsonl")
        if nom == "parle":
            reservees += jsonl(PUBLIC / "recours/mesure-brute.jsonl")
            connues += jsonl(PUBLIC / "recours/apprentissage.jsonl")
        lignes, mesure = reunir([_lire(dossier / f"redaction-{k + 1}.json") for k in range(redacteurs)],
                                [{**p, "jeu": jeu} for jeu in JEUX[nom] for p in _lire(dossier / f"redaction-{jeu}.json")],
                                reservees, connues)
        _ecrire(dossier / "phrases.jsonl", lignes, lignes=True)
        _ecrire(dossier / "mesure-brute.jsonl", mesure, lignes=True)
        s = [{c: l[c] for c in ("id", "registre", "texte")}
             for l in [l for l in lignes if l["verifiee"]] + [l for l in mesure if not l["rejets"]]]
        random.Random(GRAINE).shuffle(s)
        for k in range(annotateurs):
            _ecrire(dossier / f"a-annoter-{k + 1}.json", s[k::annotateurs])
        for titre, l in (("apprentissage", lignes), ("mesure", mesure)):
            print(titre, len(l), Counter(x["type"] for x in l), "rejets", Counter(r for x in l for r in x["rejets"]))
        print("à annoter", len(s))
    elif action == "trancher":
        a, m, bilan = trancher(jsonl(dossier / "phrases.jsonl"), jsonl(dossier / "mesure-brute.jsonl"),
                               [x for k in range(annotateurs) for x in _lire(dossier / f"annotations-{k + 1}.json")])
        _ecrire(dossier / "apprentissage.jsonl", a, lignes=True)
        _ecrire(dossier / "mesure.jsonl", [l for l in m if l.get("jeu", "mesure") == "mesure"], lignes=True)
        if "controle" in JEUX[nom]:
            _ecrire(dossier / "controle.jsonl", [l for l in m if l["jeu"] == "controle"], lignes=True)
        _ecrire(dossier / "bilan.json", bilan)
        for t, b in bilan.items():
            print(t, b)
        print("apprentissage", Counter(l["type"] for l in a if not l["rejets"]), "mesure", Counter(l["type"] for l in m if not l["rejets"]))
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main(*sys.argv[1:])
