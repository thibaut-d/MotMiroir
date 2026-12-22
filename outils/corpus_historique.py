"""Corpus de 2021 : tri, tirage à annoter, vérification des correspondances.

Usage :
  python -m outils.corpus_historique preparer
  python -m outils.corpus_historique verifier

Règle : docs/superpowers/specs/2026-12-22-corpus-historique-design.md. Tout ce qui contient
des phrases reste dans archives-locales/, et rien n'en est affiché.
"""
import csv
import json
import random
import re
import sys
from collections import Counter
from pathlib import Path

from entrainement.donnees import FAMILLES_ROUGES
from outils.phrases_courtes import forme

SOURCE = Path("archives-locales/drive/Sereniiti/AI/sereniiti-sentences-0.0.2-20210725-170331.csv")
DOSSIER = Path("archives-locales/corpus-historique")
BASE = Path("donnees/v1/base.jsonl")
BILAN = Path("donnees/v1/historique/bilan.json")
CORRESPONDANCES = {"labelling": "A1", "comparison": "A5", "interpretation": "B2", "generalisation": "B3",
                   "reproach": "C1", "sacrifice": "C3", "unsolicited": "fam:D"}
PROBLEMES = set(CORRESPONDANCES) | {"morality", "provocation", "denial", "deserves", "unavailable", "demand"}
ECARTES = re.compile(r"\b(sexe|sexuel\w*|baise\w*|bais[eé]r?|suce\w*|bite|chatte|vagin|p[eé]nis|nichons?|seins?|fess[eé]es?|viol\w*|"
                     r"cunn?i\w*|jui[fv]\w*|arabes?|noirs?|n[eè]gres?|musulman\w*|islam\w*|gays?|p[eé]d[eé]s?|tapettes?|gouines?|"
                     r"lesbiennes?|homosexuel\w*|trans|handicap\w*|mongol\w*|autistes?|gitans?|chinois\w*|africain\w*|"
                     r"suicid\w*|nazis?|hitler|blancs)\b", re.I)
GRAINE, LOTS, PAR_ETIQUETTE, PAR_GROUPE = 2031, 3, 30, 100
SEUIL_TETE, SEUIL_STATUT, SEUIL_PROCHE = 0.6, 0.8, 0.8


def statut(note, etiquettes):
    problemes = PROBLEMES & set(etiquettes)
    if note in ("0", "1", "2") and problemes:
        return "blessante"
    if note in ("4", "5") and not problemes:
        return "anodine"
    return None


def trier(lignes, formes_base):
    """Phrases distinctes au statut net. Une forme répétée réunit ses étiquettes."""
    vues, conflits = {}, set()
    for l in lignes:
        texte, tips = l["fr"].strip(), [t for t in l["tips"].split(",") if t]
        f, s = forme(texte), statut(l["rating"], tips)
        if not f or f in formes_base or ECARTES.search(texte):
            continue
        if s is None:
            conflits.add(f)
        elif f not in vues:
            vues[f] = {"id": len(vues) + 1, "texte": texte, "groupe": s, "tips": sorted(set(tips))}
        elif vues[f]["groupe"] != s:
            conflits.add(f)
        else:
            vues[f]["tips"] = sorted(set(vues[f]["tips"]) | set(tips))
    return [p for f, p in vues.items() if f not in conflits]


def tirer(phrases, graine=GRAINE):
    """{id: usage} : d'abord le contrôle, puis la vérification, sans recouvrement."""
    hasard, usages = random.Random(graine), {}
    for groupe in ("blessante", "anodine"):
        for p in hasard.sample([p for p in phrases if p["groupe"] == groupe], PAR_GROUPE):
            usages[p["id"]] = "controle"
    for nom in [*CORRESPONDANCES, None]:
        libres = [p for p in phrases if p["id"] not in usages
                  and (nom in p["tips"] and p["groupe"] == "blessante" if nom else p["groupe"] == "anodine")]
        for p in hasard.sample(libres, min(PAR_ETIQUETTE, len(libres))):
            usages[p["id"]] = "verification"
    return usages


def proches(phrases, controle):
    """Identifiants des phrases dont les mots recouvrent ceux d'une phrase de contrôle."""
    mots = [set(forme(p["texte"]).split()) for p in controle]
    return {p["id"] for p in phrases
            if any(len(m & c) / len(m | c) >= SEUIL_PROCHE for m in [set(forme(p["texte"]).split())] for c in mots)}


