"""Quels indices garder ? Paires et triples classés par utilité, morceaux de lettres ou radicaux. N'affiche que des décomptes.

Usage : python -m entrainement.indices trier DOSSIER          (5 plis, toutes les variantes ; reprend les plis déjà faits)
        python -m entrainement.indices comparer DOSSIER SORTIE.json
Règle : docs/superpowers/specs/2026-12-24-indices-design.md
"""
import os

os.environ.setdefault("OMP_NUM_THREADS", "1")

import gzip
import json
import re
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from sklearn.metrics import average_precision_score

from entrainement.citations import sans_citations
from entrainement.donnees import FAMILLES_ROUGES, cibles
from entrainement.entrainer import ELAGAGE, ajuster, compacter, elaguer
from entrainement.inference import probabilites
from entrainement.pretraitement import mots, traits

PLIS, BLOC = 5, 10
TENUES = ("vocabulaire-", "classe-", "diverse-", "longue-")  # phrases ajoutées annotées en entier

_IRREGULIERS = {f: v for v, formes in {
    "etre": "suis es est sommes etes sont etais etait etions etiez etaient serai seras sera serons serez seront serais serait seriez seraient sois soit soyez soient ete etre etant",
    "avoir": "ai as a avons avez ont avais avait avions aviez avaient aurai auras aura aurons aurez auront aurais aurait auriez auraient aie aies ait ayez eu avoir ayant",
    "faire": "fais fait faites font faisais faisait faisiez faisaient ferai feras fera ferez feront ferais ferait feriez fasse fasses faire faisant",
    "aller": "vais vas va allons allez vont allais allait alliez iras ira irez iront irais irait iriez aille ailles aller alle allee",
    "pouvoir": "peux peut pouvons pouvez peuvent pouvais pouvait pouviez pourrai pourras pourra pourrez pourrais pourrait pourriez pourrions pourraient pourrons pourront puisse puisses puissent puissiez pu pouvoir",
    "vouloir": "veux veut voulons voulez veulent voulais voulait vouliez voudrais voudrait voudriez voudras voudra veuillez voulu vouloir",
    "devoir": "dois doit devons devez doivent devais devait deviez devrai devras devra devrez devrais devrait devriez du devoir",
    "savoir": "sais sait savons savez savent savais savait saviez saurais saurait sauras sache saches sachez su savoir",
    "dire": "dis dit disons dites disent disais disait disiez dirai diras dira direz dirais dirait dise dire disant",
    "voir": "vois voit voyons voyez voient voyais voyait verras verra verrez verrais vu vue voir",
    "prendre": "prends prend prenons prenez prennent prenais prenait prenne pris prise prendre prendrai prendras",
    "mettre": "mets met mettons mettez mettent mettais mettait mis mise mettre mettra mettras",
    "venir": "viens vient venons venez viennent venais venait venu venue venir viendras viendra viendrez vienne",
}.items() for f in formes.split()}
_TERMINAISONS = sorted("""
issements issement issantes issants issante issant issaient issions issiez issais issait issons issez issent isses isse
ations ation ateurs ateur atrices atrice itions ition ements ement amment emment ances ance ences ence ages age
ivement ivements eusement eusements euses euse eux ives ive ifs if ables able ibles ible iques ique istes iste ites ite
eraient erions eriez erais erait erons erez eront erai eras era iraient irions iriez irais irait irons irez iront irai iras ira
aient ions iez ais ait antes ante ants ant ees ee es e ers er ez ent ons ai as a ies ie irent ir is it i us ue ues u s x
""".split(), key=lambda s: (-len(s), s))


def radical(mot):
    """Radical par règles d'un mot sans accents ; les mots élidés, les nombres et les jetons « <…> » ne changent pas."""
    if mot in _IRREGULIERS:
        return _IRREGULIERS[mot]
    if len(mot) < 4 or not mot.isalpha():
        return mot
    for t in _TERMINAISONS:
        if mot.endswith(t) and len(mot) - len(t) >= (4 if len(t) > 2 else 3):
            mot = mot[:-len(t)]
            break
    return re.sub(r"([b-df-hj-np-qstv-z])\1$", r"\1", mot)


def tronquer(mot):
    return mot if mot.startswith("<") else mot[:5]


def tous(texte, registre):
    """Indices de production, plus triples (w), radicaux (s), paires de radicaux (p) et troncatures (k)."""
    m = mots(texte)
    r = [radical(x) for x in m]
    return [*traits(texte, registre), *{f"w:{a}_{b}_{c}" for a, b, c in zip(m, m[1:], m[2:])},
            *{"s:" + x for x in r}, *{f"p:{a}_{b}" for a, b in zip(r, r[1:])}, *{"k:" + tronquer(x) for x in m}]


