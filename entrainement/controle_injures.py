"""Verdict du lexique d'injures : contrôle neuf ouvert une seule fois, banc, puis jeux déjà vus.

Usage : python -m entrainement.controle_injures Z0.js Z.js SORTIE.json   (Z pour information)

Règle : docs/superpowers/specs/2026-12-29-lexique-injures-design.md. N'affiche que des décomptes.
"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from entrainement.inference import analyser, charger_modele
from entrainement.injures import lire

LIVRE = "app/modele-donnees.js"
CONTROLE = Path("donnees/v1/premiers-essais/controle.jsonl")
DEJA = {"compliments 2": "donnees/v1/controle-jugements/reference.jsonl"}


def modele_de(chemin, liste):
    m = charger_modele(chemin)
    m = {c: v for c, v in m.items() if c != "injures"}  # un candidat peut déjà porter la liste
    return {**m, "injures": lire()} if liste else m


def compter(modele, essais):
    """Par famille et en tout : [colorées, bien nommées, total] ; « nommée » : le critère A2 ou H2 attendu est affiché."""
    n = {}
    for e in essais:
        r = analyser(modele, e["texte"], "non_precise")
        for f in (e["attendu"], e["famille"]):
            c = n.setdefault(f, {"colorees": 0, "total": 0, "a_nommer": 0, "nommees": 0})
            c["colorees"] += r["teinte"] != "aucune"
            c["total"] += 1
            if e.get("critere") in ("A2", "H2"):
                c["a_nommer"] += 1
                c["nommees"] += e["critere"] in r["criteres"]
    return n


def verdict(y, n):
    d, i = n["desagreable"], n["innocent"]
    return {"désagréables ≥ 80 %": d["colorees"] >= 0.8 * d["total"], "désagréables ≥ y": d["colorees"] >= y["desagreable"]["colorees"],
            "nommées ≥ 70 %": d["nommees"] >= 0.7 * d["a_nommer"], "innocentes ≤ 5 %": i["colorees"] <= 0.05 * i["total"],
            "innocentes ≤ y": i["colorees"] <= y["innocent"]["colorees"]}


def jeu(args):
    chemin, base, mode = args
    from entrainement import mesure_reference as mr
    from entrainement.indices import choisir, compter_modes
    phrases = mr.lire(base)
    if mode == "non_precise":
        phrases = [{**p, "registre": mode} for p in phrases]
    return [compter_modes(modele_de(chemin, l), phrases, choisir("mbcwspk")) for l in (False, True)]


def parle(args):
    from entrainement.indices import choisir, compter_parle
    return compter_parle(modele_de(*args), choisir("mbcwspk"))


def main(z0, z, sortie):
    if Path(sortie).exists():
        raise SystemExit("contrôle déjà ouvert")
    from entrainement.indices import BASES, COMPLIMENTS
    essais = [json.loads(l) for l in CONTROLE.read_text(encoding="utf-8").splitlines()]
    noms = {"y": (LIVRE, False), "y + liste": (LIVRE, True), "z0": (z0, False), "z0 + liste": (z0, True), "z + liste": (z, True)}
    r = {"controle": {n: compter(modele_de(*a), essais) for n, a in noms.items()}}
    r["conditions"] = verdict(r["controle"]["y"], r["controle"]["z0 + liste"])
    bases = {**BASES, **COMPLIMENTS, **DEJA}
    cas = [(j, m) for j in bases for m in ("donne", "non_precise")]
    with ProcessPoolExecutor(8) as e:
        r["jeux"] = {f"{j}, {m}": dict(zip(("z0", "z0 + liste"), x)) for (j, m), x in zip(cas, e.map(jeu, [(z0, bases[j], m) for j, m in cas]))}
        r["parle"] = dict(zip(("z0", "z0 + liste"), e.map(parle, [(z0, False), (z0, True)])))
    r["conditions"]["2 anodines de plus par jeu au maximum"] = all(x["z0 + liste"]["anodines"][0] - x["z0"]["anodines"][0] <= 2 for x in r["jeux"].values()) \
        and r["parle"]["z0 + liste"]["anodine"][0] - r["parle"]["z0"]["anodine"][0] <= 2
    Path(sortie).write_text(json.dumps(r, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    for n, c in r["controle"].items():
        print(n, {f: (v["colorees"], v["total"], v["nommees"], v["a_nommer"]) for f, v in c.items()})
    for n, x in r["jeux"].items():
        print(n, {v: {k: x[v][k] for k in ("anodines", "fausses_insultes", "reperees", "nommees", "problemes")} for v in x})
    print("parlé", {n: {k: x[k] for k in ("anodine", "problemes")} for n, x in r["parle"].items()})
    print(json.dumps(r["conditions"], ensure_ascii=False))


if __name__ == "__main__":
    main(*sys.argv[1:])
