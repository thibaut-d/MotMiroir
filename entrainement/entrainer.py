"""Entraînement du modèle léger et comparaison des lots A, B et C.

Usage : python -m entrainement.entrainer donnees/v1/base.jsonl \
            --sortie app/modele-donnees.js --rapport entrainement/resultats.json

Seuls les jeux entrainement et validation sont lus ; le jeu test est réservé
à entrainement/evaluer_test.py.
"""
import argparse
import json
import random
import re
import statistics
from collections import Counter
from pathlib import Path

import numpy as np
from scipy.sparse import csr_matrix, hstack
from sklearn.linear_model import LogisticRegression

from entrainement.augmentation import augmenter
from entrainement.donnees import cibles, exemples
from entrainement.inference import analyser
from entrainement.pretraitement import PRETRAITEMENT_VERSION, traits, traits_v2
from outils.score import SEUIL, score, teinte

MIN_POSITIFS = 5
CIBLE_RARE = 30
MAX_COPIES = 4
GRILLE_C = (0.1, 0.3, 1.0, 3.0)
ELAGAGE = 0.01
GRAINES = (1, 2, 3)
LOTS = "ABC"
_CODE = re.compile(r"^[A-HP][0-9]$")
_CRITERE = re.compile(r"^[A-H][0-9]$")
TAXONOMIE = Path(__file__).resolve().parent.parent / "docs" / "taxonomie.md"


def libelles():
    sortie = {}
    for ligne in TAXONOMIE.read_text(encoding="utf-8").splitlines():
        m = re.match(r"^#### ([A-HP][0-9]) — (.+)$", ligne)
        if m:
            sortie[m.group(1)] = m.group(2).strip()
        m = re.match(r"^### ([A-H])\. (.+)$", ligne)
        if m:
            sortie["fam:" + m.group(1)] = m.group(2).strip()
    return sortie


def _verifier(exs, split):
    autres = {e["split"] for e in exs} - {split}
    if autres:
        raise ValueError(f"jeu {split} attendu, trouvé aussi : {sorted(autres)}")


def _copies(ex, rares):
    """Nombre de copies supplémentaires d'une phrase porteuse d'un critère rare."""
    besoin = [rares[c] for c in ex["criteres"] if c in rares]
    return max(besoin, default=0)


