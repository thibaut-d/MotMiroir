"""Quels indices garder ? Paires et triples classés par utilité, morceaux de lettres ou radicaux. N'affiche que des décomptes.

Usage : python -m entrainement.indices trier DOSSIER          (5 plis, toutes les variantes ; reprend les plis déjà faits)
        python -m entrainement.indices comparer DOSSIER SORTIE.json
        python -m entrainement.indices combiner DOSSIER NOUVEAU   (combinaisons des meilleurs choix, fautes de frappe comprises)
        python -m entrainement.indices finir DOSSIER SORTIE.json   (finalistes : 25 plis, seuil calibré, export, bases de test)
        python -m entrainement.indices quantites DOSSIER SORTIE.json   (lot « familier » : combien de paires et de triples)
        python -m entrainement.indices finir-familier DOSSIER QUANTITES.json SORTIE.json
        python -m entrainement.indices finir-prudence DOSSIER SORTIE.json [C]
        python -m entrainement.indices finir-compliments DOSSIER MODELE_EN_LIGNE.js SORTIE.json [x | y]
        python -m entrainement.indices finir-destinataire DOSSIER SORTIE.json [z0 | z | s1 | s2]   (contre le modèle livré, y ; le contrôle neuf reste fermé)
        python -m entrainement.indices adopter DOSSIER   (w : modèle livré, livre.json et 25 mesures ; reprend les plis du dossier)
Règles : docs/superpowers/specs/2026-12-24-indices-design.md et 2026-12-26-familier-design.md
"""
import os

os.environ.setdefault("OMP_NUM_THREADS", "1")

import gzip
import json
import pickle
import random
import re
import shutil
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
from entrainement.pretraitement import PRETRAITEMENT_VERSION, mots, radical, traits, traits_v2

PLIS, BLOC = 5, 10
TENUES = ("vocabulaire-", "classe-", "diverse-", "longue-", "familiere-", "compliment-")  # phrases ajoutées annotées en entier

def tronquer(mot):
    return mot if mot.startswith("<") else mot[:5]


