"""Contrôle local sans impression des phrases. Bibliothèque standard uniquement."""
import argparse
from collections import Counter
import csv
from hashlib import sha256
import io
import json
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]
FICHIER = "sereniiti-sentences-0.0.2-20210725-170331.csv"
HISTORIQUE = RACINE / "archives-locales" / "drive" / "Sereniiti" / "AI" / FICHIER
DEMO = RACINE / "tests" / "exemple.csv"


def audit(path):
    data = path.read_bytes()
    reader = csv.DictReader(io.StringIO(data.decode("utf-8-sig"), newline=""))
    fields = reader.fieldnames or []
    if not {"fr", "rating"} <= set(fields):
        raise ValueError("Colonnes fr et rating requises")
    phrases = {}
    counts = Counter()
    lignes = vides = invalides = 0
    for row in reader:
        lignes += 1
        if None in row or None in row.values():
            raise ValueError(f"Colonnes décalées dans l’enregistrement {lignes}")
        texte = row["fr"].strip().casefold()
        note = row["rating"].strip()
        if note in {"0", "1", "2", "3", "4", "5"}:
            counts[note] += 1
        else:
            invalides += 1
        if texte:
            phrases.setdefault(texte, set()).add(note)
        else:
            vides += 1
    return {
        "sha256": sha256(data).hexdigest(),
        "colonnes": len(fields),
        "lignes": lignes,
        "fr_non_vides": lignes - vides,
        "fr_distinctes": len(phrases),
        "occurrences_fr_en_double": lignes - vides - len(phrases),
        "groupes_notes_divergentes": sum(len(notes) > 1 for notes in phrases.values()),
        "notes_par_valeur": dict(sorted(counts.items())),
        "notes_hors_echelle_ou_vides": invalides,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path, nargs="?")
    parser.add_argument("--demo", action="store_true")
    args = parser.parse_args()
    if args.demo and args.csv:
        parser.error("Choisir --demo ou un chemin de CSV")
    fichier = DEMO if args.demo else (args.csv or HISTORIQUE)
    if not fichier.is_file():
        parser.error("CSV absent. Indiquer son chemin ou utiliser --demo.")
    try:
        print(json.dumps(audit(fichier), indent=2))
    except (ValueError, csv.Error, OSError) as exc:
        parser.error(str(exc))
