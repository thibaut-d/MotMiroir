"""Installe dans app/langue/ les gros fichiers du modèle de langue, qui ne sont pas dans Git, et vérifie leurs empreintes.

Usage : python -m outils.preparer_langue LIVRABLE MOTEUR
LIVRABLE : dossier du modèle, langue.onnx (entrainement/langue_francaise.py), jetons.json et tetes.json ; MOTEUR : dossier dist du paquet npm onnxruntime-web 1.31.1.
Après un changement voulu de modèle ou de moteur : mettre les empreintes à jour ici, puis refaire le banc (entrainement/banc.py).
"""
import hashlib
import shutil
import sys
from pathlib import Path

LANGUE = Path(__file__).resolve().parent.parent / "app" / "langue"
EMPREINTES = {
    "langue.onnx": "5132ef5f1133f3c3a0946a9a11d82f680da59b2515c64d98ac942b4c7c51056a",
    "jetons.json": "9a73847b1816a4ba8f99a11e602fc983d717b3cc393696239b2a57d32adbedca",
    "tetes.json": "5fed7975fdf596abc6d08002420b973e2ad17f233198dbbdc45efcf6c6e110d9",
    "ort.wasm.bundle.min.mjs": "51bd7168175767324ab0acfcfc4ca94a096a3826e3ebac9ccc4f195eb865f8dd",
    "ort-wasm-simd-threaded.wasm": "4b884c203b0fa48d057be3332c65513ff85aa3c5bddd6946acc0fab7ecda001d",
}


def empreinte(chemin):
    return hashlib.sha256(Path(chemin).read_bytes()).hexdigest()


def problemes(dossier=LANGUE):
    """Fichiers absents ou différents de ceux qui ont été mesurés."""
    return [f"langue/{nom} : {'absent' if not (Path(dossier) / nom).exists() else 'pas la version mesurée'}"
            for nom, attendue in EMPREINTES.items()
            if not (Path(dossier) / nom).exists() or empreinte(Path(dossier) / nom) != attendue]


def installer(livrable, moteur):
    for nom in EMPREINTES:
        source = Path(moteur) / nom if nom.startswith("ort") else Path(livrable) / nom
        shutil.copy(source, LANGUE / nom)


if __name__ == "__main__":
    installer(*sys.argv[1:3])
    print("\n".join(problemes()) or "Modèle de langue installé.")
