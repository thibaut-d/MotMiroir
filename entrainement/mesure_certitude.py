"""Règle d'affichage « un critère très probable se passe de confirmation », mesurée sur le modèle en ligne.

Usage : python -m entrainement.mesure_certitude SORTIE.json   (25 plis, puis les deux jeux de mesure)
        python -m entrainement.mesure_certitude --controle SEUIL SORTIE.json   (contrôle neuf, une seule fois)

Règle : docs/superpowers/specs/2026-12-23-menaces-grossieretes-design.md. N'affiche que des décomptes.
"""
import os

os.environ.setdefault("OMP_NUM_THREADS", "1")

import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from entrainement.decision import EN_LIGNE, LEGERES, intervalle
from entrainement.donnees import ajoutees, courtes_retenues, exemples, historiques, variantes_llm
from entrainement.entrainer import ajuster, elaguer, evaluer
from entrainement.inference import analyser, charger_modele
from entrainement.validation_croisee import REGLAGES, donnees_du_pli, plis

SEUILS = (None, 0.8, 0.7)
V1, C, PRIVE = "donnees/v1/", "donnees/v1/complement/", "archives-locales/complement/"


def pli(n):
    exs = [e for e in exemples(V1 + "base.jsonl") if e["split"] != "test"]
    apprentissage, _ = plis({e["message"] for e in exs})[n]
    originaux, donnees, evaluation = donnees_du_pli(
        exs, apprentissage, EN_LIGNE, variantes_llm(V1 + "augmentation/positifs/positifs.jsonl"), n,
        historique=historiques(PRIVE + "corpus.json", V1 + "historique/bilan.json"),
        complement=courtes_retenues(C + "apprentissage.jsonl", "complement"), ajout=ajoutees(C + "ajout/apprentissage.jsonl"),
        cible=ajoutees(C + "cible/apprentissage.jsonl", "cible"), polies=ajoutees(C + "cible2/apprentissage.jsonl", "polie"))
    modele, _ = ajuster(originaux, donnees, evaluation, graine=1, **REGLAGES)
    modele = elaguer(modele, *LEGERES[EN_LIGNE])
    sortie = {}
    for s in SEUILS:
        m = evaluer(modele, evaluation, certitude=s)
        sortie[str(s)] = {"objectif": (m["rouge_f1"] + m["familles_f1_macro"]) / 2, "rappel": m["rouge_rappel"],
                          "precision": m["rouge_precision"], "fausses_alertes": m["fausses_alertes_sans_probleme"]}
    return sortie


def compter(modele, chemin, seuil):
    n = {}
    for l in map(json.loads, Path(chemin).read_text(encoding="utf-8").splitlines()):
        if not l["rejets"]:
            c = n.setdefault(l["type"], [0, 0])
            c[0] += analyser(modele, l["texte"], "non_precise", certitude=seuil)["teinte"] != "aucune"
            c[1] += 1
    return dict(sorted(n.items()))


def main(args):
    modele = charger_modele("app/modele-donnees.js")
    if args[0] == "--controle":
        r = {str(s): compter(modele, C + "recours/controle.jsonl", s) for s in (None, float(args[1]))}
    else:
        with ProcessPoolExecutor(11) as e:
            mesures = list(e.map(pli, range(25)))
        r = {"plis": {}}
        for s in map(str, SEUILS):
            r["plis"][s] = {c: round(sum(m[s][c] for m in mesures) / 25, 4) for c in mesures[0][s]}
            if s != "None":
                r["plis"][s]["ecarts"] = {c: [round(x, 4) for x in intervalle([m[s][c] - m["None"][c] for m in mesures])]
                                          for c in mesures[0][s]}
        for nom, f in (("ancien jeu", "cible/mesure.jsonl"), ("nouveau jeu", "recours/mesure.jsonl")):
            r[nom] = {str(s): compter(modele, C + f, s) for s in SEUILS}
    Path(args[-1]).write_text(json.dumps(r, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(r, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main(sys.argv[1:])
