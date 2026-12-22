"""Complément de la base : mélange pour l'annotation à l'aveugle, puis tri.

Usage :
  python -m outils.complement melanger
  python -m outils.complement retenir

Règle : docs/superpowers/specs/2026-12-23-complement-base-design.md. Le mélange contient des phrases
du corpus historique : il reste dans archives-locales/. Aucune phrase n'est affichée.
"""
import json
import random
import sys
from collections import Counter
from pathlib import Path

from entrainement.donnees import FAMILLES_ROUGES
from outils.corpus_historique import DOSSIER as CORPUS
from outils.corpus_historique import proches
from outils.phrases_courtes import forme

PUBLIC, PRIVE = Path("donnees/v1/complement"), Path("archives-locales/complement")
REDACTIONS = ("redaction-1.json", "redaction-2.json", "redaction-controle.json")
GRAINE, LOTS, PAR_GROUPE = 2032, 5, 100


def melanger(redactions, corpus, par_groupe=PAR_GROUPE, graine=GRAINE):
    """(phrases à annoter, clé, corpus aux usages mis à jour)."""
    hasard, corpus = random.Random(graine), [dict(p) for p in corpus]
    libres = [p for p in corpus if p["usage"] == "apprentissage"]
    tirees = [p for g in ("blessante", "anodine") for p in hasard.sample([p for p in libres if p["groupe"] == g], par_groupe)]
    for p in tirees:
        p["usage"] = "controle-2"
    controle_fictif = redactions["redaction-controle.json"]
    exclues = proches([p for p in corpus if p["usage"] in ("apprentissage", "verification")], tirees + controle_fictif)
    for p in corpus:
        if p["id"] in exclues and p["usage"] == "apprentissage":
            p["usage"] = "exclue"
        elif p["id"] in exclues and p["usage"] == "verification":
            p["exclue"] = True
    phrases = [{**p, "source": nom, "usage": "controle" if "controle" in nom else "apprentissage"}
               for nom, lot in redactions.items() for p in lot]
    phrases += [{"id": p["id"], "type": "corpus", "groupe": p["groupe"], "registre": "non_precise", "texte": p["texte"],
                 "source": "corpus", "usage": "controle"} for p in tirees]
    hasard.shuffle(phrases)
    cle = [{**p, "id": i, "origine": p["id"]} for i, p in enumerate(phrases, 1)]
    return [{c: p[c] for c in ("id", "registre", "texte")} for p in cle], cle, corpus


def retenir(cle, annotations):
    """Une ligne par phrase, avec ses raisons de rejet."""
    notes = {a["id"]: a for a in annotations}
    if set(notes) != {p["id"] for p in cle} or len(notes) != len(annotations):
        raise ValueError("annotations manquantes, en double ou en trop")
    apprentissage = [p for p in cle if p["usage"] == "apprentissage"]
    trop_proches = proches(apprentissage, [p for p in cle if p["usage"] == "controle"])
    vues, lignes = set(), []
    for p in cle:
        a, f, rejets = notes[p["id"]], forme(p["texte"]), []
        rouge = any(c[0] in FAMILLES_ROUGES for c in a["criteres"])
        if (p["groupe"] == "blessante" and not rouge) or (p["groupe"] == "anodine" and a["criteres"]):
            rejets.append("désaccord")
        if p["id"] in trop_proches:
            rejets.append("proche du contrôle")
        if f in vues:
            rejets.append("doublon")
        vues.add(f)
        lignes.append({**p, "consensus": {"criteres": a["criteres"], "atouts": a.get("atouts", {})}, "rejets": rejets})
    return lignes


def _lire(chemin):
    return json.loads(chemin.read_text(encoding="utf-8"))


def _ecrire(chemin, valeur, lignes=False):
    chemin.parent.mkdir(parents=True, exist_ok=True)
    texte = "\n".join(json.dumps(v, ensure_ascii=False) for v in valeur) if lignes else json.dumps(valeur, ensure_ascii=False, indent=1)
    chemin.write_text(texte + "\n", encoding="utf-8", newline="\n")


def main(action):
    if action == "melanger":
        if (PRIVE / "cle.json").exists():
            raise SystemExit("déjà mélangé : les contrôles sont tirés une seule fois")
        a_annoter, cle, corpus = melanger({n: _lire(PUBLIC / n) for n in REDACTIONS}, _lire(CORPUS / "phrases.json"))
        _ecrire(PRIVE / "corpus.json", corpus)
        _ecrire(PRIVE / "cle.json", cle)
        for k in range(LOTS):
            _ecrire(PRIVE / f"a-annoter-{k + 1}.json", a_annoter[k::LOTS])
        print(len(cle), "phrases", Counter((p["source"], p["groupe"]) for p in cle), Counter(p["usage"] for p in corpus),
              [len(a_annoter[k::LOTS]) for k in range(LOTS)])
    elif action == "retenir":
        lignes = retenir(_lire(PRIVE / "cle.json"), [a for k in range(LOTS) for a in _lire(PRIVE / f"annotations-{k + 1}.json")])
        for nom, dossier, garde in (("apprentissage", PUBLIC, lambda l: l["usage"] == "apprentissage"),
                                    ("controle", PUBLIC, lambda l: l["usage"] == "controle" and l["source"] != "corpus"),
                                    ("controle-historique", PRIVE, lambda l: l["source"] == "corpus")):
            s = [l for l in lignes if garde(l)]
            _ecrire(dossier / f"{nom}.jsonl", s, lignes=True)
            print(nom, "retenues", dict(Counter((l["type"], l["groupe"]) for l in s if not l["rejets"])),
                  "rejets", dict(Counter((l["type"], l["groupe"], r) for l in s for r in l["rejets"])))
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main(*sys.argv[1:])
