"""Enrichissement ciblé : réunion des lots et du jeu de mesure, annotation à l'aveugle, puis tri.

Usage :
  python -m outils.cible reunir
  python -m outils.cible trancher

Règle : docs/superpowers/specs/2026-12-23-complement-base-design.md, « Quatrième essai ». Aucune phrase n'est affichée.
"""
import json
import random
import sys
from collections import Counter

from entrainement.donnees import FAMILLES_ROUGES, exemples
from outils.complement import PRIVE, PUBLIC, _ecrire, _lire
from outils.corpus_historique import SEUIL_PROCHE
from outils.phrases_courtes import forme

DOSSIER, LOTS, GRAINE, PAR_TYPE, ANNOTATEURS = PUBLIC / "cible", 6, 2034, 40, 4
SEUIL_STATUT, SEUIL_CRITERE = 0.9, 0.6


def _mots(p):
    return set(forme(p["texte"]).split())


def _proche(m, autres):
    return any(len(m & a) / len(m | a) >= SEUIL_PROCHE for a in autres if m | a)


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


def main(action):
    def jsonl(f):
        return [json.loads(l) for l in f.read_text(encoding="utf-8").splitlines()]
    if action == "reunir":
        reservees = exemples("donnees/v1/base.jsonl") + jsonl(PUBLIC / "controle.jsonl") + jsonl(PRIVE / "controle-historique.jsonl")
        connues = (reservees + jsonl(PUBLIC / "apprentissage.jsonl") + jsonl(PUBLIC / "ajout/apprentissage.jsonl")
                   + _lire(PRIVE / "corpus.json"))
        lignes, mesure = reunir([_lire(DOSSIER / f"redaction-{k + 1}.json") for k in range(LOTS)],
                                _lire(DOSSIER / "redaction-mesure.json"), reservees, connues)
        _ecrire(DOSSIER / "phrases.jsonl", lignes, lignes=True)
        _ecrire(DOSSIER / "mesure-brute.jsonl", mesure, lignes=True)
        s = [{c: l[c] for c in ("id", "registre", "texte")}
             for l in [l for l in lignes if l["verifiee"]] + [l for l in mesure if not l["rejets"]]]
        random.Random(GRAINE).shuffle(s)
        for k in range(ANNOTATEURS):
            _ecrire(DOSSIER / f"a-annoter-{k + 1}.json", s[k::ANNOTATEURS])
        for nom, l in (("apprentissage", lignes), ("mesure", mesure)):
            print(nom, len(l), Counter(x["type"] for x in l), "rejets", Counter(r for x in l for r in x["rejets"]))
        print("à annoter", len(s))
    elif action == "trancher":
        a, m, bilan = trancher(jsonl(DOSSIER / "phrases.jsonl"), jsonl(DOSSIER / "mesure-brute.jsonl"),
                               [x for k in range(ANNOTATEURS) for x in _lire(DOSSIER / f"annotations-{k + 1}.json")])
        _ecrire(DOSSIER / "apprentissage.jsonl", a, lignes=True)
        _ecrire(DOSSIER / "mesure.jsonl", m, lignes=True)
        _ecrire(DOSSIER / "bilan.json", bilan)
        for t, b in bilan.items():
            print(t, b)
        print("apprentissage", Counter(l["type"] for l in a if not l["rejets"]), "mesure", Counter(l["type"] for l in m if not l["rejets"]))
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main(*sys.argv[1:])
