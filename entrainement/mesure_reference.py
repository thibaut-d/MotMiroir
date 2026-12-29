"""Compare des modèles au modèle en ligne sur la base de référence. N'affiche que des décomptes.

Usage : python -m entrainement.mesure_reference SORTIE.json NOM=MODELE.js [NOM=MODELE.js …]
        python -m entrainement.mesure_reference --sur BASE.jsonl SORTIE.json NOM=MODELE.js   (une autre base de test, mêmes calculs)
        python -m entrainement.mesure_reference --livre   (décompte du modèle livré seul, cité par le site)
Règle : docs/superpowers/specs/2026-12-24-base-reference-design.md
"""
import gzip
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
from scipy.stats import binomtest

from entrainement.donnees import FAMILLES_ROUGES
from entrainement.inference import analyser, charger_modele
from entrainement.pretraitement import traits

REFERENCE, LIVRE = "donnees/v1/reference/reference.jsonl", "app/modele-donnees.js"
MESURE_LIVRE = "entrainement/mesure-livre.json"
MARGE, TIRAGES, OCTETS = -0.02, 4000, 1.5e6


def observer(modele, phrases, traits_de=traits):
    """Une ligne par phrase : colorée, bien nommée."""
    r = [analyser(modele, p["texte"], p["registre"], traits_de) for p in phrases]
    return np.array([[x["teinte"] != "aucune", bool(set(x["criteres"]) & set(p["criteres"]))] for x, p in zip(r, phrases)], dtype=float)


def classes(phrases):
    """{critère: numéros des phrases à problème qui le portent}, familles colorées seulement."""
    sortie = {}
    for i, p in enumerate(phrases):
        if p["statut"] == "probleme":
            for c in p["criteres"]:
                if c[0] in FAMILLES_ROUGES:
                    sortie.setdefault(c, []).append(i)
    return {c: np.array(v) for c, v in sorted(sortie.items())}


def poids_par_classe(phrases):
    """Poids tels que la somme sur les phrases à problème soit la moyenne des moyennes par critère."""
    w = np.zeros(len(phrases))
    groupes = classes(phrases)
    for v in groupes.values():
        w[v] += 1 / len(v) / len(groupes)
    return w


def comparer(phrases, ref, nouveau, graine=11):
    statut = np.array([p["statut"] for p in phrases])
    pb, an, w = np.flatnonzero(statut == "probleme"), np.flatnonzero(statut == "anodine"), poids_par_classe(phrases)
    d, g = nouveau - ref, np.random.default_rng(graine)

    def mesures(i, j):
        p = w[i] / w[i].sum()
        rep, nom, fa = float(d[i, 0] @ p), float(d[i, 1] @ p), float(d[j, 0].mean())
        return rep - fa, rep, nom, fa
    point = mesures(pb, an)
    tirages = np.array([mesures(g.choice(pb, len(pb)), g.choice(an, len(an))) for _ in range(TIRAGES)])
    bas, haut = np.quantile(tirages, [0.025, 0.975], axis=0)
    ecarts = {n: [round(float(x), 4) for x in (point[k], bas[k], haut[k])] for k, n in enumerate(("note", "reperees", "nommees", "anodines_colorees"))}
    p_valeurs = {}
    for c, i in classes(phrases).items():
        plus, moins = int((d[i, 0] > 0).sum()), int((d[i, 0] < 0).sum())
        p_valeurs[c] = float(binomtest(moins, plus + moins, 0.5, alternative="greater").pvalue) if plus + moins else 1.0
    reculs, m = [], len(p_valeurs)
    for rang, (c, p) in enumerate(sorted(p_valeurs.items(), key=lambda x: x[1])):
        if p > 0.05 / (m - rang):
            break
        reculs.append(c)
    conditions = {"note": point[0] > 0 and bas[0] >= MARGE, "sans recul net": bool(haut[1] >= 0 and haut[2] >= 0 and bas[3] <= 0), "criteres": not reculs}
    return {"ecarts": ecarts, "criteres_en_recul_net": reculs, "conditions": {c: bool(v) for c, v in conditions.items()}}


