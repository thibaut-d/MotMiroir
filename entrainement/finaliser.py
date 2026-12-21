"""Modèle final : la variante retenue par la validation croisée, ajustée sur tous
les messages hors test gelé, avec les mêmes réglages.

Usage : python -m entrainement.finaliser BASE.jsonl POSITIFS.jsonl VALIDATION.json SORTIE.js [PAIRES.jsonl]
"""
import json
import sys
from pathlib import Path

from entrainement.donnees import exemples, paires_retenues, variantes_llm
from entrainement.entrainer import ELAGAGE, ajuster, elaguer, exporter
from entrainement.validation_croisee import REGLAGES, donnees_du_pli


def finaliser(base, positifs, validation, sortie, paires=None):
    retenu = json.loads(Path(validation).read_text(encoding="utf-8"))["decision"]["retenu"]
    if retenu is None:
        raise ValueError("aucune variante retenue : le nettoyage v2 a été rejeté")
    exs = [e for e in exemples(base) if e["split"] != "test"]
    messages = {e["message"] for e in exs}
    originaux, donnees, _ = donnees_du_pli(exs, messages, retenu, variantes_llm(positifs), 0,
                                            paires_retenues(paires) if paires else ())
    # Seuils fixes : val ne sert qu'au contrôle des probabilités, une phrase suffit.
    modele, _ = ajuster(originaux, donnees, originaux[:1], graine=1, **REGLAGES)
    modele["version"] = f"base-v1/{retenu}/{len(messages)}-messages/" + modele["version"]
    modele = elaguer(modele, ELAGAGE)
    exporter(modele, sortie)
    return modele


if __name__ == "__main__":
    m = finaliser(*sys.argv[1:6])
    print(m["version"], len(m["traits"]), "traits,", len(m["tetes"]), "têtes")
