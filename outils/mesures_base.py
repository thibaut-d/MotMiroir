"""Mesures d'une base fusionnée : ciblage, accord entre annotateurs, effectifs.

Usage :
  python -m outils.mesures_base BASE.jsonl [--avant ANCIENNE.jsonl]
Avec --avant, compare les effectifs et l'accord de D1, F1 et C1 sur les
messages communs aux deux bases (v0 avant et après révision du guide).
"""
import json
import sys
from collections import Counter

FAMILLES = "ABCDEFGH"
COLORES = set("ABCDEFH")
SUIVIS = ("D1", "F1", "C1")


def kappa(paires):
    """Kappa de Cohen pour deux annotateurs binaires."""
    n = len(paires)
    if not n:
        return float("nan")
    po = sum(a == b for a, b in paires) / n
    pa = sum(a for a, _ in paires) / n
    pb = sum(b for _, b in paires) / n
    pe = pa * pb + (1 - pa) * (1 - pb)
    return 1.0 if pe == 1 else (po - pe) / (1 - pe)


def _annotateurs(base):
    return sorted(base[0]["phrases"][0]["annotations"]) if base else []


def _paires(base, test):
    a, b = _annotateurs(base)[:2]
    return [(test(p["annotations"][a]["criteres"]), test(p["annotations"][b]["criteres"]))
            for m in base for p in m["phrases"]]


def taux_ciblage(base):
    """{code: (réussis, total)} : le consensus porte-t-il le phénomène visé ?"""
    out = {}
    for m in base:
        code = m.get("phenomene_code")
        if not code:
            continue
        trouve = (any(code in p["consensus"]["criteres"] for p in m["phrases"])
                  or code in m.get("indicateurs", {}).get("consensus", {}))
        ok, tot = out.get(code, (0, 0))
        out[code] = (ok + trouve, tot + 1)
    return out


def effectifs(base, source="consensus"):
    """Nombre de phrases portant chaque code, selon le consensus ou un annotateur."""
    c = Counter()
    for m in base:
        for p in m["phrases"]:
            codes = (p["consensus"]["criteres"] if source == "consensus"
                     else p["annotations"][source]["criteres"])
            c.update(codes.keys())
    return c


def accord_par_famille(base):
    return {f: kappa(_paires(base, lambda cr, f=f: any(c[0] == f for c in cr)))
            for f in FAMILLES}


def accord_rouge(base):
    return kappa(_paires(base, lambda cr: any(c[0] in COLORES for c in cr)))


def accord_code(base, code):
    return kappa(_paires(base, lambda cr: code in cr))


def charger(chemin):
    with open(chemin, encoding="utf-8") as f:
        return [json.loads(l) for l in f if l.strip()]


def main(chemin, avant=None):
    base = charger(chemin)
    print(f"{len(base)} messages, {sum(len(m['phrases']) for m in base)} phrases")
    print(f"Kappa rouge ou non : {accord_rouge(base):.2f}")
    print("Kappa par famille : " + " ; ".join(
        f"{f} {k:.2f}" for f, k in accord_par_famille(base).items()))
    taux = taux_ciblage(base)
    if taux:
        ok = sum(v[0] for v in taux.values())
        tot = sum(v[1] for v in taux.values())
        print(f"Ciblage retrouvé par le consensus : {ok}/{tot} ({ok / tot:.0%})")
        for code, (r, t) in sorted(taux.items(), key=lambda x: x[1][0] / x[1][1]):
            print(f"  {code} : {r}/{t}")
    eff = effectifs(base)
    print("Effectifs (consensus) : " + ", ".join(f"{c} {n}" for c, n in eff.most_common()))
    if avant:
        ancienne = charger(avant)
        ids = {m["id"] for m in ancienne}
        commune = [m for m in base if m["id"] in ids]
        e0, e1 = effectifs(ancienne), effectifs(commune)
        print(f"Avant/après sur {len(commune)} messages communs :")
        print(f"  kappa rouge : {accord_rouge(ancienne):.2f} -> {accord_rouge(commune):.2f}")
        for code in SUIVIS:
            print(f"  {code} : {e0[code]} -> {e1[code]} phrases ; kappa "
                  f"{accord_code(ancienne, code):.2f} -> {accord_code(commune, code):.2f}")


if __name__ == "__main__":
    args = sys.argv[1:]
    avant = None
    if "--avant" in args:
        k = args.index("--avant")
        avant = args[k + 1]
        del args[k:k + 2]
    main(args[0], avant)
