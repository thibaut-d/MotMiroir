"""Feuille d'annotation humaine et comparaison avec les annotations LLM.

Usage :
  python -m outils.annotation_humaine exporter MESSAGES.json IDS FEUILLE.csv
  python -m outils.annotation_humaine comparer FEUILLE.csv ANNOTATIONS_LLM.json

IDS : identifiants de messages séparés par des virgules (« 3,7,12 »).
La feuille est un CSV (séparateur « ; », UTF-8 avec BOM) qui s'ouvre dans un
tableur. L'annotateur remplit, pour chaque phrase :
- criteres : codes A1 à H2 avec leur gravité, « A1:2 B3:1 » ;
- atouts : codes P1 à P7 avec leur niveau, « P1:2 » ;
- gene : à quel point la phrase risque de mal passer, de 0 (pas du tout) à 3 ;
- commentaire : libre.
Une ligne sans critère ni gêne est considérée comme non remplie.
"""
import csv
import json
import re
import sys
from collections import Counter
from pathlib import Path

CRITERES = {f"{f}{i}" for f, n in zip("ABCDEFGH", (5, 5, 5, 5, 3, 4, 3, 2))
            for i in range(1, n + 1)}
ATOUTS = {f"P{i}" for i in range(1, 8)}
COLORES = set("ABCDEFH")  # G a sa propre teinte (décision 13)
COLONNES = ["message", "registre", "relation", "situation", "n", "phrase",
            "criteres", "atouts", "gene", "commentaire"]


def lire_codes(texte, valides=CRITERES):
    """« A1:2 B3:1 » -> {"A1": 2, "B3": 1}. Lève ValueError si un code est invalide."""
    codes = {}
    for morceau in re.split(r"[\s,;]+", texte.strip().upper()):
        if morceau in ("", "-"):
            continue
        m = re.fullmatch(r"([A-Z]\d):([123])", morceau)
        if not m or m.group(1) not in valides:
            raise ValueError(f"code invalide : {morceau!r} (attendu par ex. A1:2)")
        codes[m.group(1)] = int(m.group(2))
    return codes


def rouge(criteres):
    return any(code[0] in COLORES for code in criteres)


def kappa(paires):
    n = len(paires)
    po = sum(a == b for a, b in paires) / n
    pa = sum(bool(a) for a, _ in paires) / n
    pb = sum(bool(b) for _, b in paires) / n
    pe = pa * pb + (1 - pa) * (1 - pb)
    return 1.0 if pe == 1 else (po - pe) / (1 - pe)


def exporter_feuille(messages, chemin):
    with open(chemin, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLONNES, delimiter=";")
        w.writeheader()
        for m in messages:
            for n, phrase in enumerate(m["phrases"], 1):
                w.writerow({"message": m["id"], "registre": m["registre"],
                            "relation": m["relation"], "situation": m["situation"],
                            "n": n, "phrase": phrase, "criteres": "", "atouts": "",
                            "gene": "", "commentaire": ""})


def lire_feuille(chemin):
    resultat = {}
    with open(chemin, encoding="utf-8-sig", newline="") as f:
        for ligne in csv.DictReader(f, delimiter=";"):
            crit, gene = ligne["criteres"].strip(), ligne["gene"].strip()
            if not crit and not gene:
                continue
            cle = (int(ligne["message"]), int(ligne["n"]))
            try:
                resultat[cle] = {
                    "criteres": lire_codes(crit),
                    "atouts": lire_codes(ligne.get("atouts", ""), ATOUTS),
                    "gene": int(gene) if gene else None,
                }
            except ValueError as e:
                raise ValueError(f"message {cle[0]}, phrase {cle[1]} : {e}") from None
    return resultat


def _index_llm(annotations):
    return {(m["id"], n): {c["code"]: c["gravite"] for c in p["criteres"]}
            for m in annotations for n, p in enumerate(m["phrases"], 1)}


def comparer(humain, annotations):
    llm = _index_llm(annotations)
    cles = sorted(k for k in humain if k in llm)
    rouges = [(rouge(humain[k]["criteres"]), rouge(llm[k])) for k in cles]
    familles = {}
    for fam in "ABCDEFGH":
        h = [any(c[0] == fam for c in humain[k]["criteres"]) for k in cles]
        l = [any(c[0] == fam for c in llm[k]) for k in cles]
        familles[fam] = (sum(h), sum(l), sum(a and b for a, b in zip(h, l)))
    desaccords = [(k, humain[k]["criteres"], llm[k]) for k in cles
                  if set(humain[k]["criteres"]) != set(llm[k])]
    gene = {}
    for k in cles:
        if humain[k]["gene"] is not None:
            gene.setdefault(max(llm[k].values(), default=0), []).append(humain[k]["gene"])
    return {
        "phrases": len(cles),
        "rouge_accord": sum(a == b for a, b in rouges),
        "rouge_kappa": kappa(rouges) if cles else None,
        "familles": familles,
        "memes_criteres": len(cles) - len(desaccords),
        "desaccords": desaccords,
        "gene_par_gravite_llm": {g: sum(v) / len(v) for g, v in sorted(gene.items())},
    }


def _fmt(d):
    return " ".join(f"{k}:{v}" for k, v in sorted(d.items())) or "-"


def main(argv):
    if len(argv) == 4 and argv[0] == "exporter":
        ids = [int(x) for x in argv[2].split(",")]
        messages = json.loads(Path(argv[1]).read_text(encoding="utf-8"))
        choisis = [m for i in ids for m in messages if m["id"] == i]
        exporter_feuille(choisis, argv[3])
        print(f"{sum(len(m['phrases']) for m in choisis)} phrases, "
              f"{len(choisis)} messages -> {argv[3]}")
    elif len(argv) == 3 and argv[0] == "comparer":
        m = comparer(lire_feuille(argv[1]),
                     json.loads(Path(argv[2]).read_text(encoding="utf-8")))
        if not m["phrases"]:
            print("Aucune phrase remplie en commun.")
            return
        print(f"Phrases comparées : {m['phrases']}")
        print(f"Rouge ou non : accord {m['rouge_accord']}/{m['phrases']}, "
              f"kappa {m['rouge_kappa']:.2f}")
        print(f"Même ensemble de critères : {m['memes_criteres']}/{m['phrases']}")
        print("Familles (humain, LLM, les deux) : " + " ; ".join(
            f"{f} {h}/{l}/{b}" for f, (h, l, b) in m["familles"].items() if h or l))
        print("Gêne humaine moyenne selon la gravité max du LLM : " + " ; ".join(
            f"{g} -> {v:.1f}" for g, v in m["gene_par_gravite_llm"].items()))
        for (i, n), h, l in m["desaccords"]:
            print(f"  msg {i} phrase {n} : humain {_fmt(h)} | LLM {_fmt(l)}")
    else:
        print(__doc__)
        sys.exit(2)


if __name__ == "__main__":
    main(sys.argv[1:])
