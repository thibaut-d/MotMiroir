"""Compare deux annotations du lot pilote entre elles et avec les attentes du concepteur.

Usage : python comparer.py annotations-opus.json annotations-sonnet.json
"""
import json
import sys
from collections import Counter
from pathlib import Path

ICI = Path(__file__).parent


def charger(nom):
    return json.loads((ICI / nom).read_text(encoding="utf-8"))


def codes(phrase):
    return {c["code"]: c["gravite"] for c in phrase.get("criteres", [])}


def jaccard(a, b):
    if not a and not b:
        return 1.0
    return len(a & b) / len(a | b)


def main(fa, fb):
    a, b = charger(fa), charger(fb)
    attendu = charger("attendu.json")
    na, nb = Path(fa).stem.split("-")[-1], Path(fb).stem.split("-")[-1]
    jac_ab, jac_a, jac_b = [], [], []
    meme_grav, communs = 0, 0
    exact_ab = 0
    desaccords = []
    par_code = Counter()
    par_code_ok = Counter()
    for ma, mb in zip(a, b):
        mid = ma["id"]
        att = attendu[str(mid)]
        for i, (pa, pb) in enumerate(zip(ma["phrases"], mb["phrases"])):
            ca, cb = codes(pa), codes(pb)
            sa, sb, se = set(ca), set(cb), set(att[i])
            jac_ab.append(jaccard(sa, sb))
            jac_a.append(jaccard(sa, se))
            jac_b.append(jaccard(sb, se))
            exact_ab += sa == sb
            for c in sa & sb:
                communs += 1
                meme_grav += ca[c] == cb[c]
            for c in sa | sb:
                par_code[c] += 1
                par_code_ok[c] += c in sa and c in sb
            if sa != sb or sa != se:
                desaccords.append(
                    f"| {mid}.{i + 1} | {pa['phrase']} | {', '.join(sorted(se)) or '-'} "
                    f"| {fmt(ca)} | {fmt(cb)} |"
                )
    n = len(jac_ab)
    print(f"Phrases : {n}")
    print(f"Accord {na}/{sonnet_name(nb)} : ensembles de critères identiques {exact_ab}/{n}, Jaccard moyen {moy(jac_ab):.2f}")
    print(f"Accord avec les attentes : {na} {moy(jac_a):.2f}, {nb} {moy(jac_b):.2f}")
    print(f"Gravité identique sur les critères communs : {meme_grav}/{communs}")
    print("\nAccord par critère (phrases où les deux le donnent / où au moins un le donne) :")
    for c in sorted(par_code):
        print(f"  {c} : {par_code_ok[c]}/{par_code[c]}")
    print("\nIndicateurs de message :")
    for ma, mb in zip(a, b):
        ia = fmt({x['code']: x['gravite'] for x in ma.get('indicateurs', [])})
        ib = fmt({x['code']: x['gravite'] for x in mb.get('indicateurs', [])})
        if ia != "-" or ib != "-" or str(ma['id']) in attendu["_indicateurs"]:
            print(f"  {ma['id']} : attendu {attendu['_indicateurs'].get(str(ma['id']), [])} | {na} {ia} | {nb} {ib}")
    print(f"\n| Phrase | Texte | Attendu | {na} | {nb} |\n|---|---|---|---|---|")
    print("\n".join(desaccords))


def sonnet_name(n):
    return n


def fmt(d):
    return ", ".join(f"{k}{v}" for k, v in sorted(d.items())) or "-"


def moy(xs):
    return sum(xs) / len(xs)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
