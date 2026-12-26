"""Modèle final : la variante retenue par la validation croisée, ajustée sur tous
les messages hors test gelé, avec les mêmes réglages. Le seuil de couleur est
ensuite calibré sur les 25 plis (voir calibrage.py).

Usage : python -m entrainement.finaliser BASE.jsonl POSITIFS.jsonl VALIDATION.json SORTIE.js [--paires PAIRES.jsonl] [--courtes COURTES.jsonl]
            [--historique PHRASES.json --bilan BILAN.json] [--complement COMPLEMENT.jsonl --variante NOM] [--ajout AJOUT.jsonl] [--cible CIBLE.jsonl] [--polies POLIES.jsonl] [--recours RECOURS.jsonl] [--parlees PARLEES.jsonl]
"""
import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path

from entrainement.calibrage import au_seuil, calibrer, noter
from entrainement.decision import AJOUTS, COMPLEMENTS, LEGERES, PARLEES, RECOURS
from entrainement.donnees import ajoutees, cibles, courtes_retenues, exemples, historiques, paires_retenues, variantes_llm
from entrainement.entrainer import ELAGAGE, ajuster, elaguer, exporter
from entrainement.pretraitement import traits_v2
from entrainement.validation_croisee import REGLAGES, donnees_du_pli, plis


LIVRE = Path(__file__).with_name("livre.json")


def decrire(donnees, version):
    """Ce que le modèle livré a appris, par source : la page du cours cite ces chiffres."""
    sources = {}
    for e in donnees:
        debut = str(e["message"]).split("-")[0]
        nom = debut if not debut.isdigit() else "variante" if e.get("augmente") else "base"
        x = sources.setdefault(nom, {"phrases": 0, "poids": 0.0})
        x["phrases"] += 1
        x["poids"] += e.get("poids", 1.0)
    oui, connues = Counter(), Counter()
    for e in donnees:
        oui.update(cibles(e))
        connues.update(e.get("connus", ("*",)))
    completes = connues.pop("*", 0)
    return {"version": version, "sources": {n: {"phrases": x["phrases"], "poids": round(x["poids"], 1)} for n, x in sources.items()},
            "reponses": {t: {"oui": oui[t], "connues": connues[t] + completes} for t in sorted(oui)}}


def _apprendre(retenu, chemins, numero=None):
    """(modèle élagué, données, évaluation, nombre de messages). Avec un numéro, le pli correspondant est laissé de côté."""
    base, positifs, paires, courtes, historique, bilan, complement, ajout, cible, polies, recours, parlees = chemins
    exs = [e for e in exemples(base) if e["split"] != "test"]
    messages = {e["message"] for e in exs}
    if numero is not None:
        messages = plis(messages)[numero][0]
    originaux, donnees, evaluation = donnees_du_pli(exs, messages, retenu, variantes_llm(positifs), numero or 0,
                                            paires_retenues(paires) if paires else (),
                                            courtes_retenues(courtes) if courtes else (),
                                            historiques(historique, bilan) if historique else (),
                                            courtes_retenues(complement, "complement") if complement else (),
                                            ajoutees(ajout) if ajout else (),
                                            ajoutees(cible, "cible") if cible else (),
                                            ajoutees(polies, "polie") if polies else (),
                                            ajoutees(recours, "recours") if recours else (),
                                            ajoutees(parlees, "parlee") if parlees else ())
    # Seuils fixes : val ne sert qu'au contrôle des probabilités, une phrase suffit.
    modele, _ = ajuster(originaux, donnees, originaux[:1], graine=1, traits_de=traits_v2, **REGLAGES)
    return elaguer(modele, *LEGERES.get(retenu, (ELAGAGE,))), donnees, evaluation, len(messages)


def _noter_pli(retenu, chemins, numero):
    modele, _, evaluation, _ = _apprendre(retenu, chemins, numero)
    return noter(modele, evaluation, traits_v2)


def finaliser(base, positifs, validation, sortie, paires=None, courtes=None, historique=None, bilan=None,
              complement=None, variante=None, ajout=None, cible=None, polies=None, recours=None, parlees=None, livre=None, processus=10):
    retenu = json.loads(Path(validation).read_text(encoding="utf-8"))["decision"]["retenu"]
    if retenu is None:
        raise ValueError("aucune variante retenue : le nettoyage v2 a été rejeté")
    if courtes:
        if retenu != "N+llm":
            raise ValueError("les phrases courtes ont été mesurées avec N+llm seulement")
        retenu = "N+llm+courtes"
    if historique:
        if retenu != "N+llm" or not bilan:
            raise ValueError("le corpus historique a été mesuré avec N+llm seulement, et demande son bilan")
        retenu = "N+llm+historique"
    if complement:
        if retenu != "N+llm+historique" or variante not in (*COMPLEMENTS, *AJOUTS, *LEGERES, *RECOURS, *PARLEES):
            raise ValueError("le complément demande le corpus historique et le nom de sa variante")
        retenu = variante
    chemins = (base, positifs, paires, courtes, historique, bilan, complement, ajout, cible, polies, recours, parlees)
    modele, donnees, _, messages = _apprendre(retenu, chemins)
    calibrage = calibrer(_noter_pli, (retenu, chemins), processus)
    modele = au_seuil(modele, calibrage["seuil"])
    modele["version"] = f"base-v1/{retenu}/{messages}-messages/" + modele["version"]
    exporter(modele, sortie)
    if livre:
        empreinte = hashlib.sha256(Path(sortie).read_bytes()).hexdigest()[:16]
        texte = json.dumps({"modele": empreinte, "calibrage": calibrage, **decrire(donnees, modele["version"])}, ensure_ascii=False, indent=1)
        Path(livre).write_text(texte + "\n", encoding="utf-8", newline="\n")
    return modele


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    for nom in ("base", "positifs", "validation", "sortie"):
        a.add_argument(nom)
    a.add_argument("--paires")
    a.add_argument("--courtes")
    a.add_argument("--historique")
    a.add_argument("--bilan")
    a.add_argument("--complement")
    a.add_argument("--variante")
    a.add_argument("--ajout")
    a.add_argument("--cible")
    a.add_argument("--polies")
    a.add_argument("--recours")
    a.add_argument("--parlees")
    a.add_argument("--processus", type=int, default=10)
    m = finaliser(**vars(a.parse_args()), livre=LIVRE)
    print("seuil de couleur", m["tetes"]["rouge"]["seuil"])
    print(m["version"], len(m["traits"]), "traits,", len(m["tetes"]), "têtes")
