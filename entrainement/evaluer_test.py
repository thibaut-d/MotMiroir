"""Mesure unique du modèle exporté sur le jeu test gelé et sur les six cas fictifs.

Usage : python -m entrainement.evaluer_test donnees/v1/base.jsonl app/modele-donnees.js \
            entrainement/resultats-test.json

À ne lancer qu'une fois le modèle figé : rien ici ne doit servir à le régler.
"""
import gzip
import json
import sys
import time
from pathlib import Path

from entrainement.donnees import exemples
from entrainement.entrainer import evaluer
from entrainement.inference import analyser, charger_modele

CAS = Path(__file__).resolve().parent.parent / "tests" / "cas-fr.json"


def main(base, chemin_modele, sortie):
    modele = charger_modele(chemin_modele)
    test = [e for e in exemples(base) if e["split"] == "test"]
    mesures = evaluer(modele, test)
    cas = []
    for c in json.loads(CAS.read_text(encoding="utf-8")):
        r = analyser(modele, c["texte"], "non_precise")
        cas.append({"texte": c["texte"], "intervenir": c["intervenir"],
                    "teinte": r["teinte"], "criteres": r["criteres"], "familles": r["familles"],
                    "juste": (r["teinte"] != "aucune") == c["intervenir"]})
    brut = Path(chemin_modele).read_bytes()
    debut = time.perf_counter()
    for e in test:
        analyser(modele, e["texte"], e["registre"])
    ms = (time.perf_counter() - debut) * 1000 / len(test)
    rapport = {"version": modele["version"], "test": mesures,
               "messages_test": len({e["message"] for e in test}),
               "cas_fictifs": cas,
               "taille": {"octets": len(brut), "gzip": len(gzip.compress(brut, 9))},
               "latence_python_ms": round(ms, 3)}
    with open(sortie, "w", encoding="utf-8", newline="\n") as f:
        json.dump(rapport, f, ensure_ascii=False, indent=1)
        f.write("\n")
    print(json.dumps({k: v for k, v in mesures.items() if k != "tetes"}, ensure_ascii=False))
    print("cas justes", sum(c["juste"] for c in cas), "/", len(cas))


if __name__ == "__main__":
    main(*sys.argv[1:4])