def decompte(phrases, o):
    statut = np.array([p["statut"] for p in phrases])
    groupe = np.array([p["groupe"] for p in phrases])
    pb, w = statut == "probleme", poids_par_classe(phrases)
    an = statut == "anodine"
    def part(masque, k=0):
        return [int(o[masque, k].sum()), int(masque.sum())]
    return {"reperees": part(pb), "nommees": part(pb, 1), "reperees_moyenne_des_criteres": round(float(o[pb, 0] @ w[pb]), 4), "nommees_moyenne_des_criteres": round(float(o[pb, 1] @ w[pb]), 4),
            "anodines_colorees": part(an), "voisines": part(an & (groupe == "voisine")), "ordinaires": part(an & (groupe == "ordinaire")),
            "effacees_colorees": part(statut == "effacee"), "effacees_nommees": part(statut == "effacee", 1),
            "criteres": {c: [int(o[i, 0].sum()), int(o[i, 1].sum()), len(i)] for c, i in classes(phrases).items()}}


def lire(base=REFERENCE):
    return [p for p in map(json.loads, Path(base).read_text(encoding="utf-8").splitlines()) if not p["rejets"]]


def mesurer_livre():
    """Décompte du modèle livré : noms affichés à raison, et contrôles déjà ouverts, pour information seulement."""
    from entrainement import mesure_nommer as mn
    from entrainement.controle_courtes import compter as compter_controle
    def lignes(chemin):
        return [json.loads(l) for l in Path(chemin).read_text(encoding="utf-8").splitlines()]
    phrases, modele = lire(), charger_modele(LIVRE)
    r = decompte(phrases, observer(modele, phrases))
    vus = [(set(analyser(modele, p["texte"], p["registre"])["criteres"]), set(p["criteres"])) for p in phrases]
    r = {"modele": hashlib.sha256(Path(LIVRE).read_bytes()).hexdigest()[:16], **r,
         "sans_destinataire": decompte(phrases, observer(modele, [{**p, "registre": "non_precise"} for p in phrases])),
         "affiches": [sum(len(a & b) for a, b in vus), sum(len(a) for a, _ in vus)],
         "anciens_controles": {"corpus de 2021": compter_controle(modele, lignes("archives-locales/complement/controle-historique.jsonl"), "non_precise"),
                               "questions et longues phrases": compter_controle(modele, lignes("donnees/v1/complement/controle.jsonl"), "non_precise"),
                               "français parlé": mn.compter(modele, [l for lot in mn.LOTS for l in mn.lire(lot, "controle")])}}
    Path(MESURE_LIVRE).write_text(json.dumps(r, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(r, ensure_ascii=False))


def main(sortie, *modeles):
    if sortie == "--livre":
        return mesurer_livre()
    base = REFERENCE
    if sortie == "--sur":
        base, sortie, *modeles = modeles
    phrases = lire(base)
    chemins = {"en ligne": LIVRE, **dict(m.split("=", 1) for m in modeles)}
    vues = {n: observer(charger_modele(f), phrases) for n, f in chemins.items()}
    r = {n: {"octets": len(gzip.compress(Path(f).read_bytes(), 9)), "seuil": charger_modele(f)["tetes"]["rouge"]["seuil"], **decompte(phrases, vues[n])} for n, f in chemins.items()}
    for n in list(chemins)[1:]:
        r[n].update(comparer(phrases, vues["en ligne"], vues[n]))
        r[n]["conditions"]["poids"] = r[n]["octets"] <= OCTETS
    Path(sortie).write_text(json.dumps(r, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    for n, x in r.items():
        print("==", n, json.dumps(x, ensure_ascii=False))


if __name__ == "__main__":
    main(*sys.argv[1:])