def retrouvee(tete, criteres):
    return any(c[0] == tete[4:] for c in criteres) if tete.startswith("fam:") else tete in criteres


def verifier(phrases, notes):
    """(bilan, lignes de contrôle) à partir des annotations à l'aveugle."""
    rouge = {i: any(c[0] in FAMILLES_ROUGES for c in a["criteres"]) for i, a in notes.items()}
    v = [p for p in phrases if p["usage"] == "verification"]
    bilan = {"correspondances": {}, "statuts": {}}
    for nom, tete in CORRESPONDANCES.items():
        s = [p for p in v if p["groupe"] == "blessante" and nom in p["tips"]]
        k = sum(retrouvee(tete, notes[p["id"]]["criteres"]) for p in s)
        bilan["correspondances"][nom] = {"tete": tete, "retrouvees": k, "phrases": len(s),
                                         "gardee": bool(s) and k / len(s) >= SEUIL_TETE}
    for groupe in ("blessante", "anodine"):
        s = [p for p in v if p["groupe"] == groupe]
        k = sum(rouge[p["id"]] == (groupe == "blessante") for p in s)
        bilan["statuts"][groupe] = {"confirmees": k, "phrases": len(s), "suffisant": k / len(s) >= SEUIL_STATUT}
    controle = []
    for p in phrases:
        if p["usage"] == "controle":
            c = notes[p["id"]]["criteres"]
            accord = rouge[p["id"]] if p["groupe"] == "blessante" else not c
            controle.append({"id": p["id"], "groupe": p["groupe"], "registre": "non_precise", "usage": "controle",
                             "texte": p["texte"], "consensus": {"criteres": c}, "rejets": [] if accord else ["désaccord"]})
    bilan["controle"] = dict(Counter(l["groupe"] for l in controle if not l["rejets"]))
    return bilan, controle


def _ecrire(chemin, valeur):
    chemin.parent.mkdir(parents=True, exist_ok=True)
    chemin.write_text(json.dumps(valeur, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")


def main(action):
    if action == "preparer":
        with SOURCE.open(encoding="utf-8-sig", newline="") as f:
            lignes = list(csv.DictReader(f))
        base = {forme(p["texte"]) for l in BASE.read_text(encoding="utf-8").splitlines()
                for p in json.loads(l)["phrases"]}
        phrases = trier(lignes, base)
        usages = tirer(phrases)
        exclues = proches(phrases, [p for p in phrases if usages.get(p["id"]) == "controle"])
        for p in phrases:
            p["usage"] = usages.get(p["id"]) or ("exclue" if p["id"] in exclues else "apprentissage")
            if p["usage"] == "verification" and p["id"] in exclues:
                p["exclue"] = True
        _ecrire(DOSSIER / "phrases.json", phrases)
        tirees = [{"id": p["id"], "registre": "non_precise", "texte": p["texte"]}
                  for p in phrases if p["usage"] in ("controle", "verification")]
        random.Random(GRAINE).shuffle(tirees)
        for k in range(LOTS):
            _ecrire(DOSSIER / f"a-annoter-{k + 1}.json", tirees[k::LOTS])
        print(len(lignes), "lignes,", len(phrases), "phrases", Counter(p["groupe"] for p in phrases),
              Counter(p["usage"] for p in phrases), [len(tirees[k::LOTS]) for k in range(LOTS)])
    elif action == "verifier":
        phrases = json.loads((DOSSIER / "phrases.json").read_text(encoding="utf-8"))
        annotees = [a for k in range(LOTS)
                    for a in json.loads((DOSSIER / f"annotations-{k + 1}.json").read_text(encoding="utf-8"))]
        notes = {a["id"]: a for a in annotees}
        if set(notes) != {p["id"] for p in phrases if p["usage"] in ("controle", "verification")} or len(notes) != len(annotees):
            raise SystemExit("annotations manquantes, en double ou en trop")
        bilan, controle = verifier(phrases, notes)
        (DOSSIER / "controle.jsonl").write_text(
            "\n".join(json.dumps(l, ensure_ascii=False) for l in controle) + "\n", encoding="utf-8", newline="\n")
        _ecrire(BILAN, bilan)
        print(json.dumps(bilan, ensure_ascii=False, indent=1))
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main(*sys.argv[1:])
