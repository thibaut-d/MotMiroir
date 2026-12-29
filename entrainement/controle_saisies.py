"""Verdict de s2 (s1, second lot « saisies2 », liste d'injures) contre le modèle en ligne : conditions 1, 2, 4 et 5.

Usage : python -m entrainement.controle_saisies S1.js S2.js SORTIE.json   (s1, avec la liste, pour information)
Règle : docs/superpowers/specs/2026-12-29-saisies-courtes-2-design.md. Le verdict de s1 est au commit e092a22. Contrôle ouvert une seule fois. N'affiche que des décomptes.
"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from entrainement.controle_destinataire import CONTROLE as JUGEMENTS, ELOGES, MODES, verdict as verdict_jugements
from entrainement.controle_injures import LIVRE, compter, jeu, modele_de, parle, verdict

NEUF = Path("donnees/v1/controle-saisies2/controle.jsonl")
REDACTION = NEUF.with_name("phrases.json")
VUS = {"banc": "donnees/v1/premiers-essais/essais.jsonl", "contrôle précédent": "donnees/v1/premiers-essais/controle.jsonl",
       "contrôle de s1": "donnees/v1/controle-saisies/controle.jsonl"}
INNOCENTES = {"banc": 3, "contrôle précédent": 8, "contrôle de s1": 5}
DESAGREABLES = {"banc": 0.9, "contrôle précédent": 0.9, "contrôle de s1": 0.85}


def lire_saisies(chemin):
    if chemin == REDACTION:  # toutes les saisies rédigées, connues comprises, sauf désaccord : pour information
        ecartees = {e["id"] for e in map(json.loads, NEUF.read_text(encoding="utf-8").splitlines()) if "désaccord" in e["rejets"]}
        return [e for e in json.loads(REDACTION.read_text(encoding="utf-8")) if e["id"] not in ecartees]
    l = [json.loads(x) for x in Path(chemin).read_text(encoding="utf-8").splitlines()]
    return [e for e in l if not e.get("rejets") and e["attendu"] != "au choix"]


def compter_fichier(args):
    chemin, liste, fichier = args
    return compter(modele_de(chemin, liste), lire_saisies(fichier))


def neuf(y, n):
    """Condition 1 : comme au contrôle précédent, avec 85 % de désagréables au lieu de 80 %."""
    v, d = verdict(y, n), n["desagreable"]
    del v["désagréables ≥ 80 %"]
    return {"1 désagréables ≥ 85 %": d["colorees"] >= 0.85 * d["total"], **{"1 " + k: x for k, x in v.items()}}


def jugements(args):
    from entrainement import mesure_reference as mr
    from entrainement.indices import choisir, compter_modes
    chemin, liste, mode = args
    m, tout = modele_de(chemin, liste), choisir("mspw")
    lues = [p if mode == "donne" else {**p, "registre": mode} for p in mr.lire(JUGEMENTS)]
    return {"tout": compter_modes(m, lues, tout), "eloges": compter_modes(m, [p for p in lues if p.get("forme") in ELOGES], tout)}


def conditions(r):
    s = r["saisies"]
    c = neuf(s["neuf"]["y"], s["neuf"]["s2 + liste"])
    for f in VUS:
        d, i = (s[f]["s2 + liste"][a] for a in ("desagreable", "innocent"))
        c[f"2 {f}"] = d["colorees"] >= DESAGREABLES[f] * d["total"] and i["colorees"] <= INNOCENTES[f]
    j = verdict_jugements(r["jugements"])
    del j["5 A1 à tort"]
    j["5 A1 à tort"] = r["jugements"]["donne"]["z"]["tout"]["A1_a_tort"] <= r["jugements"]["donne"]["y"]["tout"]["A1_a_tort"]
    c.update({"4 (28 déc.) " + k: v for k, v in j.items()})
    c["5 liste"] = all(b["anodines"][0] - a["anodines"][0] <= 2 for a, b in r["jeux"].values()) and r["parle"][1]["anodine"][0] - r["parle"][0]["anodine"][0] <= 2
    return c


def main(s1, s2, sortie):
    if Path(sortie).exists():
        raise SystemExit("contrôle déjà ouvert")
    from entrainement.indices import BASES, COMPLIMENTS
    noms = {"y": (LIVRE, False), "s1 + liste": (s1, True), "s2": (s2, False), "s2 + liste": (s2, True)}
    fichiers = {**VUS, "neuf": NEUF, "toutes les saisies rédigées (hors règle)": REDACTION}
    bases = {**BASES, **COMPLIMENTS, "jugements": JUGEMENTS}
    with ProcessPoolExecutor(8) as e:
        saisies = {f: {n: e.submit(compter_fichier, (*a, c)) for n, a in noms.items()} for f, c in fichiers.items()}
        # « z » est le nom attendu par le verdict du 28 décembre : ici, le candidat.
        jug = {m: {n: e.submit(jugements, (*a, m)) for n, a in (("y", (LIVRE, False)), ("z", (s2, True)))} for m in MODES}
        jeux = {f"{j}, {m}": e.submit(jeu, (s2, bases[j], m)) for j in bases for m in ("donne", "non_precise")}
        p = [e.submit(parle, (s2, l)) for l in (False, True)]
        r = {"saisies": {f: {n: t.result() for n, t in x.items()} for f, x in saisies.items()},
             "jugements": {m: {n: t.result() for n, t in x.items()} for m, x in jug.items()},
             "jeux": {n: t.result() for n, t in jeux.items()}, "parle": [t.result() for t in p]}
    r["conditions"] = conditions(r)
    Path(sortie).write_text(json.dumps(r, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    for f, x in r["saisies"].items():
        for n, c in x.items():
            print(f, n, {k: (v["colorees"], v["total"], v["nommees"], v["a_nommer"]) for k, v in c.items()})
    print(json.dumps({"jugements": r["jugements"], "conditions": r["conditions"]}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main(*sys.argv[1:])
