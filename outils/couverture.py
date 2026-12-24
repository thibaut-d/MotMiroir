"""La base de référence couvre-t-elle les phrases existantes ? N'affiche que des nombres et des mots, jamais une phrase.

Usage : python -m outils.couverture [SORTIE.json CARTE.svg]
Vecteur d'une phrase : moyenne des vecteurs fastText de ses mots, les mots rares pesant plus, sans la direction commune.
"""
import json
import random
import re
import sys
from collections import Counter

import numpy as np

from entrainement.donnees import exemples
from outils.complement import PRIVE, PUBLIC, _lire
from outils.reference import DOSSIER, VECTEURS, _jsonl

GRAINE, GROUPES, PAR_SOURCE, DECOUPAGES = 7, 200, 3000, 5
MOT = re.compile(r"[^\W\d_]+")


def mots(texte):
    return MOT.findall(texte.lower().replace("’", "'"))


def sources():
    def retenues(chemin):
        return [l["texte"] for l in _jsonl(PUBLIC / chemin) if not l.get("rejets")]
    existantes = {"base": [e["texte"] for e in exemples("donnees/v1/base.jsonl")],
                  "corpus de 2021": [p["texte"] for p in _lire(PRIVE / "corpus.json") if p["usage"] == "apprentissage"],
                  "ajouts": [t for f in ("apprentissage.jsonl", "ajout/apprentissage.jsonl", "cible/apprentissage.jsonl", "cible2/apprentissage.jsonl", "recours/apprentissage.jsonl",
                                         "parle/apprentissage.jsonl", "vocabulaire/apprentissage.jsonl", "classes/apprentissage.jsonl") for t in retenues(f)]}
    anciens = [t for f in ("cible", "recours", "parle", "vocabulaire") for t in retenues(f"{f}/mesure.jsonl")]
    f = DOSSIER / "reference.jsonl"
    phrases = [p for p in _jsonl(f if f.exists() else DOSSIER / "phrases.jsonl") if not p["rejets"]]
    complement = DOSSIER / "cases-complement.jsonl"
    nouvelles = {c["id"] for c in _jsonl(complement)} if complement.exists() else set()
    phrases.sort(key=lambda p: p["id"] in nouvelles)
    return existantes, anciens, [p["texte"] for p in phrases], sum(p["id"] not in nouvelles for p in phrases)


def vecteurs(textes, repere, chemin=VECTEURS):
    """La direction commune est celle des `repere` premières phrases : la mesure ne bouge pas quand la base de test grandit."""
    decoupes = [mots(t) for t in textes]
    voulus, table = {m for d in decoupes for m in d}, {}
    with open(chemin, encoding="utf-8") as f:
        next(f)
        for rang, l in enumerate(f, 1):
            m, reste = l.split(" ", 1)
            if m in voulus:
                v = np.array(reste.split(), dtype=np.float32)
                p = 0.1 / rang  # loi de Zipf
                table[m] = v / np.linalg.norm(v) * (1e-3 / (1e-3 + p))
    X = np.stack([np.mean([table[m] for m in d if m in table] or [np.zeros(300, np.float32)], axis=0) for d in decoupes])
    garde = np.linalg.norm(X, axis=1) > 0
    commune = np.linalg.svd(X[:repere][garde[:repere]], full_matrices=False)[2][0]
    X = X - np.outer(X @ commune, commune)
    return X / np.maximum(np.linalg.norm(X, axis=1, keepdims=True), 1e-9), garde


def atteints(X, centres, rayons):
    """Groupes où tombe au moins une phrase, pas plus loin du centre que 95 % de leurs membres."""
    d = 2 - 2 * X @ centres.T
    k = d.argmin(1)
    return {int(j) for i, j in enumerate(k) if d[i, j] <= rayons[j]}


def richesse(textes, taille, hasard):
    """Mots distincts pour un même nombre de mots écrits."""
    tous = [m for t in hasard.sample(textes, len(textes)) for m in mots(t)]
    return len(set(tous[:taille])) if len(tous) >= taille else None