_CACHE = {}


def choisir(familles, gardes=None):
    """traits_de : indices des familles données ; gardes = {famille: indices permis}."""
    gardes = gardes or {}
    familles = set(familles) | set("etr")

    def traits_de(texte, registre):
        cle = texte, registre
        if cle not in _CACHE:
            _CACHE[cle] = tous(texte, registre)
        return [t for t in _CACHE[cle] if t[0] in familles and (t[0] not in gardes or t in gardes[t[0]])]
    return traits_de


def utilites(modele, donnees, traits_de):
    """{indice: somme sur les têtes de poids² × p(1 − p)}."""
    n = Counter(t for e in donnees for t in set(traits_de(e["texte"], e["registre"])))
    u = dict.fromkeys(modele["traits"], 0.0)
    noms = {i: t for t, i in modele["traits"].items()}
    for tete in modele["tetes"].values():
        for i, w in tete["poids"]:
            u[noms[i]] += w * w
    return {t: x * (n[t] / len(donnees)) * (1 - n[t] / len(donnees)) for t, x in u.items()}


def meilleurs(u, famille, combien):
    """Les plus utiles d'une ou plusieurs familles, à égalité par ordre alphabétique."""
    return {t for t, _ in sorted(((t, x) for t, x in u.items() if t[0] in famille), key=lambda c: (-c[1], c[0]))[:combien]}


# nom : (familles, {famille: nombre gardé}). « bw » : un seul classement pour les paires et les triples.
SOURCES = {"actuel": ("mbc", {}), "tous les triples": ("mbcw", {})}
VARIANTES = {
    "moitie des paires": ("mbc", {"b": 0.5}), "10000 paires": ("mbc", {"b": 10000}), "5000 paires": ("mbc", {"b": 5000}),
    "2000 paires": ("mbc", {"b": 2000}), "aucune paire": ("mc", {}),
    "paires + 5000 triples": ("mbcw", {"w": 5000}), "10000 paires + 2000 triples": ("mbcw", {"b": 10000, "w": 2000}),
    "10000 paires + 5000 triples": ("mbcw", {"b": 10000, "w": 5000}), "5000 paires + 5000 triples": ("mbcw", {"b": 5000, "w": 5000}),
    "10000 paires ou triples": ("mbcw", {"bw": 10000}),
    "sans lettres": ("mb", {}), "radicaux au lieu des lettres": ("mbs", {}), "troncature au lieu des lettres": ("mbk", {}),
    "lettres et radicaux": ("mbcs", {}), "radicaux au lieu des mots": ("spc", {}), "radicaux seuls": ("sp", {}),
}


def tenue(message, numero):
    """Phrase ajoutée mise de côté dans ce pli."""
    message = str(message)
    return message.startswith(TENUES) and (int(message.rsplit("-", 1)[1]) - 1) // BLOC % PLIS == numero


def donnees_du_tri(numero):
    from entrainement.mesure_vocabulaire import preparer
    originaux, donnees, evaluation = preparer("u", numero)
    cotees = [e for e in donnees if tenue(e["message"], numero)]
    return originaux, [e for e in donnees if not tenue(e["message"], numero)], evaluation + cotees


def noter(modele, evaluation, traits_de, tetes):
    p = [probabilites(modele, sans_citations(e["texte"]), e["registre"], traits_de) for e in evaluation]
    return np.array([[x.get(n, 0.0) for n in tetes] for x in p])


def octets(modele):
    return len(gzip.compress(json.dumps(compacter(modele), ensure_ascii=False, separators=(",", ":")).encode(), 9))


def fichier(dossier, nom, numero):
    return Path(dossier) / f"{nom.replace(' ', '_').replace('+', 'et')}-{numero}.npz"


def mesurer(dossier, nom, numero):
    from entrainement.validation_croisee import REGLAGES
    chemin = fichier(dossier, nom, numero)
    if chemin.exists():
        return nom, numero
    originaux, donnees, evaluation = donnees_du_tri(numero)
    familles, combien = {**SOURCES, **VARIANTES}[nom]
    gardes = {}
    for f, n in combien.items():
        source = "tous les triples" if "w" in f or "w" in familles else "actuel"
        u = json.loads(fichier(dossier, source, numero).with_suffix(".json").read_text(encoding="utf-8"))
        choisis = meilleurs(u, f, int(n * sum(t[0] in f for t in u)) if n < 1 else n)
        gardes.update({x: {t for t in choisis if t[0] == x} for x in f})
    traits_de = choisir(familles, gardes)
    complet, _ = ajuster(originaux, donnees, originaux[:1], graine=1, traits_de=traits_de, **REGLAGES)
    if nom in SOURCES:
        chemin.with_suffix(".json").write_text(json.dumps(utilites(complet, donnees, traits_de), ensure_ascii=False), encoding="utf-8")
    modele = elaguer(complet, ELAGAGE)
    tetes = sorted(modele["tetes"])
    y = np.array([[n in cibles(e) for n in tetes] for e in evaluation])
    su = np.array([[n in e.get("connus", (n,)) for n in tetes] for e in evaluation])
    connus = {t[2:] for e in donnees for t in ("m:" + x for x in mots(e["texte"]))}
    np.savez_compressed(chemin, p=noter(modele, evaluation, traits_de, tetes), y=y, su=su, tetes=tetes, octets=octets(modele),
                        traits=len(modele["traits"]), inconnu=[bool(set(mots(e["texte"])) - connus) for e in evaluation])
    return nom, numero


