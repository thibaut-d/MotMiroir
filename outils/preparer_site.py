"""Vérifie que la démo est prête, puis copie la page dans dist/.

Usage : python -m outils.preparer_site
"""
import gzip
import json
import re
import shutil
from pathlib import Path

from entrainement.inference import analyser, charger_modele, decouper
from outils import preparer_langue
from serveur.consigne import ReponseInvalide, controler

RACINE = Path(__file__).resolve().parent.parent
APP = RACINE / "app"
ECARTES = {"parite.html", "parite-attendu.js"}


def lire_js(chemin):
    """Valeur JSON d'un fichier « window.NOM = …; »."""
    texte = chemin.read_text(encoding="utf-8")
    return json.loads(re.search(r"^window\.\w+ = (.*);\s*$", texte, re.S | re.M).group(1))


_modele = None


def demande_de(texte, registre):
    """La même demande que app/avis.js pour ce texte ; tests/test_avis_js.py compare les deux."""
    global _modele
    _modele = _modele or charger_modele(APP / "modele-donnees.js")
    phrases = []
    for n, phrase in enumerate(decouper(texte), 1):
        a = analyser(_modele, phrase, registre)
        codes = sorted(a["criteres"])
        signale = codes + [f for f in a["familles"] if not any(c[0] == f for c in codes)]
        phrases.append({"n": n, "texte": phrase,
                        "signale": signale or (["rouge"] if a["teinte"] != "aucune" else [])})
    return {"registre": registre, "phrases": phrases}


def verifier(exemples, mesures):
    problemes = []
    for e in exemples:
        avis = e["avis"]
        if not avis:
            problemes.append(f"{e['id']} : pas d'avis enregistré")
        elif "simul" in avis["modele"]:
            problemes.append(f"{e['id']} : avis simulé")
        elif avis["demande"] != demande_de(e["texte"], e["registre"]):
            problemes.append(f"{e['id']} : l'avis porte sur un autre texte ou un autre modèle")
        else:
            try:
                controler(avis["reponse"], avis["demande"])
            except ReponseInvalide as erreur:
                problemes.append(f"{e['id']} : avis invalide ({erreur})")
    if not mesures["cout_moyen"]:
        problemes.append("coût moyen non mesuré")
    return problemes


def preparer(app=APP, dist=RACINE / "dist"):
    problemes = verifier(lire_js(app / "exemples.js"), lire_js(app / "mesures.js"))
    if problemes:
        raise SystemExit("La démo n'est pas prête :\n- " + "\n- ".join(problemes))
    shutil.rmtree(dist, ignore_errors=True)
    shutil.copytree(app, dist, ignore=shutil.ignore_patterns(*ECARTES))
    # Compressés d'avance au niveau maximal : Caddy, à la volée, donne un modèle plus lourd de 8 %.
    for f in [f for f in dist.rglob("*") if f.suffix in {".html", ".js", ".css", ".mjs", ".json", ".onnx", ".wasm"}]:
        f.with_name(f.name + ".gz").write_bytes(gzip.compress(f.read_bytes(), 9, mtime=0))
    return dist


if __name__ == "__main__":
    manque = preparer_langue.problemes()
    if manque:
        raise SystemExit("Modèle de langue à installer (outils/preparer_langue.py) :\n- " + "\n- ".join(manque))
    print(f"Prêt : {preparer()}")
