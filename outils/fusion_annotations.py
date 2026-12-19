"""Fusionne les annotations de plusieurs LLM en une base unique.

Usage :
  python -m outils.fusion_annotations DOSSIER [--splits BASE.jsonl]
DOSSIER contient messages-*.json et annotations-<annotateur>-*.json (mêmes
tranches d'id). Écrit DOSSIER/base.jsonl (un message par ligne) et affiche
les statistiques d'accord. Avec --splits, les messages déjà présents dans
BASE.jsonl gardent leur jeu (le test gelé ne bouge pas) ; les autres sont
répartis entre eux.

Consensus : codes présents chez tous les annotateurs, à la gravité la plus
basse (règle 7 du guide). Une phrase est « à relire » quand les ensembles de
critères ou d'atouts diffèrent : elle sera proposée en priorité à la relecture.
"""
import json
import random
import sys
from pathlib import Path

COLORES = set("ABCDEFH")
CHAMPS = ("id", "registre", "relation", "theme", "cible", "situation")
CHAMPS_CIBLAGE = ("phenomene", "phenomene_code")


def _codes(liste):
    return {x["code"]: x["gravite"] for x in liste}


def _consensus(dicos):
    communs = set.intersection(*(set(d) for d in dicos))
    return {c: min(d[c] for d in dicos) for c in sorted(communs)}


def repartir(ids, graine, parts=(0.8, 0.1, 0.1)):
    ordre = sorted(ids)
    random.Random(graine).shuffle(ordre)
    n = len(ordre)
    bornes = (round(n * parts[0]), round(n * (parts[0] + parts[1])))
    return {i: "entrainement" if k < bornes[0] else "validation" if k < bornes[1] else "test"
            for k, i in enumerate(ordre)}


def fusionner(messages, annotations, graine=2026, splits_imposes=None):
    """annotations : {nom_annotateur: [annotation par message]}."""
    index = {nom: {a["id"]: a for a in liste} for nom, liste in annotations.items()}
    imposes = splits_imposes or {}
    split = repartir([m["id"] for m in messages if m["id"] not in imposes], graine)
    split.update({i: s for i, s in imposes.items()})
    base = []
    for m in messages:
        par_annot = {nom: idx[m["id"]] for nom, idx in index.items()}
        for nom, a in par_annot.items():
            if len(a["phrases"]) != len(m["phrases"]):
                raise ValueError(f"message {m['id']} : {nom} a {len(a['phrases'])} phrases, "
                                 f"le message en a {len(m['phrases'])}")
        phrases = []
        for i, texte in enumerate(m["phrases"]):
            notes = {nom: {"criteres": _codes(a["phrases"][i]["criteres"]),
                           "atouts": _codes(a["phrases"][i].get("atouts", [])),
                           "incertain": a["phrases"][i].get("incertain", []),
                           "propos_rapporte": a["phrases"][i].get("propos_rapporte", False)}
                     for nom, a in par_annot.items()}
            crit = [n["criteres"] for n in notes.values()]
            atouts = [n["atouts"] for n in notes.values()]
            accord = (all(set(c) == set(crit[0]) for c in crit)
                      and all(set(a) == set(atouts[0]) for a in atouts))
            phrases.append({
                "texte": texte,
                "annotations": notes,
                "consensus": {"criteres": _consensus(crit), "atouts": _consensus(atouts)},
                "accord": accord,
                "a_relire": not accord,
            })
        indic = {nom: _codes(a.get("indicateurs", [])) for nom, a in par_annot.items()}
        indic["consensus"] = _consensus(list(indic.values()))
        enreg = {k: m[k] for k in CHAMPS}
        enreg.update({k: m[k] for k in CHAMPS_CIBLAGE if k in m})
        enreg.update(provenance="généré par LLM", split=split[m["id"]],
                     phrases=phrases, indicateurs=indic)
        base.append(enreg)
    return base


def statistiques(base):
    phrases = [p for m in base for p in m["phrases"]]
    rouge = [{any(c[0] in COLORES for c in n["criteres"]) for n in p["annotations"].values()}
             for p in phrases]
    return {
        "messages": len(base),
        "phrases": len(phrases),
        "accord_exact": sum(p["accord"] for p in phrases),
        "accord_rouge": sum(len(r) == 1 for r in rouge),
        "rouges_consensus": sum(any(c[0] in COLORES for c in p["consensus"]["criteres"])
                                for p in phrases),
        "split": {s: sum(m["split"] == s for m in base)
                  for s in ("entrainement", "validation", "test")},
    }


def charger_splits(chemin):
    """{id: jeu} d'une base existante, pour garder le test gelé en place."""
    with open(chemin, encoding="utf-8") as f:
        return {m["id"]: m["split"] for m in (json.loads(l) for l in f if l.strip())}


def _charger(fichiers):
    out = []
    for f in sorted(fichiers):
        out += json.loads(f.read_text(encoding="utf-8"))
    return out


def main(dossier, splits=None):
    d = Path(dossier)
    messages = _charger(d.glob("messages-*.json"))
    noms = sorted({f.name.split("-")[1] for f in d.glob("annotations-*.json")})
    annotations = {n: _charger(d.glob(f"annotations-{n}-*.json")) for n in noms}
    base = fusionner(messages, annotations,
                     splits_imposes=charger_splits(splits) if splits else None)
    with open(d / "base.jsonl", "w", encoding="utf-8", newline="\n") as f:
        for m in base:
            f.write(json.dumps(m, ensure_ascii=False) + "\n")
    s = statistiques(base)
    n = s["phrases"]
    print(f"{s['messages']} messages, {n} phrases, annotateurs : {', '.join(noms)}")
    print(f"Même décision rouge : {s['accord_rouge']}/{n} ; mêmes codes : {s['accord_exact']}/{n} "
          f"; à relire : {n - s['accord_exact']}")
    print(f"Phrases rouges selon le consensus : {s['rouges_consensus']}")
    print(f"Répartition des messages : {s['split']}")


if __name__ == "__main__":
    args = sys.argv[1:]
    splits = None
    if "--splits" in args:
        k = args.index("--splits")
        splits = args[k + 1]
        del args[k:k + 2]
    main(args[0], splits)
