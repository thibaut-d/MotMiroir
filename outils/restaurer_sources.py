"""Récupère les révisions d'origine avec les accès GitHub de l'utilisateur."""
import json
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
ARCHIVES = ROOT / "archives-locales" / "github"


def main():
    revisions = json.loads((ROOT / "docs" / "revisions-sources.json").read_text(encoding="utf-8"))
    errors = 0
    for name, revision in revisions.items():
        if not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_.-]*", name):
            raise ValueError("Nom de dépôt invalide")
        if revision != "empty" and not re.fullmatch(r"[0-9a-f]{40}", revision):
            raise ValueError("Révision invalide")
        path = ARCHIVES / name
        if path.exists():
            print(f"{name} déjà présent, laissé intact")
            continue
        if revision == "empty":
            print(f"{name} vide lors de la reprise, ignoré")
            continue
        owner = "thibaut-d" if name == "Bert-in-React-Native-with-TensorFlow.js" else "Sereniiti"
        ARCHIVES.mkdir(parents=True, exist_ok=True)
        try:
            subprocess.run(["git", "clone", "--no-checkout", f"git@github.com:{owner}/{name}.git", str(path)], check=True)
            subprocess.run(["git", "-C", str(path), "checkout", "--detach", revision], check=True)
        except subprocess.CalledProcessError:
            print(f"Échec pour {name}. Vérifier les accès et le clone local avant de recommencer.", file=sys.stderr)
            errors += 1
    return int(errors > 0)


if __name__ == "__main__":
    sys.exit(main())