def _lot(train, lot, graine):
    rng = random.Random(graine)
    if lot == "A":
        return list(train)
    effectifs = Counter(c for e in train for c in e["criteres"])
    rares = {c: min(MAX_COPIES, CIBLE_RARE // n - 1) for c, n in effectifs.items()
             if n < CIBLE_RARE and CIBLE_RARE // n > 1}
    sortie = list(train)
    for ex in train:
        k = _copies(ex, rares)
        if lot == "B":
            sortie.extend([ex] * k)
        else:
            sortie.extend(augmenter(ex, rng, k + 1))
    rng.shuffle(sortie)
    return sortie


def _matrice(exs, index, traits_de):
    lignes, colonnes = [], []
    for i, e in enumerate(exs):
        for t in traits_de(e["texte"], e["registre"]):
            j = index.get(t)
            if j is not None:
                lignes.append(i)
                colonnes.append(j)
    return csr_matrix((np.ones(len(lignes)), (lignes, colonnes)),
                      shape=(len(exs), len(index)))


def _seuil(probas, y):
    if sum(y) < MIN_POSITIFS:
        return 0.5
    meilleur, f_max = 0.5, -1.0
    for s in np.arange(0.2, 0.81, 0.05):
        pred = probas >= s
        vp = int(np.sum(pred & (y == 1)))
        f = 2 * vp / (pred.sum() + y.sum()) if pred.sum() + y.sum() else 0.0
        if f > f_max + 1e-9:
            meilleur, f_max = round(float(s), 2), f
    return meilleur


def entrainer(train, val, lot, graine, C, min_df):
    """Renvoie (modèle exportable, probabilités scikit-learn sur val par tête)."""
    _verifier(train, "entrainement")
    _verifier(val, "validation")
    modele, controle = ajuster(train, _lot(train, lot, graine), val, C, min_df, graine)
    modele["version"] = f"base-v1/lot-{lot}/" + modele["version"]
    return modele, controle


def _frequences(donnees, traits_de):
    """Nombre de phrases sources où chaque trait apparaît, telles quelles ou dans une
    variante : un mot nouveau compte, une phrase recopiée ne gonfle rien."""
    par_source = {}
    for e in donnees:
        par_source.setdefault((e["message"], e["index"]), set()).update(
            traits_de(e["texte"], e["registre"]))
    return Counter(t for ensemble in par_source.values() for t in ensemble)


def ajuster(originaux, donnees, val, C, min_df, graine, traits_de=traits, seuil_fixe=None, dense_de=None):
    """Ajuste les têtes sur donnees (originaux et variantes). Le choix des têtes et
    les gravités ne dépendent que des phrases d'origine. seuil_fixe remplace le
    réglage des seuils sur val. dense_de(texte) ajoute à chaque phrase un vecteur de nombres."""
    df = _frequences(donnees, traits_de)
    vocab = sorted(t for t, n in df.items() if n >= min_df)
    index = {t: i for i, t in enumerate(vocab)}
    positifs = Counter(c for e in originaux for c in cibles(e))
    tetes_noms = sorted(n for n, k in positifs.items() if k >= MIN_POSITIFS)
    X, Xv = _matrice(donnees, index, traits_de), _matrice(val, index, traits_de)
    if dense_de:
        X, Xv = (hstack([M, csr_matrix(np.array([dense_de(e["texte"]) for e in exs]))], format="csr")
                 for M, exs in ((X, donnees), (Xv, val)))
    cibles_lot = [cibles(e) for e in donnees]
    cibles_val = [cibles(e) for e in val]
    # Étiquettes partielles (corpus historique) : une tête ignore les phrases dont elle ne sait rien.
    partielles = any("connus" in e for e in donnees)
    masse = np.array([e.get("poids", 1.0) for e in donnees])
    tetes, controle, utilises, denses = {}, {}, set(), {}
    for nom in tetes_noms:
        y = np.array([nom in c for c in cibles_lot], dtype=int)
        # alpha = 1/C : C est l'inverse de la régularisation L2 (scikit-learn ≥ 1.10).
        clf = LogisticRegression(alpha=1 / C, class_weight="balanced",
                                 max_iter=5000, random_state=graine)
        if partielles:
            su = np.array([nom in e.get("connus", (nom,)) for e in donnees])
            clf.fit(X[su], y[su], sample_weight=masse[su])
        else:
            clf.fit(X, y)
        w = np.round(clf.coef_[0], 4)
        b = round(float(clf.intercept_[0]), 4)
        nonnuls = [(int(j), float(w[j])) for j in np.nonzero(w[:len(vocab)])[0]]
        denses[nom] = [float(x) for x in w[len(vocab):]]
        utilises.update(j for j, _ in nonnuls)
        z = Xv @ w + b
        p = 1 / (1 + np.exp(-z))
        yv = np.array([nom in c for c in cibles_val], dtype=int)
        tetes[nom] = {"biais": b, "poids": nonnuls, "seuil": _seuil(p, yv) if seuil_fixe is None else seuil_fixe}
        controle[nom] = [float(x) for x in p]
    # Réindexer sur les seuls traits utilisés.
    garde = sorted(utilises)
    nouveau = {ancien: i for i, ancien in enumerate(garde)}
    for tete in tetes.values():
        tete["poids"] = [[nouveau[j], v] for j, v in tete["poids"]]
    gravites = {}
    for code in tetes_noms:
        if _CODE.match(code):
            g = [e["criteres"].get(code) or e["atouts"].get(code) for e in originaux
                 if code in e["criteres"] or code in e["atouts"]]
            gravites[code] = int(statistics.median_low(g))
    tous_libelles = libelles()
    modele = {
        "version": f"C-{C}/graine-{graine}/min_df-{min_df}",
        "pretraitement": 2 if traits_de is traits_v2 else PRETRAITEMENT_VERSION,
        "traits": {vocab[j]: i for i, j in enumerate(garde)},
        "tetes": tetes,
        "gravites": gravites,
        "libelles": {k: v for k, v in tous_libelles.items()
                     if k in tetes or k in gravites},
    }
    if dense_de:
        modele.update(denses=denses, dense_de=dense_de)
    return modele, controle


def _f1(vp, fp, fn):
    return 2 * vp / (2 * vp + fp + fn) if vp else 0.0


def evaluer(modele, exs, traits_de=traits, confirmation=True, citations=True, certitude=None):
    """Mesures phrase par phrase sur un jeu déjà étiqueté."""
    compte = Counter()
    par_tete = Counter()
    familles = set("ABCDEFGH")
    alertes = sans_pb = teinte_ok = 0
    for e in exs:
        r = analyser(modele, e["texte"], e["registre"], traits_de, confirmation, citations, certitude)
        or_ = cibles(e)
        pred_rouge = r["teinte"] != "aucune"
        compte["rouge", pred_rouge, "rouge" in or_] += 1
        pf = set(r["familles"]) | {c[0] for c in r["criteres"]}
        for f in familles:
            compte["fam:" + f, f in pf, "fam:" + f in or_] += 1
        codes_or = {c for c in or_ if _CRITERE.match(c)}
        for c in set(r["criteres"]) | codes_or:
            compte["critere", c in r["criteres"], c in codes_or] += 1
            par_tete[c, c in r["criteres"], c in codes_or] += 1
        if e["cible"] == "sans problème":
            sans_pb += 1
            alertes += pred_rouge
        attendu = teinte(score(e["criteres"], e["atouts"]))
        teinte_ok += attendu == r["teinte"]

    def f1(nom, source=compte):
        return _f1(source[nom, True, True], source[nom, True, False], source[nom, False, True])

    fam_presentes = [f for f in familles if compte["fam:" + f, True, True] + compte["fam:" + f, False, True]]
    tetes = {}
    for c in sorted({k[0] for k in par_tete}):
        tetes[c] = {"f1": round(f1(c, par_tete), 3),
                    "positifs": par_tete[c, True, True] + par_tete[c, False, True]}
    return {
        "phrases": len(exs),
        "rouge_f1": round(f1("rouge"), 3),
        "rouge_precision": round(compte["rouge", True, True] / max(1, compte["rouge", True, True] + compte["rouge", True, False]), 3),
        "rouge_rappel": round(compte["rouge", True, True] / max(1, compte["rouge", True, True] + compte["rouge", False, True]), 3),
        "familles_f1": {f: round(f1("fam:" + f), 3) for f in sorted(fam_presentes)},
        "familles_f1_macro": round(statistics.mean(f1("fam:" + f) for f in fam_presentes), 3) if fam_presentes else 0.0,
        "criteres_f1_micro": round(f1("critere"), 3),
        "fausses_alertes_sans_probleme": round(alertes / sans_pb, 3) if sans_pb else None,
        "teinte_exacte": round(teinte_ok / len(exs), 3) if exs else 0.0,
        "tetes": tetes,
    }


def elaguer(modele, seuil, decimales=3):
    """Retire les poids de valeur absolue < seuil, arrondit et réindexe les traits."""
    tetes = {}
    for nom, tete in modele["tetes"].items():
        poids = [[i, round(w, decimales)] for i, w in tete["poids"] if abs(w) >= seuil]
        tetes[nom] = {**tete, "poids": [p for p in poids if p[1] != 0]}
    utilises = sorted({i for t in tetes.values() for i, _ in t["poids"]})
    nouveau = {ancien: n for n, ancien in enumerate(utilises)}
    noms = {i: nom for nom, i in modele["traits"].items()}
    for tete in tetes.values():
        tete["poids"] = [[nouveau[i], w] for i, w in tete["poids"]]
    return {**modele, "tetes": tetes,
            "traits": {noms[i]: nouveau[i] for i in utilises},
            "version": modele["version"] + f"/elague-{seuil}"}


def compacter(modele):
    """Même modèle, rangé pour mieux se compresser : traits en liste, écarts entre
    numéros de traits et poids en millièmes. Rend le modèle tel quel si un poids
    est plus précis que le millième ou si les numéros ne se suivent pas."""
    noms = sorted(modele["traits"], key=modele["traits"].get)
    if [modele["traits"][n] for n in noms] != list(range(len(noms))):
        return modele
    tetes = {}
    for nom, tete in modele["tetes"].items():
        poids = sorted(tete["poids"])
        valeurs = [round(w * 1000) for _, w in poids]
        if any(v / 1000 != w for v, (_, w) in zip(valeurs, poids)):
            return modele
        numeros = [i for i, _ in poids]
        tetes[nom] = {**{c: v for c, v in tete.items() if c != "poids"},
                      "indices": [b - a for a, b in zip([0, *numeros], numeros)], "valeurs": valeurs}
    return {**modele, "traits": noms, "tetes": tetes}


def exporter(modele, chemin):
    texte = json.dumps(compacter(modele), ensure_ascii=False, separators=(",", ":"))
    Path(chemin).parent.mkdir(parents=True, exist_ok=True)
    with open(chemin, "w", encoding="utf-8", newline="\n") as f:
        f.write("window.MOTMIROIR_MODELE = " + texte + ";\n")


def _objectif(m):
    return (m["rouge_f1"] + m["familles_f1_macro"]) / 2


def main(argv=None):
    a = argparse.ArgumentParser()
    a.add_argument("base")
    a.add_argument("--sortie", required=True)
    a.add_argument("--rapport", required=True)
    a.add_argument("--min-df", type=int, default=2)
    args = a.parse_args(argv)
    tous = exemples(args.base)
    train = [e for e in tous if e["split"] == "entrainement"]
    val = [e for e in tous if e["split"] == "validation"]
    essais = []
    for lot in LOTS:
        for C in GRILLE_C:
            mesures = []
            for g in GRAINES:
                modele, _ = entrainer(train, val, lot, g, C, args.min_df)
                mesures.append(evaluer(modele, val))
            essai = {"lot": lot, "C": C,
                     "objectif": [round(_objectif(m), 3) for m in mesures],
                     "rouge_f1": [m["rouge_f1"] for m in mesures],
                     "familles_f1_macro": [m["familles_f1_macro"] for m in mesures],
                     "criteres_f1_micro": [m["criteres_f1_micro"] for m in mesures],
                     "fausses_alertes": [m["fausses_alertes_sans_probleme"] for m in mesures]}
            essais.append(essai)
            print(lot, C, essai["objectif"], flush=True)
    choix = max(essais, key=lambda e: statistics.mean(e["objectif"]))
    complet, _ = entrainer(train, val, choix["lot"], 1, choix["C"], args.min_df)
    modele = elaguer(complet, ELAGAGE)
    exporter(modele, args.sortie)
    rapport = {"essais": essais, "choix": {"lot": choix["lot"], "C": choix["C"]},
               "validation": evaluer(modele, val),
               "validation_sans_elagage": evaluer(complet, val),
               "elagage": ELAGAGE,
               "entrainement": {"phrases": len(train), "messages": len({e["message"] for e in train})},
               "tetes": sorted(modele["tetes"]),
               "traits": len(modele["traits"]),
               "taille_octets": Path(args.sortie).stat().st_size}
    with open(args.rapport, "w", encoding="utf-8", newline="\n") as f:
        json.dump(rapport, f, ensure_ascii=False, indent=1)
        f.write("\n")
    print("choix", choix["lot"], choix["C"], "taille", rapport["taille_octets"])


if __name__ == "__main__":
    main()
