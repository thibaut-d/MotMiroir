"""Copie locale du site avec le petit modèle de langue, pour l'essayer avant toute décision d'adoption.

Usage : python -m outils.preparer_langue LIVRABLE MOTEUR SORTIE
LIVRABLE : dossier écrit par entrainement/langue.py, avec langue-navigateur.onnx ; MOTEUR : dossier dist du paquet npm onnxruntime-web.
Puis : python -m outils.servir_demo SORTIE
"""
import gzip
import json
import shutil
import sys
from pathlib import Path

from entrainement.langue import PART_DU_SAC
from outils.preparer_site import APP

MOTEUR = ("ort.wasm.bundle.min.mjs", "ort-wasm-simd-threaded.wasm")
MODELE = {"langue-navigateur.onnx": "langue.onnx", "jetons.json": "jetons.json", "tetes.json": "tetes.json"}
APPEL = '<script src="page.js" defer></script>'


def preparer(livrable, moteur, sortie):
    livrable, sortie = Path(livrable), Path(sortie)
    shutil.copytree(APP, sortie, dirs_exist_ok=True)
    for dossier, noms in ((moteur, dict(zip(MOTEUR, MOTEUR))), (livrable, MODELE)):
        for nom, servi in noms.items():
            shutil.copy(Path(dossier) / nom, sortie / "langue" / servi)
    r = json.loads((livrable / "reglage.json").read_text(encoding="utf-8"))["reglage"]
    reglage = {"part": PART_DU_SAC, "seuil": r["couleur"], "seuil_non_precise": r["couleur_non_precise"]}
    (sortie / "langue" / "reglage.js").write_text(f"window.MOTMIROIR_LANGUE = {json.dumps(reglage)};\n", encoding="utf-8", newline="\n")
    html = (APP / "index.html").read_text(encoding="utf-8")
    if html.count(APPEL) != 1:
        raise SystemExit("index.html a changé : appel de page.js introuvable")
    ajout = "".join(f'<script src="langue/{n}" defer></script>\n' for n in ("reglage.js", "client.js"))
    (sortie / "index.html").write_text(html.replace(APPEL, ajout + APPEL), encoding="utf-8", newline="\n")
    return {f.relative_to(sortie).as_posix(): len(gzip.compress(f.read_bytes(), 9))
            for f in [sortie / "modele-donnees.js", *sorted((sortie / "langue").iterdir())]}


if __name__ == "__main__":
    tailles = preparer(*sys.argv[1:4])
    for nom, octets in tailles.items():
        print(f"{nom:45} {octets / 1e6:6.2f} Mo compressés")
    print(f"{'total':45} {sum(tailles.values()) / 1e6:6.2f} Mo")
