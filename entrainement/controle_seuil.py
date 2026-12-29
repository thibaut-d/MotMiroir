"""s3 : s2 avec un seuil de couleur propre au destinataire non précisé, et son contrôle neuf.

Usage : python -m entrainement.controle_seuil faire S2.js S3.js
        python -m entrainement.controle_seuil verdict S2.js S3.js SORTIE.json   (contrôle ouvert une seule fois)
Règle : docs/superpowers/specs/2026-12-29-seuil-non-precise-design.md. N'affiche que des décomptes.
"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from entrainement.controle_injures import LIVRE, compter, verdict as ancienne_regle
from entrainement.controle_saisies import lire_saisies
from entrainement.decision import SEUIL_NON_PRECISE
from entrainement.inference import analyser, charger_modele
from entrainement.injures import lire

NEUF = Path("donnees/v1/controle-saisies3/controle.jsonl")


def avec_seuil(modele, seuil=SEUIL_NON_PRECISE):
    return {**modele, "tetes": {**modele["tetes"], "rouge": {**modele["tetes"]["rouge"], "seuil_non_precise": seuil}}}


def confirme(y, n):
    d, i, dy, iy = n["desagreable"], n["innocent"], y["desagreable"], y["innocent"]
    return {"1 désagréables ≥ 85 %": d["colorees"] >= 0.85 * d["total"],
            "2 désagréables ≥ y − 5 points": d["colorees"] >= dy["colorees"] - 0.05 * d["total"],
            "3 nommées ≥ 70 %": d["nommees"] >= 0.7 * d["a_nommer"],
            "4 innocentes ≤ 10 %": i["colorees"] <= 0.10 * i["total"], "4 innocentes ≤ moitié de y": i["colorees"] <= iy["colorees"] / 2}


def compter_saisies(args):
    chemin, saisies = args
    return compter(charger_modele(chemin), saisies)


def main(s2, s3, sortie):
    if Path(sortie).exists():
        raise SystemExit("contrôle déjà ouvert")
    neuves = lire_saisies(NEUF)
    # Pour information : toutes les saisies rédigées, connues comprises, sauf désaccord ou doute.
    toutes = [e for e in map(json.loads, NEUF.read_text(encoding="utf-8").splitlines()) if "désaccord" not in e["rejets"]]
    noms = {"y": LIVRE, "s2": s2, "s3": s3}
    with ProcessPoolExecutor(6) as e:
        r = {j: dict(zip(noms, e.map(compter_saisies, [(c, l) for c in noms.values()]))) for j, l in (("neuf", neuves), ("toutes (hors règle)", toutes))}
    a, b = charger_modele(s2), charger_modele(s3)
    r["conditions"] = {**confirme(r["neuf"]["y"], r["neuf"]["s3"]),
                       "6 destinataire donné : comme s2": all(analyser(a, e["texte"], g) == analyser(b, e["texte"], g) for e in neuves for g in ("proche", "professionnel", "formel"))}
    r["ancienne règle (désagréables à 85 %)"] = {**ancienne_regle(r["neuf"]["y"], r["neuf"]["s3"]), "désagréables ≥ 80 %": r["conditions"]["1 désagréables ≥ 85 %"]}
    r["ancienne règle (désagréables à 85 %)"]["désagréables ≥ 85 %"] = r["ancienne règle (désagréables à 85 %)"].pop("désagréables ≥ 80 %")
    Path(sortie).write_text(json.dumps(r, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    for j in ("neuf", "toutes (hors règle)"):
        for n, c in r[j].items():
            print(j, n, {k: (v["colorees"], v["total"], v["nommees"], v["a_nommer"]) for k, v in c.items()})
    print(json.dumps({k: v for k, v in r.items() if "règle (dés" in k or k == "conditions"}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    if sys.argv[1:2] == ["faire"]:
        from entrainement.entrainer import exporter
        exporter({**avec_seuil(charger_modele(sys.argv[2])), "injures": lire()}, sys.argv[3])
    elif sys.argv[1:2] == ["verdict"]:
        main(*sys.argv[2:])
    else:
        raise SystemExit(__doc__)