def trier(dossier):
    Path(dossier).mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(10) as e:
        for noms in (SOURCES, VARIANTES):
            for t in [e.submit(mesurer, dossier, v, n) for v in noms for n in range(PLIS)]:
                print(*t.result(), flush=True)


def reunir(dossier, nom):
    plis = [np.load(fichier(dossier, nom, n)) for n in range(PLIS)]
    tetes = sorted(set.intersection(*(set(p["tetes"]) for p in plis)))
    def colonnes(p, c):
        ordre = {t: i for i, t in enumerate(p["tetes"])}
        return p[c][:, [ordre[t] for t in tetes]]
    return {"tetes": tetes, **{c: np.vstack([colonnes(p, c) for p in plis]) for c in ("p", "y", "su")},
            "inconnu": np.concatenate([p["inconnu"] for p in plis]), "octets": int(np.mean([p["octets"] for p in plis])),
            "traits": int(np.mean([p["traits"] for p in plis]))}


def scores(d, lignes):
    """(précision moyenne de rouge, moyenne des précisions moyennes des critères, rappel à 10 % de fausses alertes)."""
    p, y, su = d["p"][lignes], d["y"][lignes], d["su"][lignes]
    r = d["tetes"].index("rouge")
    ok = su[:, r]
    pr, yr = p[ok, r], y[ok, r]
    ap = [average_precision_score(y[su[:, j], j], p[su[:, j], j]) for j, n in enumerate(d["tetes"])
          if len(n) == 2 and n[0] in FAMILLES_ROUGES and d["y"][:, j].sum() >= 20 and y[su[:, j], j].any()]
    return average_precision_score(yr, pr), float(np.mean(ap)), float((pr[yr] > np.quantile(pr[~yr], 0.9)).mean())


def comparer_variante(dossier, nom, tirages=200):
    ref, d, g = reunir(dossier, "actuel"), reunir(dossier, nom), np.random.default_rng(11)
    n, inconnu = len(ref["p"]), np.flatnonzero(ref["inconnu"])
    if not np.array_equal(ref["y"], d["y"]):
        raise ValueError("phrases ou têtes différentes")
    toutes = np.arange(n)
    points = np.array(scores(d, toutes)) - scores(ref, toutes)
    tires = []
    for _ in range(tirages):
        i = g.integers(0, n, n)
        tires.append(np.array(scores(d, i)) - scores(ref, i))
    bas, haut = np.quantile(tires, [0.025, 0.975], axis=0)
    cles = ("reperer", "nommer", "rappel_a_10")
    return nom, {"octets": d["octets"], "traits": d["traits"], "scores": dict(zip(cles, map(float, scores(d, toutes)))),
                 "ecarts": {c: [round(100 * float(x), 2) for x in (points[k], bas[k], haut[k])] for k, c in enumerate(cles)},
                 "mots_inconnus": {"phrases": len(inconnu), **dict(zip(cles, map(float, scores(d, inconnu))))},
                 "retenue": bool(bas[0] >= -0.01 and bas[1] >= -0.01)}


def comparer(dossier, sortie):
    noms = [n for n in {**SOURCES, **VARIANTES} if all(fichier(dossier, n, k).exists() for k in range(PLIS))]
    with ProcessPoolExecutor(10) as e:
        r = dict(e.map(comparer_variante, [dossier] * len(noms), noms))
    Path(sortie).write_text(json.dumps(r, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    for n, x in r.items():
        i = x["mots_inconnus"]
        print(f"{n:32} {x['octets']/1e6:.2f} Mo {x['traits']:6} | " + " ".join(f"{c} {100*x['scores'][c]:.1f} {x['ecarts'][c]}" for c in x["ecarts"])
              + f" | inconnus ({i['phrases']}) {100*i['reperer']:.1f} {100*i['nommer']:.1f} | {'oui' if x['retenue'] else 'non'}")


if __name__ == "__main__":
    {"trier": trier, "comparer": comparer}[sys.argv[1]](*sys.argv[2:])
