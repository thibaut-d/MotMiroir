"""Contrôle neuf « jugements », ouvert une seule fois : conditions 4 et 5, z contre le modèle livré (y). z0 est donné pour information.

Usage : python -m entrainement.controle_destinataire Z0.js Z.js SORTIE.json
Règle : docs/superpowers/specs/2026-12-28-destinataire-jugements-design.md. N'affiche que des décomptes.
"""
import json
import sys
from pathlib import Path

CONTROLE = "donnees/v1/controle-jugements/reference.jsonl"
ELOGES = ("compliment", "remerciement")
MODES = ("non_precise", "donne")


def verdict(r):
    """r = {mode: {"y" ou "z": {"tout": décompte, "eloges": décompte}}}, décomptes de indices.compter_modes."""
    (y, z), (yd, zd) = ((r[m]["y"], r[m]["z"]) for m in MODES)

    def perte(a, b):
        return (a["tout"]["reperees"] - b["tout"]["reperees"]) / a["tout"]["problemes"]
    return {"4 éloges colorés": 3 * z["eloges"]["anodines"][0] <= 2 * y["eloges"]["anodines"][0],
            "4 fausses insultes": z["eloges"]["fausses_insultes"] <= y["eloges"]["fausses_insultes"],
            "4 anodines": z["tout"]["anodines"][0] <= y["tout"]["anodines"][0],
            "4 nommées": z["tout"]["nommees"] >= y["tout"]["nommees"],
            "4 repérées": perte(y, z) <= 0.08 + 1e-9,
            "5 A1 à tort": 3 * zd["tout"]["A1_a_tort"] <= 2 * yd["tout"]["A1_a_tort"],
            "5 A1 vrais": zd["tout"]["A1_justes"] >= yd["tout"]["A1_justes"] - 2,
            "5 repérées": perte(yd, zd) <= 0.05 + 1e-9,
            "5 anodines": zd["tout"]["anodines"][0] <= yd["tout"]["anodines"][0]}


def par_critere(modele, phrases, traits_de):
    """{critère: [repérées, nommées avec ce critère, total]} ; {forme anodine: [colorées, total]}."""
    from entrainement.inference import analyser
    n = {}
    for p in phrases:
        r = analyser(modele, p["texte"], p["registre"], traits_de)
        coloree = r["teinte"] != "aucune"
        if p["sorte"] == "voisine":
            c = n.setdefault(p["forme"], [0, 0])
            c[0] += coloree
            c[1] += 1
        else:
            for k in p["criteres"]:
                c = n.setdefault(k, [0, 0, 0])
                c[0] += coloree
                c[1] += k in r["criteres"]
                c[2] += 1
    return dict(sorted(n.items()))


def main(z0, z, sortie):
    from entrainement import mesure_reference as mr
    from entrainement.indices import choisir, compter_modes
    from entrainement.inference import charger_modele
    if Path(sortie).exists():
        raise SystemExit(f"{sortie} existe : le contrôle a déjà été ouvert.")
    tout, phrases, r = choisir("mspw"), mr.lire(CONTROLE), {}
    modeles = {n: charger_modele(c) for n, c in (("y", mr.LIVRE), ("z0", z0), ("z", z))}
    for mode in MODES:
        lues = phrases if mode == "donne" else [{**p, "registre": mode} for p in phrases]
        eloges = [p for p in lues if p.get("forme") in ELOGES]
        r[mode] = {n: {"tout": compter_modes(m, lues, tout), "eloges": compter_modes(m, eloges, tout), "detail": par_critere(m, lues, tout)} for n, m in modeles.items()}
    r["conditions"] = verdict(r)
    Path(sortie).write_text(json.dumps(r, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(r, ensure_ascii=False))


if __name__ == "__main__":
    main(*sys.argv[1:])
