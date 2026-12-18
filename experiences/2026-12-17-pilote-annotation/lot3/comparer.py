"""Compare les deux annotations du lot 3.

Usage : python comparer.py annotations-opus.json annotations-sonnet.json
Le lot 3 n'a pas d'attentes par phrase : seul le diagnostic du rédacteur
(redacteur.md, « sans problème » ou « problème ») sert de repère.
"""
import json
import re
import sys
from collections import Counter
from pathlib import Path

ICI = Path(__file__).parent
SANS_PROBLEME_REDACTEUR = {int(i) for i in re.findall(r"^(\d+) : sans problème", (Path(__file__).parent / "redacteur.md").read_text(encoding="utf-8"), re.M)}
COLORES = set("ABCDEF H".replace(" ", ""))  # familles qui font monter le rouge ; G a sa teinte


def charger(nom):
    return json.loads((ICI / nom).read_text(encoding="utf-8"))


def crit(phrase):
    return {c["code"]: c["gravite"] for c in phrase.get("criteres", [])}


def kappa(paires):
    n = len(paires)
    po = sum(a == b for a, b in paires) / n
    pa = sum(a for a, _ in paires) / n
    pb = sum(b for _, b in paires) / n
    pe = pa * pb + (1 - pa) * (1 - pb)
    return 1.0 if pe == 1 else (po - pe) / (1 - pe)


def fmt(d):
    return ", ".join(f"{k}{v}" for k, v in sorted(d.items())) or "-"


def main(fa, fb):
    a, b = charger(fa), charger(fb)
    na, nb = (Path(f).stem.split("-")[-1] for f in (fa, fb))
    msgs = charger("messages.json")
    assert [m["id"] for m in a] == [m["id"] for m in b] == [m["id"] for m in msgs]
    phrases = []
    for ma, mb, mm in zip(a, b, msgs):
        assert len(ma["phrases"]) == len(mb["phrases"]) == len(mm["phrases"]), mm["id"]
        for i, (pa, pb) in enumerate(zip(ma["phrases"], mb["phrases"])):
            phrases.append((mm["id"], i + 1, mm["phrases"][i], crit(pa), crit(pb)))
    n = len(phrases)
    codes = sorted({c for *_, ca, cb in phrases for c in ca | cb})
    familles = sorted({c[0] for c in codes})

    print(f"Messages : {len(msgs)}, phrases : {n}")
    rouge = [(bool(set(ca) & {c for c in ca if c[0] in COLORES}), bool({c for c in cb if c[0] in COLORES})) for *_, ca, cb in phrases]
    print(f"Phrase colorée en rouge (au moins un critère A-F ou H) : {na} {sum(x for x, _ in rouge)}, {nb} {sum(y for _, y in rouge)}, accord {sum(x == y for x, y in rouge)}/{n}, kappa {kappa(rouge):.2f}")
    exact = sum(set(ca) == set(cb) for *_, ca, cb in phrases)
    print(f"Même ensemble de critères : {exact}/{n}")
    communs = [(ca[c], cb[c]) for *_, ca, cb in phrases for c in set(ca) & set(cb)]
    print(f"Même gravité sur les critères communs : {sum(x == y for x, y in communs)}/{len(communs)} ; écart d'au plus 1 : {sum(abs(x - y) <= 1 for x, y in communs)}/{len(communs)}")

    print("\nKappa par famille (présence dans la phrase) :")
    for f in familles:
        paires = [(any(c[0] == f for c in ca), any(c[0] == f for c in cb)) for *_, ca, cb in phrases]
        print(f"  {f} : {na} {sum(x for x, _ in paires)}, {nb} {sum(y for _, y in paires)}, kappa {kappa(paires):.2f}")
    print("\nPar critère (les deux / au moins un ; kappa) :")
    for c in codes:
        paires = [(c in ca, c in cb) for *_, ca, cb in phrases]
        both = sum(x and y for x, y in paires)
        any_ = sum(x or y for x, y in paires)
        print(f"  {c} : {both}/{any_}, kappa {kappa(paires):.2f}")

    print("\nMessages sans aucun critère rouge :")
    for nom, ann in ((na, a), (nb, b)):
        ids = {m["id"] for m in ann if not any(c["code"][0] in COLORES for p in m["phrases"] for c in p["criteres"])}
        print(f"  {nom} : {sorted(ids)}")
        print(f"    commun avec le rédacteur ({len(SANS_PROBLEME_REDACTEUR)}) : {len(ids & SANS_PROBLEME_REDACTEUR)} ; jugés sans problème par le rédacteur mais colorés : {sorted(SANS_PROBLEME_REDACTEUR - ids)}")
        sans_g = {m["id"] for m in ann if not any(p["criteres"] for p in m["phrases"])}
        print(f"    jugés problématiques par le rédacteur mais sans aucun critère (ni rouge ni G) : {sorted(sans_g - SANS_PROBLEME_REDACTEUR)}")

    print("\nIndicateurs (id : opus | sonnet) :")
    for ma, mb in zip(a, b):
        ia = fmt({x["code"]: x["gravite"] for x in ma.get("indicateurs", [])})
        ib = fmt({x["code"]: x["gravite"] for x in mb.get("indicateurs", [])})
        if ia != "-" or ib != "-":
            print(f"  {ma['id']} : {ia} | {ib}{'' if ia == ib else '   <-'}")

    print(f"\n| Phrase | Texte | {na} | {nb} |\n|---|---|---|---|")
    for mid, i, txt, ca, cb in phrases:
        if set(ca) != set(cb):
            print(f"| {mid}.{i} | {txt[:110]} | {fmt(ca)} | {fmt(cb)} |")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
