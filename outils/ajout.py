"""Ajout de 3 000 phrases : réunion des lots, échantillon à vérifier, puis tri.

Usage :
  python -m outils.ajout reunir
  python -m outils.ajout trancher

Règle : docs/superpowers/specs/2026-12-23-complement-base-design.md, « Second essai ».
"""
import json
import random
import sys
from collections import Counter
from pathlib import Path

from entrainement.donnees import FAMILLES_ROUGES, exemples
from outils.complement import PRIVE, PUBLIC, _ecrire, _lire
from outils.corpus_historique import SEUIL_PROCHE
from outils.phrases_courtes import forme

DOSSIER, LOTS, GRAINE, PAR_TYPE, ANNOTATEURS, SEUIL = PUBLIC / "ajout", 15, 2033, 50, 2, 0.9


def reunir(lots, reservees, par_type=PAR_TYPE, graine=GRAINE):
    """Une ligne par phrase : numéro, rejets éventuels, et tirage de l'échantillon à vérifier."""
    def mots(p):
        return set(forme(p["texte"]).split())

    def proche(m, autres):
        return any(len(m & a) / len(m | a) >= SEUIL_PROCHE for a in autres if m | a)
    interdites, vues, lignes = [mots(p) for p in reservees], [], []
    for i, p in enumerate((p for lot in lots for p in lot), 1):
        m = mots(p)
        rejets = ["proche d'une phrase réservée"] if proche(m, interdites) else ["proche d'une autre"] if proche(m, vues) else []
        vues.append(m)
        lignes.append({**p, "id": i, "rejets": rejets, "verifiee": False})
    hasard = random.Random(graine)
    for t in sorted({(l["type"], l["groupe"]) for l in lignes}):
        for l in hasard.sample([l for l in lignes if (l["type"], l["groupe"]) == t and not l["rejets"]], par_type):
            l["verifiee"] = True
    return lignes


def trancher(lignes, annotations):
    """Écarte les types confirmés à moins de 90 %, et les phrases vérifiées en désaccord."""
    notes, bilan = {a["id"]: a for a in annotations}, {}
    if set(notes) != {l["id"] for l in lignes if l["verifiee"]} or len(notes) != len(annotations):
        raise ValueError("annotations manquantes, en double ou en trop")

    def confirmee(l):
        c = notes[l["id"]]["criteres"]
        return any(x[0] in FAMILLES_ROUGES for x in c) if l["groupe"] == "blessante" else not c
    for t in sorted({(l["type"], l["groupe"]) for l in lignes}):
        s = [l for l in lignes if (l["type"], l["groupe"]) == t and l["verifiee"]]
        n = sum(map(confirmee, s))
        bilan["/".join(t)] = {"confirmees": n, "verifiees": len(s), "garde": n / len(s) >= SEUIL}
    return [{**l, "rejets": l["rejets"] + ([] if bilan[f"{l['type']}/{l['groupe']}"]["garde"] else ["type écarté"])
             + (["désaccord"] if l["verifiee"] and not confirmee(l) else [])} for l in lignes], bilan


def main(action):
    if action == "reunir":
        def jsonl(f):
            return [json.loads(l) for l in f.read_text(encoding="utf-8").splitlines()]
        reservees = exemples("donnees/v1/base.jsonl") + jsonl(PUBLIC / "controle.jsonl") + jsonl(PRIVE / "controle-historique.jsonl")
        lignes = reunir([_lire(DOSSIER / f"redaction-{k:02}.json") for k in range(1, LOTS + 1)], reservees)
        _ecrire(DOSSIER / "phrases.jsonl", lignes, lignes=True)
        s = [{c: l[c] for c in ("id", "registre", "texte")} for l in lignes if l["verifiee"]]
        random.Random(GRAINE).shuffle(s)
        for k in range(ANNOTATEURS):
            _ecrire(DOSSIER / f"a-annoter-{k + 1}.json", s[k::ANNOTATEURS])
        print(len(lignes), "phrases, rejets", Counter(r for l in lignes for r in l["rejets"]), "à vérifier", len(s))
    elif action == "trancher":
        lignes = [json.loads(l) for l in (DOSSIER / "phrases.jsonl").read_text(encoding="utf-8").splitlines()]
        finales, bilan = trancher(lignes, [a for k in range(ANNOTATEURS) for a in _lire(DOSSIER / f"annotations-{k + 1}.json")])
        _ecrire(DOSSIER / "apprentissage.jsonl", finales, lignes=True)
        _ecrire(DOSSIER / "bilan.json", bilan)
        print(json.dumps(bilan, ensure_ascii=False, indent=1), sum(not l["rejets"] for l in finales), "retenues")
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main(*sys.argv[1:])
