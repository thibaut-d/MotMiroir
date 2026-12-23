"""Modèle final : la variante retenue par la validation croisée, ajustée sur tous
les messages hors test gelé, avec les mêmes réglages.

Usage : python -m entrainement.finaliser BASE.jsonl POSITIFS.jsonl VALIDATION.json SORTIE.js [--paires PAIRES.jsonl] [--courtes COURTES.jsonl]
            [--historique PHRASES.json --bilan BILAN.json] [--complement COMPLEMENT.jsonl --variante NOM] [--ajout AJOUT.jsonl] [--cible CIBLE.jsonl] [--polies POLIES.jsonl] [--recours RECOURS.jsonl] [--parlees PARLEES.jsonl]
"""
import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path

from entrainement.decision import AJOUTS, COMPLEMENTS, LEGERES, PARLEES, RECOURS
from entrainement.donnees import ajoutees, cibles, courtes_retenues, exemples, historiques, paires_retenues, variantes_llm
from entrainement.entrainer import ELAGAGE, ajuster, elaguer, exporter
from entrainement.validation_croisee import REGLAGES, donnees_du_pli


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


def finaliser(base, positifs, validation, sortie, paires=None, courtes=None, historique=None, bilan=None,
              complement=None, variante=None, ajout=None, cible=None, polies=None, recours=None, parlees=None, livre=None):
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
    exs = [e for e in exemples(base) if e["split"] != "test"]
    messages = {e["message"] for e in exs}
    originaux, donnees, _ = donnees_du_pli(exs, messages, retenu, variantes_llm(positifs), 0,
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
    modele, _ = ajuster(originaux, donnees, originaux[:1], graine=1, **REGLAGES)
    modele["version"] = f"base-v1/{retenu}/{len(messages)}-messages/" + modele["version"]
    modele = elaguer(modele, *LEGERES.get(retenu, (ELAGAGE,)))
    exporter(modele, sortie)
    if livre:
        empreinte = hashlib.sha256(Path(sortie).read_bytes()).hexdigest()[:16]
        texte = json.dumps({"modele": empreinte, **decrire(donnees, modele["version"])}, ensure_ascii=False, indent=1)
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
    m = finaliser(**vars(a.parse_args()), livre=LIVRE)
    print(m["version"], len(m["traits"]), "traits,", len(m["tetes"]), "têtes")
