"""Le modèle nomme-t-il le bon problème ? Décomptes par type, jamais les phrases.

Usage : python -m entrainement.mesure_nommer mesure | controle SORTIE.json EN_LIGNE.js VARIANTE.js [VARIANTE.js …]

Règle : docs/superpowers/specs/2026-12-23-nommer-experience-propositions-design.md, conditions 3 à 7.
Le contrôle ne s'ouvre qu'une fois, pour une seule variante.
"""
import json
import sys
from pathlib import Path

from entrainement.decision import verdict_accuse, verdict_ancien, verdict_justesse, verdict_nommer
from entrainement.inference import analyser, charger_modele
from entrainement.mesure_cible import compter_types

C = Path("donnees/v1/complement")
LOTS = ("recours", "parle")


def lire(lot, jeu):
    """Phrases retenues d'un jeu, avec les critères notés à l'aveugle."""
    notes = {a["id"]: a["criteres"] for f in sorted((C / lot).glob("annotations-?.json"))
             for a in json.loads(f.read_text(encoding="utf-8"))}
    lignes = [json.loads(l) for l in (C / lot / f"{jeu}.jsonl").read_text(encoding="utf-8").splitlines()]
    return [{**l, "notes": notes[l["id"]]} for l in lignes if not l["rejets"]]


def compter(modele, lignes):
    n = {"affiches": [0, 0], "accuse": [0, 0]}  # accuse : A1 ou A2 affichés à tort, sur ceux affichés
    for l in lignes:
        r = analyser(modele, l["texte"], "non_precise")
        c = n.setdefault(l["type"], [0, 0, 0])
        c[0] += r["teinte"] != "aucune"
        c[1] += l["type"] in r["criteres"]
        c[2] += 1
        n["affiches"][0] += len(set(r["criteres"]) & set(l["notes"]))
        n["affiches"][1] += len(r["criteres"])
        accuse = {"A1", "A2"} & set(r["criteres"])
        n["accuse"][0] += len(accuse - set(l["notes"]))
        n["accuse"][1] += len(accuse)
    return dict(sorted(n.items()))


def main(jeu, sortie, reference, *variantes):
    if jeu not in ("mesure", "controle") or (jeu == "controle" and (len(variantes) != 1 or Path(sortie).exists())):
        raise SystemExit(__doc__)
    lots = {lot: lire(lot, jeu) for lot in LOTS}
    if jeu == "controle":
        lots = {"reunis": [l for v in lots.values() for l in v]}
    else:
        lots["reunis"] = [l for v in lots.values() for l in v]
        ancien = [json.loads(l) for l in (C / "cible/mesure.jsonl").read_text(encoding="utf-8").splitlines()]
    en_ligne = charger_modele(reference)
    ref = {lot: compter(en_ligne, l) for lot, l in lots.items()}
    r = {"reference": ref}
    for v in variantes:
        m = charger_modele(v)
        n = {lot: compter(m, l) for lot, l in lots.items()}
        verdicts = {lot: verdict_nommer(ref[lot], n[lot]) for lot in lots if jeu == "controle" or lot != "reunis"}
        verdicts["accuse"] = verdict_accuse(ref["reunis"], n["reunis"])
        verdicts["justesse"] = verdict_justesse(ref["reunis"], n["reunis"])
        if jeu == "mesure":
            a, b = compter_types(en_ligne, ancien), compter_types(m, ancien)
            ref["ancien"], n["ancien"] = a, b
            verdicts["ancien"] = verdict_ancien(a, b)
        r[Path(v).stem] = {"types": n, "verdicts": verdicts,
                           "accepte": all(all(x.values()) if isinstance(x, dict) else x for x in verdicts.values())}
    Path(sortie).write_text(json.dumps(r, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    for nom, v in r.items():
        print(nom, json.dumps(v, ensure_ascii=False))


if __name__ == "__main__":
    main(*sys.argv[1:])
