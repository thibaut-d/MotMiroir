"""Verdict des images élogieuses (« puits de science ») ajoutées à la liste d'éloges, contre le modèle en ligne, s5.

Usage : python -m entrainement.controle_images vus | neuf SORTIE.json
Règle : docs/superpowers/specs/2026-12-29-images-elogieuses-design.md. Contrôle ouvert une seule fois. « vus » : textes du dépôt, déjà ouverts.
"""
import json
import sys
from pathlib import Path

from entrainement.controle_injures import LIVRE
from entrainement.eloges import elogieuse, lire
from entrainement.inference import analyser, charger_modele

NEUF = Path("donnees/v1/controle-saisies6/controle.jsonl")
NOMMEES = ("tu est un puit de sciences ?", "Tu es un puits de science.")


def modeles():
    m = charger_modele(LIVRE)
    return m, {**m, "eloges": lire()}


def colore(m, t):
    return analyser(m, t, "non_precise")["teinte"] != "aucune"


def vus():
    """Tout texte du dépôt dont la liste change la réponse : [(texte, avant, après)]."""
    a, b = modeles()
    textes = set()
    for f in sorted(Path("donnees/v1").rglob("*.jsonl")):
        if "controle-saisies6" not in f.parts:
            textes.update(t for t in (json.loads(l).get("texte") for l in f.read_text(encoding="utf-8").splitlines() if l.strip()) if t)
    # Seules les images diffèrent : inutile d'analyser le reste.
    changes = [t for t in sorted(textes) if elogieuse(t, a) != elogieuse(t, b)]
    return len(textes), [(t, colore(a, t), colore(b, t)) for t in changes]


def neuf(phrases):
    a, b = modeles()
    r = {}
    for e in phrases:
        for g in (e["attendu"], e["famille"]):
            x = r.setdefault(g, {"total": 0, "en ligne": 0, "avec images": 0, "levees": 0})
            avant, apres = colore(a, e["texte"]), colore(b, e["texte"])
            for k, v in (("total", 1), ("en ligne", avant), ("avec images", apres), ("levees", avant and not apres)):
                x[k] += v
    return r


def conditions(r, reponses):
    i, d = r["innocent"], r["desagreable"]
    return {"1 innocentes ≤ 2/3 de s5": i["avec images"] <= i["en ligne"] * 2 / 3, "2 attaques levées ≤ 2": d["levees"] <= 2,
            "4 phrases nommées sans couleur": not any(reponses.values())}


def main(action, sortie=None):
    if action == "vus":
        n, l = vus()
        print(n, "textes ;", len(l), "réponses changées")
        for x in l:
            print(x)
        return
    if Path(sortie).exists():
        raise SystemExit("contrôle déjà ouvert")
    r = neuf([e for e in map(json.loads, NEUF.read_text(encoding="utf-8").splitlines()) if not e["rejets"]])
    r["conditions"] = conditions(r, {t: colore(modeles()[1], t) for t in NOMMEES})
    Path(sortie).write_text(json.dumps(r, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(r, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main(*sys.argv[1:])