def tous(texte, registre):
    """Anciens indices (mots, paires, lettres, signes), plus triples (w), radicaux (s), paires de radicaux (p) et troncatures (k)."""
    m = mots(texte)
    r = [radical(x) for x in m]
    return [*traits_v2(texte, registre), *{f"w:{a}_{b}_{c}" for a, b, c in zip(m, m[1:], m[2:])},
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


RADICALE = {"radicaux et leurs paires, triples": ("mspw", {})}
COMBINAISONS = {
    "radicaux + 10000 paires + 5000 triples": ("mbws", {"b": 10000, "w": 5000}),
    "radicaux + 5000 paires + 5000 triples": ("mbws", {"b": 5000, "w": 5000}),
    "troncature + 10000 paires + 5000 triples": ("mbwk", {"b": 10000, "w": 5000}),
    "radicaux + troncature + 10000 paires + 5000 triples": ("mbwsk", {"b": 10000, "w": 5000}),
    "radicaux + 10000 paires de radicaux + 5000 triples": ("mspw", {"p": 10000, "w": 5000}),
}
TEMOINS = {"actuel": SOURCES["actuel"], "sans lettres": VARIANTES["sans lettres"]}
# Lot « familier » : des moins aux plus chargées ; la dernière garde tout.
QUANTITES = {"10000 paires + 5000 triples": COMBINAISONS["radicaux + 10000 paires de radicaux + 5000 triples"],
             "20000 paires + 10000 triples": ("mspw", {"p": 20000, "w": 10000}),
             "toutes les paires + 20000 triples": ("mspw", {"w": 20000}),
             **RADICALE}
TOUTES = {**SOURCES, **VARIANTES, **RADICALE, **COMBINAISONS, **{"familier " + n if n not in RADICALE else n: v for n, v in QUANTITES.items()}}


def fauter(texte, graine):
    """Une faute de frappe dans un mot d'au moins 5 lettres : lettre oubliée, doublée ou inversée avec la suivante."""
    g = random.Random(f"{graine}{texte}")
    longs = list(re.finditer(r"[a-zà-öø-ÿ]{5,}", texte))
    if not longs:
        return texte
    m = g.choice(longs)
    i = g.randrange(m.start() + 1, m.end() - 1)
    milieu = g.choice(("", texte[i] * 2, None))
    return texte[:i] + texte[i + 1] + texte[i] + texte[i + 2:] if milieu is None else texte[:i] + milieu + texte[i + 1:]


def tenue(message, numero):
    """Phrase ajoutée mise de côté dans ce pli."""
    message = str(message)
    return message.startswith(TENUES) and (int(message.rsplit("-", 1)[1]) - 1) // BLOC % PLIS == numero


def donnees_du_tri(numero, variante="u"):
    from entrainement.mesure_vocabulaire import preparer
    originaux, donnees, evaluation = preparer(variante, numero)
    cotees = [e for e in donnees if tenue(e["message"], numero)]
    return originaux, [e for e in donnees if not tenue(e["message"], numero)], evaluation + cotees


def noter(modele, evaluation, traits_de, tetes):
    p = [probabilites(modele, sans_citations(e["texte"]), e["registre"], traits_de) for e in evaluation]
    return np.array([[x.get(n, 0.0) for n in tetes] for x in p])


def octets(modele):
    return len(gzip.compress(json.dumps(compacter(modele), ensure_ascii=False, separators=(",", ":")).encode(), 9))


def fichier(dossier, nom, numero):
    return Path(dossier) / f"{nom.replace(' ', '_').replace('+', 'et')}-{numero}.npz"


def mesurer(dossier, nom, numero, variante="u"):
    from entrainement.validation_croisee import REGLAGES
    chemin = fichier(dossier, nom, numero)
    if chemin.exists():
        return nom, numero
    originaux, donnees, evaluation = donnees_du_tri(numero, variante)
    familles, combien = TOUTES[nom]
    gardes = {}
    for f, n in combien.items():
        source = next(iter(RADICALE)) if "p" in familles and "w" in familles else "tous les triples" if "w" in f or "w" in familles else "actuel"
        u = json.loads(fichier(dossier, source, numero).with_suffix(".json").read_text(encoding="utf-8"))
        choisis = meilleurs(u, f, int(n * sum(t[0] in f for t in u)) if n < 1 else n)
        gardes.update({x: {t for t in choisis if t[0] == x} for x in f})
    traits_de = choisir(familles, gardes)
    complet, _ = ajuster(originaux, donnees, originaux[:1], graine=1, traits_de=traits_de, **REGLAGES)
    if nom in SOURCES or nom in RADICALE:
        chemin.with_suffix(".json").write_text(json.dumps(utilites(complet, donnees, traits_de), ensure_ascii=False), encoding="utf-8")
    modele = elaguer(complet, ELAGAGE)
    tetes = sorted(modele["tetes"])
    y = np.array([[n in cibles(e) for n in tetes] for e in evaluation])
    su = np.array([[n in e.get("connus", (n,)) for n in tetes] for e in evaluation])
    connus = {t[2:] for e in donnees for t in ("m:" + x for x in mots(e["texte"]))}
    fautives = [{**e, "texte": fauter(e["texte"], 7)} for e in evaluation]
    np.savez_compressed(chemin, p=noter(modele, evaluation, traits_de, tetes), pf=noter(modele, fautives, traits_de, tetes), y=y, su=su, tetes=tetes, octets=octets(modele),
                        traits=len(modele["traits"]), inconnu=[bool(set(mots(e["texte"])) - connus) for e in evaluation])
    return nom, numero


def combiner(dossier, nouveau):
    Path(nouveau).mkdir(parents=True, exist_ok=True)
    for n in range(PLIS):
        shutil.copy(fichier(dossier, "tous les triples", n).with_suffix(".json"), nouveau)
    trier(nouveau, ({**RADICALE, **TEMOINS}, COMBINAISONS))


def trier(dossier, etapes=(SOURCES, VARIANTES), variante="u"):
    Path(dossier).mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(10) as e:
        for noms in etapes:
            for t in [e.submit(mesurer, dossier, v, n, variante) for v in noms for n in range(PLIS)]:
                print(*t.result(), flush=True)


def reunir(dossier, nom):
    plis = [np.load(fichier(dossier, nom, n)) for n in range(PLIS)]
    tetes = sorted(set.intersection(*(set(p["tetes"]) for p in plis)))
    def colonnes(p, c):
        ordre = {t: i for i, t in enumerate(p["tetes"])}
        return p[c][:, [ordre[t] for t in tetes]]
    return {"tetes": tetes, **{c: np.vstack([colonnes(p, c) for p in plis]) for c in ("p", "y", "su", *(["pf"] if "pf" in plis[0] else []))},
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
                 **({"fautes": dict(zip(cles, map(float, scores({**d, "p": d["pf"]}, toutes))))} if "pf" in d else {}),
                 "retenue": bool(bas[0] >= -0.01 and bas[1] >= -0.01)}


def comparer(dossier, sortie):
    noms = [n for n in TOUTES if all(fichier(dossier, n, k).exists() for k in range(PLIS))]
    with ProcessPoolExecutor(10) as e:
        r = dict(e.map(comparer_variante, [dossier] * len(noms), noms))
    Path(sortie).write_text(json.dumps(r, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    for n, x in r.items():
        i = x["mots_inconnus"]
        f = " | fautes " + " ".join(f"{100*v:.1f}" for v in x["fautes"].values()) if "fautes" in x else ""
        print(f"{n:52} {x['octets']/1e6:.2f} Mo {x['traits']:6} | " + " ".join(f"{c} {100*x['scores'][c]:.1f} {x['ecarts'][c]}" for c in x["ecarts"])
              + f" | inconnus ({i['phrases']}) {100*i['reperer']:.1f} {100*i['nommer']:.1f} {f} | {'oui' if x['retenue'] else 'non'}")


FINALISTES = {"x": ("mbwk", {"b": 10000, "w": 5000}), "y": ("mspw", {"p": 10000, "w": 5000}), "z": ("mbwk", {"b": 5000, "w": 5000})}
COMPLIMENTS = {"compliments": "donnees/v1/reference-compliments/reference.jsonl", "controle": "donnees/v1/controle-compliments/reference.jsonl"}
BASES = {"reference": "donnees/v1/reference/reference.jsonl", "longues": "donnees/v1/reference-longues/reference.jsonl"}


def apprendre_finalistes(dossier, familles, numero, finalistes=None, variante="u"):
    """{finaliste: (modèle, notes hors pli)} pour les finalistes de ces familles ; le classement n'utilise que les phrases du pli."""
    from entrainement.calibrage import noter as noter_rouge
    from entrainement.mesure_vocabulaire import preparer
    from entrainement.validation_croisee import REGLAGES
    chemin = Path(dossier) / f"final-{familles}-{numero}.pkl"
    if chemin.exists():
        return pickle.loads(chemin.read_bytes())
    originaux, donnees, evaluation = preparer(variante, numero)

    def ajuste(traits_de):
        return ajuster(originaux, donnees, originaux[:1], graine=1, traits_de=traits_de, **REGLAGES)[0]
    u, sortie = utilites(ajuste(choisir(familles)), donnees, choisir(familles)), {}
    for nom, (f, combien) in (finalistes or FINALISTES).items():
        if f == familles:
            traits_de = choisir(f, {g: meilleurs(u, g, n) for g, n in combien.items()})
            modele = elaguer(ajuste(traits_de), ELAGAGE)
            sortie[nom] = modele, evaluation, noter_rouge(modele, evaluation, traits_de)
    chemin.write_bytes(pickle.dumps(sortie))
    return sortie


def detailler_pli(modele, evaluation, familles):
    from entrainement.validation_croisee import detailler
    return detailler(modele, evaluation, choisir(familles))


def finir(dossier, sortie, finalistes=None, variante="u"):
    finalistes = finalistes or FINALISTES
    from entrainement import mesure_reference as mr
    from entrainement.calibrage import au_seuil, seuil_calibre, seuils_croises, taux
    from entrainement.decision import ecart, pertes
    from entrainement.entrainer import exporter
    from entrainement.inference import charger_modele
    Path(dossier).mkdir(parents=True, exist_ok=True)
    tout, r = choisir("mbcwspk"), {"calibrage": {}}  # le vocabulaire de chaque modèle fait le tri
    chemins = {"en ligne": mr.LIVRE}
    with ProcessPoolExecutor(10) as e:
        taches = {(f, n): e.submit(apprendre_finalistes, dossier, f, n, finalistes, variante) for n in (None, *range(25)) for f in dict.fromkeys(f for f, _ in finalistes.values())}
        stockes = json.loads(Path("entrainement/validation-croisee.json").read_text(encoding="utf-8"))["mesures"]["N+llm+ajout-u"]
        mesures = {"u": [stockes[str(n)] for n in range(25)]}
        for v, (f, _) in finalistes.items():
            faits = [taches[f, n].result()[v] for n in range(25)]
            notes = [x[2] for x in faits]
            tous_ = [x for p in notes for x in p]
            seuil = seuil_calibre(tous_)
            mesures[v] = list(e.map(detailler_pli, [au_seuil(m, s) for (m, _, _), s in zip(faits, seuils_croises(notes))], [x[1] for x in faits], [f] * 25))
            chemins[v] = str(Path(dossier) / f"{v}.js")
            exporter(au_seuil(taches[f, None].result()[v][0], seuil), chemins[v])
            r["calibrage"][v] = {"seuil": seuil, **taux(tous_, seuil), "traits": dict(Counter(t[0] for t in charger_modele(chemins[v])["traits"])),
                                 "ecarts": {c: [round(x, 4) for x in ecart(mesures, v, "u", c)] for c in ("objectif", "fausses_alertes", "rouge_rappel", "familles_f1_macro")},
                                 "pertes": {g: round(x, 3) for g, x in sorted(pertes(mesures, v, "u").items(), key=lambda c: c[1])[:8]}}
            print("==", v, json.dumps(r["calibrage"][v], ensure_ascii=False), flush=True)
    for base, chemin in BASES.items():
        phrases = mr.lire(chemin)
        vues = {n: mr.observer(charger_modele(c), phrases, tout) for n, c in chemins.items()}
        r[base] = {n: {"octets": len(gzip.compress(Path(c).read_bytes(), 9)), **mr.decompte(phrases, vues[n]),
                       **(mr.comparer(phrases, vues["en ligne"], vues[n]) if n != "en ligne" else {})} for n, c in chemins.items()}
        for n, x in r[base].items():
            print(base, n, {c: x[c] for c in ("octets", "reperees", "nommees", "anodines_colorees")}, x.get("ecarts"), x.get("criteres_en_recul_net"), x.get("conditions"))
    r["parle"] = {n: compter_parle(charger_modele(c), tout) for n, c in chemins.items()}
    print("parlé", json.dumps(r["parle"], ensure_ascii=False))
    Path(sortie).write_text(json.dumps(r, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")


def finir_destinataire(dossier, sortie, v="z0"):
    """Variante z0 ou z contre y : plis, jeux déjà vus avec le destinataire puis sans, et conditions 1, 2, 3 et 6 de la règle."""
    from entrainement import calibrage as ca
    from entrainement import mesure_reference as mr
    from entrainement.decision import ENRICHI, ecart, pertes
    from entrainement.entrainer import exporter
    from entrainement.inference import charger_modele
    Path(dossier).mkdir(parents=True, exist_ok=True)
    combien = QUANTITES["10000 paires + 5000 triples"][1]
    with ProcessPoolExecutor(10) as e:
        neufs = {n: e.submit(apprendre_prudence, dossier, combien, 1.0, n, v) for n in (None, *range(25))}
        faits = [neufs[n].result() for n in range(25)]
        couleurs, toutes = [f[2] for f in faits], [x for f in faits for x in f[3]]
        tous = [x for p in couleurs for x in p]
        seuil = ca.seuil_calibre(tous)
        raison = ca.seuil_des_raisons(toutes, seuil, ca.JUSTESSE)
        regles = [ca.raisons_au_seuil(ca.au_seuil(f[0], s), raison) for f, s in zip(faits, ca.seuils_croises(couleurs))]
        stockes = json.loads(Path("entrainement/validation-croisee.json").read_text(encoding="utf-8"))["mesures"][ENRICHI]
        mesures = {"y": [stockes[str(n)] for n in range(25)], v: list(e.map(detailler_pli, regles, [f[1] for f in faits], ["mspw"] * 25))}
    chemin = str(Path(dossier) / f"{v}.js")
    final = ca.raisons_au_seuil(ca.au_seuil(neufs[None].result()[0], seuil), raison)
    if v in ("s1", "s2", "s4", "s5", "s6", "s7"):  # la liste d'injures fait partie du candidat ; les plis, eux, jugent le modèle seul
        from entrainement.injures import lire as lire_injures
        final = {**final, "injures": lire_injures()}
    if v in ("s4", "s5", "s6", "s7"):  # comme le modèle livré
        from entrainement.controle_seuil import avec_seuil
        final = avec_seuil(final)
    if v in ("s5", "s6", "s7"):
        from entrainement.eloges import lire as lire_eloges
        final = {**final, "eloges": lire_eloges()}
    exporter(final, chemin)
    perdus = {g: round(x, 3) for g, x in sorted(pertes(mesures, v, "y").items(), key=lambda k: k[1])}
    r = {"calibrage": {"seuil": seuil, **ca.taux(tous, seuil), "seuil_des_raisons": raison, "justesse": ca.justesse(toutes, seuil, raison),
                       "ecarts": {k: [round(x, 4) for x in ecart(mesures, v, "y", k)] for k in ("objectif", "fausses_alertes", "rouge_rappel", "familles_f1_macro")}, "pertes": perdus}}
    chemins = {"en ligne": mr.LIVRE, v: chemin}
    tout = choisir("mbcwspk")
    for jeu, base in {**BASES, **COMPLIMENTS}.items():
        phrases = mr.lire(base)
        for mode in ("donne", "non_precise"):
            if mode == "non_precise":
                phrases = [{**p, "registre": mode} for p in phrases]
            r[f"{jeu}, {mode}"] = {n: compter_modes(charger_modele(c), phrases, tout) for n, c in chemins.items()}
            print(jeu, mode, r[f"{jeu}, {mode}"], flush=True)
    comparer_en_ligne(r, chemins, sortie)
    r["conditions"] = conditions_destinataire(r, v)
    Path(sortie).write_text(json.dumps(r, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"calibrage": r["calibrage"], "conditions": r["conditions"]}, ensure_ascii=False, indent=1))


def compter_modes(modele, phrases, traits_de):
    """Anodines colorées et prises pour une insulte ; problèmes repérés et nommés ; raisons ; A1 affiché à raison et à tort."""
    from entrainement.inference import analyser
    n = {"anodines": [0, 0], "fausses_insultes": 0, "reperees": 0, "nommees": 0, "problemes": 0, "raisons": [0, 0], "A1_justes": 0, "A1_a_tort": 0}
    for p in phrases:
        r = analyser(modele, p["texte"], p["registre"], traits_de)
        vus, vrais, coloree = set(r["criteres"]), set(p["criteres"]), r["teinte"] != "aucune"
        n["raisons"][0] += len(vus & vrais)
        n["raisons"][1] += len(vus)
        if "A1" in vus:
            n["A1_justes" if "A1" in vrais else "A1_a_tort"] += 1
        statut = p.get("statut") or ("anodine" if p["sorte"] == "voisine" else "probleme")
        if statut == "anodine":
            n["anodines"][0] += coloree
            n["anodines"][1] += 1
            n["fausses_insultes"] += "A2" in vus
        elif statut == "probleme":
            n["problemes"] += 1
            n["reperees"] += coloree
            n["nommees"] += bool(vus & vrais)
    return n


def conditions_destinataire(r, v):
    """Conditions 1, 2, 3 et 6 ; les conditions 4 et 5 portent sur le contrôle neuf."""
    def sans_recul(x):
        e = x["ecarts"]
        return not x["criteres_en_recul_net"] and e["reperees"][2] >= 0 and e["nommees"][2] >= 0 and e["anodines_colorees"][1] <= 0
    ref, lon = r["reference"], r["longues"][v]
    a, b, p = r["reference, non_precise"][v], r["longues, non_precise"][v], r["parle"][v]
    justes = [x["raisons"][0] / x["raisons"][1] for x in (ref["en ligne"], ref[v])]
    q = r["calibrage"]["pertes"]
    return {"1 reference": ref[v]["ecarts"]["note"][1] >= -0.02 and sans_recul(ref[v]), "1 longues": lon["ecarts"]["note"][0] >= -0.02 and sans_recul(lon),
            "1 raisons justes": justes[1] >= justes[0],
            "2 reference": a["anodines"][0] <= 203 and a["reperees"] >= 907 and a["nommees"] >= 684,
            "2 longues": b["anodines"][0] <= 55 and b["reperees"] >= 161 and b["nommees"] >= 120,
            "3 parle": p["problemes"][1] >= 343 and p["D1"][1] >= 44 and p["anodine"][0] <= 76,
            "6 plis": all(q[g] >= -0.02 for g in ("21+ mots", "A1", "H1"))}


def compter_parle(modele, traits_de):
    """Français parlé et menaces, jeux de mesure et de contrôle réunis : {type: [colorées, nommées, total]}, et le total des problèmes."""
    from entrainement.inference import analyser
    from entrainement.mesure_nommer import lire
    n = {}
    for l in [x for lot in ("parle", "recours") for jeu in ("mesure", "controle") for x in lire(lot, jeu)]:
        r = analyser(modele, l["texte"], "non_precise", traits_de)
        for cle in (l["type"], *(["problemes"] if l["type"] != "anodine" else [])):
            c = n.setdefault(cle, [0, 0, 0])
            c[0] += r["teinte"] != "aucune"
            c[1] += l["type"] in r["criteres"]
            c[2] += 1
    return n


def quantites(dossier, sortie):
    """La meilleure somme « repérer » + « nommer » ; à moins de 0,3 point, la moins chargée."""
    noms = ["familier " + n if n not in RADICALE else n for n in QUANTITES]
    trier(dossier, (RADICALE, noms), "w")
    r = {}
    for n in noms:
        d = reunir(dossier, n)
        r[n] = {"octets": d["octets"], "traits": d["traits"], **dict(zip(("reperer", "nommer", "rappel_a_10"), scores(d, np.arange(len(d["p"])))))}
        print(n, r[n])
    retenue = moins_chargee({n: 100 * (x["reperer"] + x["nommer"]) for n, x in r.items()})
    print("retenue :", retenue)
    Path(sortie).write_text(json.dumps({"variantes": r, "retenue": retenue}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")


def moins_chargee(sommes, marge=0.3):
    """Première, dans l'ordre donné, à moins de « marge » de la meilleure."""
    return next(n for n, s in sommes.items() if s > max(sommes.values()) - marge)


def apprendre_reference(numero):
    """Le modèle en ligne réappris sans le pli : ses notes de couleur et de raisons."""
    from entrainement.calibrage import noter as noter_rouge, noter_raisons
    from entrainement.mesure_vocabulaire import apprendre
    modele, evaluation = apprendre("u", numero)
    return noter_rouge(modele, evaluation, traits_v2), noter_raisons(modele, evaluation, traits_v2)


SANS_DESTINATAIRE = ("z0", "z", "s1", "s2", "s4", "s5", "s6", "s7")  # « non précisé » n'est plus un indice ; un destinataire connu est appris avec et sans


def sans_destinataire(donnees, familles="mspw", min_df=2):
    """(phrases, indices permis) : chaque phrase au destinataire connu est vue avec et sans lui, à demi-poids.
    Les fréquences sont comptées avant : une phrase vue deux fois ne rend pas ses mots plus courants."""
    tout = choisir(familles)
    n = Counter(t for e in donnees for t in set(tout(e["texte"], e["registre"])))
    gardes = {}
    for t, k in n.items():
        gardes.setdefault(t[0], set())
        if k >= min_df and t != "r:non_precise":
            gardes[t[0]].add(t)
    doubles = []
    for e in donnees:
        if e["registre"] == "non_precise":
            doubles.append(e)
        else:
            demi = {**e, "poids": e.get("poids", 1.0) / 2}
            doubles += [demi, {**demi, "registre": "non_precise"}]
    return doubles, gardes


def apprendre_prudence(dossier, combien, c, numero, variante="w"):
    """(modèle, évaluation, notes de couleur, notes de raisons) avec le réglage C = c. Un dossier par variante."""
    from entrainement.calibrage import noter as noter_rouge, noter_raisons
    from entrainement.mesure_vocabulaire import preparer
    from entrainement.validation_croisee import REGLAGES
    chemin = Path(dossier) / f"prudence-{c}-{numero}.pkl"
    if chemin.exists():
        return pickle.loads(chemin.read_bytes())
    originaux, donnees, evaluation = preparer(variante, numero)

    apprises, permis = sans_destinataire(donnees, "mspw", REGLAGES["min_df"]) if variante in SANS_DESTINATAIRE else (donnees, {})

    def ajuste(traits_de):
        return ajuster(originaux, apprises, originaux[:1], graine=1, traits_de=traits_de, **{**REGLAGES, "C": c})[0]
    tout = choisir("mspw", permis)
    u = utilites(ajuste(tout), donnees, tout)
    traits_de = choisir("mspw", {**permis, **{g: meilleurs(u, g, n) for g, n in combien.items()}})
    modele = elaguer(ajuste(traits_de), ELAGAGE)
    r = modele, evaluation, noter_rouge(modele, evaluation, traits_de), noter_raisons(modele, evaluation, traits_de)
    chemin.write_bytes(pickle.dumps(r))
    return r


def finir_prudence(dossier, sortie, c="1.0"):
    """Variante w au réglage C = c, seuils de couleur et de raisons calibrés, puis les mêmes comparaisons que « finir »."""
    from entrainement import calibrage as ca
    from entrainement import mesure_reference as mr
    from entrainement.decision import ecart, pertes
    from entrainement.entrainer import exporter
    from entrainement.inference import charger_modele
    Path(dossier).mkdir(parents=True, exist_ok=True)
    c, combien = float(c), QUANTITES["10000 paires + 5000 triples"][1]
    with ProcessPoolExecutor(10) as e:
        ref = [e.submit(apprendre_reference, n) for n in range(25)]
        neufs = {n: e.submit(apprendre_prudence, dossier, combien, c, n) for n in (None, *range(25))}
        ref, faits = [t.result() for t in ref], [neufs[n].result() for n in range(25)]
        voulue, affichees = ca.justesse([x for _, l in ref for x in l], ca.seuil_calibre([x for l, _ in ref for x in l]), 0.5)
        couleurs, notes = [f[2] for f in faits], [f[3] for f in faits]
        tous, toutes = [x for p in couleurs for x in p], [x for p in notes for x in p]
        seuil = ca.seuil_calibre(tous)
        raison = ca.seuil_des_raisons(toutes, seuil, voulue)
        regles = [ca.raisons_au_seuil(ca.au_seuil(m, s), raison) for (m, *_), s in zip(faits, ca.seuils_croises(couleurs))]
        stockes = json.loads(Path("entrainement/validation-croisee.json").read_text(encoding="utf-8"))["mesures"]["N+llm+ajout-u"]
        mesures = {"u": [stockes[str(n)] for n in range(25)], "w": list(e.map(detailler_pli, regles, [f[1] for f in faits], ["mspw"] * 25))}
    chemin = str(Path(dossier) / "w.js")
    exporter(ca.raisons_au_seuil(ca.au_seuil(neufs[None].result()[0], seuil), raison), chemin)
    r = {"C": c, "calibrage": {"seuil": seuil, **ca.taux(tous, seuil), "justesse_en_ligne": [voulue, affichees], "seuil_des_raisons": raison,
                              "justesse": ca.justesse(toutes, seuil, raison), "justesse_a_0,5": ca.justesse(toutes, seuil, 0.5),
                              "ecarts": {k: [round(x, 4) for x in ecart(mesures, "w", "u", k)] for k in ("objectif", "fausses_alertes", "rouge_rappel", "familles_f1_macro")},
                              "pertes": {g: round(x, 3) for g, x in sorted(pertes(mesures, "w", "u").items(), key=lambda k: k[1])[:8]}}}
    print(json.dumps(r, ensure_ascii=False), flush=True)
    comparer_en_ligne(r, {"en ligne": mr.LIVRE, "w": chemin}, sortie)


def adopter(dossier):
    """Livre la variante de decision.ENRICHI : seuils de couleur et de raisons calibrés, ce qu'il a appris, et 25 mesures aux seuils des autres plis."""
    import hashlib
    from entrainement import calibrage as ca
    from entrainement import mesure_vocabulaire as mvo
    from entrainement.controle_seuil import avec_seuil
    from entrainement.eloges import lire as lire_eloges
    from entrainement.injures import lire as lire_injures
    from entrainement.decision import ENRICHI, PRUDENCE
    from entrainement.donnees import exemples
    from entrainement.entrainer import exporter
    from entrainement.finaliser import LIVRE as DESCRIPTION, decrire
    from entrainement.validation_croisee import _ecrire, detailler
    Path(dossier).mkdir(parents=True, exist_ok=True)
    c, v, combien = PRUDENCE, ENRICHI.rsplit("-", 1)[1], QUANTITES["10000 paires + 5000 triples"][1]
    with ProcessPoolExecutor(10) as e:
        final = e.submit(apprendre_prudence, dossier, combien, c, None, v)
        faits = list(e.map(apprendre_prudence, [dossier] * 25, [combien] * 25, [c] * 25, range(25), [v] * 25))
        tous, toutes = [x for f in faits for x in f[2]], [x for f in faits for x in f[3]]
        seuil = ca.seuil_calibre(tous)
        raison = ca.seuil_des_raisons(toutes, seuil, ca.JUSTESSE)
        mesures = list(e.map(detailler, [ca.raisons_au_seuil(ca.au_seuil(f[0], s), raison) for f, s in zip(faits, ca.seuils_croises([f[2] for f in faits]))], [f[1] for f in faits], [traits] * 25))
        # Les listes d'injures et d'éloges et le seuil sans destinataire s'ajoutent au modèle livré ; les plis, eux, jugent le modèle seul.
        modele = {**avec_seuil(ca.raisons_au_seuil(ca.au_seuil(final.result()[0], seuil), raison)), "injures": lire_injures(), "eloges": lire_eloges()}
    messages = len({x["message"] for x in exemples("donnees/v1/base.jsonl") if x["split"] != "test"})
    modele = {**modele, "pretraitement": PRETRAITEMENT_VERSION, "version": f"base-v1/{ENRICHI}/{messages}-messages/" + modele["version"]}
    exporter(modele, mvo.LIVRE)
    calibrage = {"seuil": seuil, "plafond": ca.PLAFOND, **{k: round(v, 4) for k, v in ca.taux(tous, seuil).items()},
                 "seuil_des_raisons": raison, "justesse_des_raisons": round(ca.justesse(toutes, seuil, raison)[0], 4)}
    texte = json.dumps({"modele": hashlib.sha256(Path(mvo.LIVRE).read_bytes()).hexdigest()[:16], "calibrage": calibrage, **decrire(mvo.preparer(v)[1], modele["version"])}, ensure_ascii=False, indent=1)
    DESCRIPTION.write_text(texte + "\n", encoding="utf-8", newline="\n")
    chemin = Path("entrainement/validation-croisee.json")
    rapport = json.loads(chemin.read_text(encoding="utf-8"))
    rapport["mesures"][ENRICHI] = {str(n): m for n, m in enumerate(mesures)}
    _ecrire(chemin, rapport)
    print(modele["version"], calibrage)
    for k in ("rouge_rappel", "rouge_precision", "rouge_f1", "fausses_alertes"):
        print(k, round(sum(m[k] for m in mesures) / 25, 4))


def finir_compliments(dossier, en_ligne, sortie, v="x"):
    """Variante x ou y contre le modèle en ligne : les comparaisons de « finir-prudence », puis le test des compliments."""
    from entrainement import calibrage as ca
    from entrainement import mesure_reference as mr
    from entrainement.decision import ecart, pertes
    from entrainement.entrainer import exporter
    from entrainement.inference import charger_modele
    Path(dossier).mkdir(parents=True, exist_ok=True)
    combien = QUANTITES["10000 paires + 5000 triples"][1]
    with ProcessPoolExecutor(10) as e:
        neufs = {n: e.submit(apprendre_prudence, dossier, combien, 1.0, n, v) for n in (None, *range(25))}
        faits = [neufs[n].result() for n in range(25)]
        couleurs, toutes = [f[2] for f in faits], [x for f in faits for x in f[3]]
        tous = [x for p in couleurs for x in p]
        seuil = ca.seuil_calibre(tous)
        raison = ca.seuil_des_raisons(toutes, seuil, ca.JUSTESSE)
        regles = [ca.raisons_au_seuil(ca.au_seuil(f[0], s), raison) for f, s in zip(faits, ca.seuils_croises(couleurs))]
        stockes = json.loads(Path("entrainement/validation-croisee.json").read_text(encoding="utf-8"))["mesures"]["N+llm+ajout-u"]
        mesures = {"u": [stockes[str(n)] for n in range(25)], v: list(e.map(detailler_pli, regles, [f[1] for f in faits], ["mspw"] * 25))}
    chemin = str(Path(dossier) / f"{v}.js")
    exporter(ca.raisons_au_seuil(ca.au_seuil(neufs[None].result()[0], seuil), raison), chemin)
    r = {"calibrage": {"seuil": seuil, **ca.taux(tous, seuil), "seuil_des_raisons": raison, "justesse": ca.justesse(toutes, seuil, raison),
                       "ecarts": {k: [round(x, 4) for x in ecart(mesures, v, "u", k)] for k in ("objectif", "fausses_alertes", "rouge_rappel", "familles_f1_macro")},
                       "pertes": {g: round(x, 3) for g, x in sorted(pertes(mesures, v, "u").items(), key=lambda k: k[1])[:8]}}}
    chemins = {"en ligne": en_ligne, v: chemin}
    for jeu, base in COMPLIMENTS.items():
        if v == "y" or jeu == "compliments":
            r[jeu] = {n: compter_compliments(charger_modele(c), mr.lire(base), choisir("mbcwspk")) for n, c in chemins.items()}
    print(json.dumps(r, ensure_ascii=False), flush=True)
    comparer_en_ligne(r, chemins, sortie)


def compter_compliments(modele, phrases, traits_de):
    """Compliments colorés, vus comme une insulte ; problèmes repérés, nommés : [compte, total]."""
    from entrainement.inference import analyser
    vues = [(p, analyser(modele, p["texte"], p["registre"], traits_de)) for p in phrases]
    sinceres, problemes = ([x for x in vues if (x[0]["sorte"] == "voisine") == s] for s in (True, False))
    return {"compliments_colores": [sum(r["teinte"] != "aucune" for _, r in sinceres), len(sinceres)], "compliments_insultes": [sum("A2" in r["criteres"] for _, r in sinceres), len(sinceres)],
            "problemes_reperes": [sum(r["teinte"] != "aucune" for _, r in problemes), len(problemes)], "problemes_nommes": [sum(bool(set(r["criteres"]) & set(p["criteres"])) for p, r in problemes), len(problemes)]}


def comparer_en_ligne(r, chemins, sortie):
    from entrainement import mesure_reference as mr
    from entrainement.inference import charger_modele
    tout, modeles = choisir("mbcwspk"), {n: charger_modele(c) for n, c in chemins.items()}
    for base, chemin in BASES.items():
        phrases = mr.lire(chemin)
        vues = {n: mr.observer(m, phrases, tout) for n, m in modeles.items()}
        r[base] = {n: {"octets": len(gzip.compress(Path(chemins[n]).read_bytes(), 9)), **mr.decompte(phrases, vues[n]), "raisons": compter_raisons(m, [(p["texte"], p["registre"], set(p["criteres"])) for p in phrases], tout),
                       **(mr.comparer(phrases, vues["en ligne"], vues[n]) if n != "en ligne" else {})} for n, m in modeles.items()}
        for n, x in r[base].items():
            print(base, n, {c: x[c] for c in ("octets", "reperees", "nommees", "anodines_colorees", "raisons")}, x.get("ecarts"), x.get("criteres_en_recul_net"), x.get("conditions"))
    from entrainement.mesure_nommer import lire
    parle = [(l["texte"], "non_precise", set(l["notes"]) | ({l["type"]} - {"anodine"})) for lot in ("parle", "recours") for jeu in ("mesure", "controle") for l in lire(lot, jeu)]
    r["parle"] = {n: {**compter_parle(m, tout), "raisons": compter_raisons(m, parle, tout)} for n, m in modeles.items()}
    for n, x in r["parle"].items():
        print("parlé", n, x)
    Path(sortie).write_text(json.dumps(r, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")


def compter_raisons(modele, phrases, traits_de):
    """[justes, affichées]"""
    from entrainement.inference import analyser
    vues = [(set(analyser(modele, t, r, traits_de)["criteres"]), k) for t, r, k in phrases]
    return [sum(len(a & k) for a, k in vues), sum(len(a) for a, _ in vues)]


def finir_familier(dossier, choix, sortie):
    retenue = json.loads(Path(choix).read_text(encoding="utf-8"))["retenue"]
    finir(dossier, sortie, {"w": TOUTES[retenue]}, "w")


if __name__ == "__main__":
    {"trier": trier, "comparer": comparer, "combiner": combiner, "finir": finir, "quantites": quantites, "finir-familier": finir_familier, "finir-prudence": finir_prudence, "finir-compliments": finir_compliments, "finir-destinataire": finir_destinataire, "adopter": adopter}[sys.argv[1]](*sys.argv[2:])