def main(sortie=None, carte=None):
    from sklearn.cluster import KMeans
    hasard = random.Random(GRAINE)
    existantes, anciens, reference, avant = sources()
    ex = [(s, t) for s, l in existantes.items() for t in hasard.sample(l, min(PAR_SOURCE, len(l)))]
    X, garde = vecteurs([t for _, t in ex] + anciens + reference, len(ex))
    ne, na = len(ex), len(anciens)
    E, A, R = X[:ne][garde[:ne]], X[ne:ne + na][garde[ne:ne + na]], X[ne + na:][garde[ne + na:]]
    premieres = np.array([i < avant for i in range(len(reference))])[garde[ne + na:]]
    g, decoupages = np.random.default_rng(GRAINE), []
    for graine in range(DECOUPAGES):
        km = KMeans(GROUPES, n_init=1, random_state=GRAINE + graine).fit(E)
        centres = km.cluster_centers_ / np.linalg.norm(km.cluster_centers_, axis=1, keepdims=True)
        d = 2 - 2 * E @ centres.T
        k = d.argmin(1)
        decoupages.append((centres, np.array([np.quantile(d[k == j, j], 0.95) if (k == j).any() else -1 for j in range(GROUPES)]), k))
    def part(Z):
        return round(float(np.mean([len(atteints(Z, c, r)) for c, r, _ in decoupages])) / GROUPES, 3)
    def moyenne(Z, n):
        return round(float(np.mean([part(Z[g.choice(len(Z), n, replace=False)]) for _ in range(10)])), 3)
    n = min(len(A), len(R))
    vus = Counter(m for l in existantes.values() for t in l for m in mots(t))
    taille = min(sum(len(mots(t)) for t in anciens), sum(len(mots(t)) for t in reference))
    ref_mots = {m for t in reference for m in mots(t)}
    proche_ref = np.sort(R @ R.T, axis=1)[:, -2]
    proche_anc = np.sort(A @ A.T, axis=1)[:, -2]
    centres, rayons, k = decoupages[0]
    vides = sorted(set(range(GROUPES)) - atteints(R, centres, rayons))
    r = {"phrases": {**{s: len(l) for s, l in existantes.items()}, "anciens jeux": len(anciens), "référence": len(reference)},
         "groupes atteints": {"référence": part(R), "référence sans complément": part(R[premieres]), "tirage au hasard de même taille": moyenne(E, min(len(R), len(E))), "anciens jeux": part(A),
                              f"référence, {n} phrases": moyenne(R, n), f"au hasard, {n} phrases": moyenne(E, n)},
         f"mots distincts pour {taille} mots": {**{s: richesse(l, taille, hasard) for s, l in existantes.items()}, "anciens jeux": richesse(anciens, taille, hasard),
                                               "référence": richesse(reference, taille, hasard)},
         "mots distincts": len(ref_mots), "part absente de toutes les phrases existantes": round(sum(m not in vus for m in ref_mots) / len(ref_mots), 3),
         "ressemblance à la phrase la plus proche (médiane)": {"référence": round(float(np.median(proche_ref)), 3), "anciens jeux": round(float(np.median(proche_anc)), 3)},
         "groupes manqués": []}
    textes_e = [t for (_, t), ok in zip(ex, garde[:ne]) if ok]
    total = Counter(m for t in textes_e for m in set(mots(t)))
    for j in vides:
        membres = [t for t, c in zip(textes_e, k) if c == j]
        c = Counter(m for t in membres for m in set(mots(t)) if len(m) > 3)
        r["groupes manqués"].append({"phrases": len(membres), "mots": sorted(c, key=lambda m: -c[m] ** 2 / total[m])[:8]})
    print(json.dumps(r, ensure_ascii=False, indent=1))
    if sortie:
        with open(sortie, "w", encoding="utf-8", newline="\n") as f:
            json.dump({c: v for c, v in r.items() if c != "groupes manqués"} | {"groupes manqués": len(vides)}, f, ensure_ascii=False, indent=1)
            f.write("\n")
    if carte:
        dessiner(E, A, R, carte)


def dessiner(E, A, R, chemin):
    from sklearn.decomposition import PCA
    from sklearn.manifold import TSNE
    Z = PCA(50, random_state=GRAINE).fit_transform(np.vstack([E, A, R]))
    Y = TSNE(2, perplexity=30, init="pca", random_state=GRAINE).fit_transform(Z)
    Y = (Y - Y.min(0)) / (Y.max(0) - Y.min(0))
    L, H = 760, 700
    def points(P, couleur, r, o):
        return "".join(f'<circle cx="{20 + x * (L - 40):.1f}" cy="{70 + y * (H - 90):.1f}" r="{r}"/>' for x, y in P).join((f'<g fill="{couleur}" fill-opacity="{o}">', "</g>"))
    ne, na = len(E), len(A)
    legende = "".join(f'<circle cx="{x}" cy="50" r="6" fill="{c}"/><text x="{x + 12}" y="55" font-size="15">{t}</text>' for x, c, t in
                      ((30, "#b9bec6", "Phrases existantes"), (230, "#e08a00", "Anciens jeux de test"), (440, "#0b62c4", "Nouvelle base de test")))
    with open(chemin, "w", encoding="utf-8", newline="\n") as f:
        f.write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {L} {H}" font-family="sans-serif"><rect width="{L}" height="{H}" fill="#fff"/>'
                f'<text x="24" y="28" font-size="19" font-weight="700">Chaque point est une phrase ; deux points proches parlent de choses proches</text>{legende}'
                + points(Y[:ne], "#b9bec6", 1.7, .7) + points(Y[ne + na:], "#0b62c4", 2.3, .75) + points(Y[ne:ne + na], "#e08a00", 2.3, .9) + "</svg>\n")


if __name__ == "__main__":
    main(*sys.argv[1:])
