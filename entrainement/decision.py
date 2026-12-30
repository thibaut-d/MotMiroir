"""Intervalle corrigé pour plis répétés et règles de décision, fixées avant les mesures.

Voir docs/superpowers/specs/2026-12-21-nettoyage-augmentation-design.md, « Mesure ».
"""
import math
import statistics

from scipy.stats import t

GARDE_FOU = -0.01
PERTE_DE_RAPPEL = -0.10
ALERTES_COURTES = 0.01
PERTE_PAR_TYPE, PASSAGES_MIN = -0.05, 100  # 20 phrases, vues chacune dans 5 plis
COMPLEMENTS = ("N+llm+complement", "N+llm+complement-equilibre")
AJOUTS = {"N+llm+ajout-a": (0.1, 0.5), "N+llm+ajout-b": (0.1, 1), "N+llm+ajout-c": (0.5, 1),
          "N+llm+ajout-d": (0.5, 1), "N+llm+ajout-e": (0.5, 1), "N+llm+ajout-f": (0.5, 1.5),
          "N+llm+ajout-g": (0.5, 1), "N+llm+ajout-h": (0.5, 1.5)}  # corpus, ajout
CIBLES = ("N+llm+ajout-e", "N+llm+ajout-f")
POLIES = ("N+llm+ajout-g", "N+llm+ajout-h")
# Même apprentissage que g ; poids retirés sous le seuil, puis arrondis : (seuil, décimales).
LEGERES = {"N+llm+ajout-g-leger3": (0.03, 2), "N+llm+ajout-g-leger2": (0.02, 2),
           "N+llm+ajout-g-livre": (0.01, 3)}
# Menaces et grossièretés, comparées au modèle en ligne ; élaguées comme lui avant la mesure.
EN_LIGNE = "N+llm+ajout-g-livre"
RECOURS = {"N+llm+ajout-i": (0.5, 1), "N+llm+ajout-j": (0.5, 1.5)}  # corpus, ajout
# Français parlé, en plus des précédentes : nommer le problème, pas seulement le repérer.
PARLEES = {"N+llm+ajout-k": (0.5, 1), "N+llm+ajout-l": (0.5, 1.5),  # corpus, ajout
           "N+llm+ajout-m": (0.5, 1), "N+llm+ajout-n": (0.5, 1.5)}
ENRICHI = "N+llm+ajout-s7"  # modèle livré : ajout-y, appris avec et sans destinataire, plus les jugements, les saisies courtes et les images, à poids fort, et les constats en « toujours » ; listes d'injures et d'éloges en plus (injures.py, eloges.py)
SEUIL_NON_PRECISE = 0.40  # seuil de couleur quand le destinataire n'est pas précisé
PRUDENCE = 1.0  # réglage C du modèle livré
AVEC_ABSENTS = ("N+llm+ajout-m", "N+llm+ajout-n")  # les phrases ajoutées disent aussi « non »
SANS_SINCERES = ("N+llm+ajout-d", *CIBLES, *POLIES, *RECOURS, *PARLEES)
PERTE_NOMMER = (-0.04, -0.06)  # grands groupes, petits groupes
PERTE_GRAND_TYPE, PASSAGES_GRAND = -0.02, 200  # 40 phrases, vues chacune dans 5 plis
COMPARAISONS = (("N", "R0"), ("N+regles", "N"), ("N+llm", "N"), ("N+tout", "N"),
                ("N+llm+paires", "N+llm"), ("N+llm+confirmation", "N+llm"),
                ("N+llm+citations", "N+llm+confirmation"),
                ("N+llm+courtes", "N+llm+citations"), ("N+llm+historique", "N+llm+citations"),
                *((v, "N+llm+citations") for v in (*COMPLEMENTS, *AJOUTS, *LEGERES)),
                *((v, EN_LIGNE) for v in (*RECOURS, *PARLEES)))
CLES = ("objectif", "rares_f1", "fausses_alertes", "rouge_f1", "rouge_precision", "rouge_rappel",
        "familles_f1_macro")


def intervalle(ecarts, ratio=0.25, niveau=0.90):
    """(moyenne, borne basse, borne haute) des écarts appariés. La variance est
    corrigée (Nadeau et Bengio) car les plis partagent leurs données ; ratio est
    la taille de l'évaluation rapportée à celle de l'entraînement."""
    n = len(ecarts)
    m = statistics.mean(ecarts)
    demi = t.ppf((1 + niveau) / 2, n - 1) * math.sqrt((1 / n + ratio) * statistics.variance(ecarts))
    return m, float(m - demi), float(m + demi)


def ecart(mesures, variante, reference, cle):
    """Intervalle de variante - reference, sur les plis où la mesure existe."""
    return intervalle([a[cle] - b[cle] for a, b in zip(mesures[variante], mesures[reference], strict=True)
                       if a[cle] is not None and b[cle] is not None])


def pertes(mesures, variante, reference):
    """{type de phrase: écart de repérage}, tous plis réunis, pour les types assez fréquents."""
    def total(nom, g):
        c = [m["reperage"].get(g, (0, 0)) for m in mesures[nom]]
        return sum(x[0] for x in c), sum(x[1] for x in c)
    sortie = {}
    for g in sorted({g for m in mesures[reference] for g in m["reperage"]}):
        (a, n), (b, _) = total(reference, g), total(variante, g)
        if n >= PASSAGES_MIN:
            sortie[g] = (b - a) / n
    return sortie


def sans_perte(mesures, variante, reference="N+llm+citations", permises=(PERTE_GRAND_TYPE, PERTE_PAR_TYPE)):
    """Pertes permises sur les groupes d'au moins 40 phrases, puis sur les plus petits : 2 et 5 points par défaut."""
    def passages(g):
        return sum(m["reperage"].get(g, (0, 0))[1] for m in mesures[reference])
    return all(x >= permises[passages(g) < PASSAGES_GRAND] - 1e-9
               for g, x in pertes(mesures, variante, reference).items())


def verdict_mesure(reference, variante):
    """Jeu de mesure : aucun type moins bien repéré, et pas plus d'anodines colorées."""
    return all(variante[t][0] <= n[0] if t == "anodine" else variante[t][0] >= n[0] for t, n in reference.items())


def verdict_recours(reference, variante):
    """Menaces et ultimatums réunis : +15 points ; insultes et grossièretés sans recul ; pas plus d'anodines colorées."""
    def part(n):
        return (n["D1"][0] + n["D2"][0]) / (n["D1"][1] + n["D2"][1])
    return (part(variante) - part(reference) >= 0.15 - 1e-9 and variante["anodine"][0] <= reference["anodine"][0]
            and all(variante[t][0] >= reference[t][0] for t in ("A2", "H2")))


def choisir_recours(mesures):
    """Conditions 1 à 3 de la règle « menaces et grossièretés », face au modèle en ligne puis à la version 2."""
    return {v: {"objectif": ecart(mesures, v, EN_LIGNE, "objectif")[0] >= GARDE_FOU,
                "fausses_alertes": ecart(mesures, v, EN_LIGNE, "fausses_alertes")[0] <= ALERTES_COURTES,
                "types": sans_perte(mesures, v, EN_LIGNE), "types_version_2": sans_perte(mesures, v),
                "pertes": {g: round(x, 3) for g, x in pertes(mesures, v, EN_LIGNE).items()},
                "pertes_version_2": {g: round(x, 3) for g, x in pertes(mesures, v, "N+llm+citations").items()}}
            for v in RECOURS if v in mesures}


def verdict_nommer(reference, variante):
    """Une variante nomme-t-elle mieux, sans moins repérer ni plus accuser ? Décomptes : [colorées, nommées, total]
    par type, et « affiches » : [critères affichés que l'annotateur a notés, critères affichés]."""
    types = [t for t in reference if t not in ("anodine", "affiches", "accuse")]

    def total(n, i):
        return sum(n[t][i] for t in types)
    return {"nommees": (total(variante, 1) - total(reference, 1)) / total(reference, 2) >= 0.20 - 1e-9,
            "colorees": total(variante, 0) >= total(reference, 0) - 2,
            "anodines": variante["anodine"][0] <= reference["anodine"][0] + 1}


def verdict_justesse(reference, variante):
    """La part des critères affichés que l'annotateur a aussi notés ne perd pas plus de 5 points."""
    def part(n):
        return n["affiches"][0] / max(1, n["affiches"][1])
    return part(variante) >= part(reference) - 0.05 - 1e-9


def verdict_accuse(reference, variante):
    """Insulte et jugement sur la personne : la part affichée à tort ne fait pas plus que doubler."""
    def part(n):
        return n["accuse"][0] / max(1, n["accuse"][1])
    return part(variante) <= 2 * part(reference) + 1e-9


def verdict_ancien(reference, variante):
    """Ancien jeu : au plus 4 phrases à problème colorées en moins, au plus 1 anodine en plus."""
    def total(n):
        return sum(n[t][0] for t in n if t != "anodine")
    return total(variante) >= total(reference) - 4 and variante["anodine"][0] <= reference["anodine"][0] + 1


def choisir_parlees(mesures):
    """Conditions 1 et 2 de la règle « nommer le problème », face au modèle en ligne."""
    return {v: {"objectif": ecart(mesures, v, EN_LIGNE, "objectif")[0] >= GARDE_FOU,
                "fausses_alertes": ecart(mesures, v, EN_LIGNE, "fausses_alertes")[0] <= ALERTES_COURTES,
                "types": sans_perte(mesures, v, EN_LIGNE, PERTE_NOMMER),
                "pertes": {g: round(x, 3) for g, x in pertes(mesures, v, EN_LIGNE).items()}}
            for v in PARLEES if v in mesures}


def choisir_complement(mesures, reference="N+llm+citations", variantes=COMPLEMENTS):
    """Conditions 1 à 3 de la règle « complément », puis la variante au meilleur objectif."""
    sortie = {}
    for v in variantes:
        p = pertes(mesures, v, reference)
        sortie[v] = {"objectif": ecart(mesures, v, reference, "objectif")[0] >= GARDE_FOU,
                     "fausses_alertes": ecart(mesures, v, reference, "fausses_alertes")[0] <= ALERTES_COURTES,
                     "types": all(x >= PERTE_PAR_TYPE for x in p.values()), "pertes": {g: round(x, 3) for g, x in p.items()}}
    admises = [v for v in variantes if all(sortie[v][c] for c in ("objectif", "fausses_alertes", "types"))]
    sortie["retenue"] = max(admises, key=lambda v: statistics.mean(m["objectif"] for m in mesures[v]), default=None)
    return sortie


def decider(mesures):
    nettoyage = ecart(mesures, "N", "R0", "objectif")
    gardes = {"N": nettoyage[1] > GARDE_FOU}
    for variante, cle in (("N+regles", "objectif"), ("N+llm", "rares_f1")):
        gardes[variante] = (ecart(mesures, variante, "N", cle)[1] > 0
                            and ecart(mesures, variante, "N", "objectif")[0] >= GARDE_FOU)
    if not gardes["N"]:
        retenu = None
    elif gardes["N+regles"] and gardes["N+llm"]:
        tout = ecart(mesures, "N+tout", "N", "objectif")[0] >= GARDE_FOU
        retenu = "N+tout" if tout else "N+llm"
    else:
        retenu = next((v for v in ("N+llm", "N+regles") if gardes[v]), "N")
    if "N+llm+paires" in mesures:
        gardes["N+llm+paires"] = (ecart(mesures, "N+llm+paires", "N+llm", "fausses_alertes")[2] < 0
                                  and ecart(mesures, "N+llm+paires", "N+llm", "objectif")[0] >= GARDE_FOU)
        if retenu == "N+llm" and gardes["N+llm+paires"]:
            retenu = "N+llm+paires"
    if "N+llm+confirmation" in mesures:  # règle d'affichage, même modèle
        gardes["N+llm+confirmation"] = (
            ecart(mesures, "N+llm+confirmation", "N+llm", "fausses_alertes")[2] < 0
            and ecart(mesures, "N+llm+confirmation", "N+llm", "rouge_rappel")[0] >= PERTE_DE_RAPPEL)
    for v in ("N+llm+courtes", "N+llm+historique"):  # conditions 3 et 4 ; le contrôle est mesuré à part
        if v in mesures:
            gardes[v] = (ecart(mesures, v, "N+llm+citations", "objectif")[0] >= GARDE_FOU
                         and ecart(mesures, v, "N+llm+citations", "fausses_alertes")[0] <= ALERTES_COURTES)
    ecarts = {f"{v} - {ref}": {cle: [round(x, 4) for x in ecart(mesures, v, ref, cle)]
                               for cle in CLES if cle in mesures[v][0]}
              for v, ref in COMPARAISONS if v in mesures and ref in mesures}
    decision = {"gardes": gardes, "retenu": retenu, "ecarts": ecarts}
    if all(v in mesures for v in COMPLEMENTS):
        decision["complement"] = choisir_complement(mesures)
    if all(v in mesures for v in AJOUTS):
        decision["ajout"] = choisir_complement(mesures, variantes=tuple(AJOUTS))
    for nom, groupe in (("cible", CIBLES), ("polies", POLIES), ("legeres", tuple(v for v in LEGERES if v in mesures))):
        if groupe and all(v in mesures for v in groupe):
            decision[nom] = {v: {"objectif": ecart(mesures, v, "N+llm+citations", "objectif")[0] >= GARDE_FOU,
                                 "fausses_alertes": ecart(mesures, v, "N+llm+citations", "fausses_alertes")[0] <= ALERTES_COURTES,
                                 "types": sans_perte(mesures, v),
                                 "pertes": {g: round(x, 3) for g, x in pertes(mesures, v, "N+llm+citations").items()}}
                             for v in groupe}
    if EN_LIGNE in mesures and any(v in mesures for v in RECOURS):
        decision["recours"] = choisir_recours(mesures)
    if EN_LIGNE in mesures and any(v in mesures for v in PARLEES):
        decision["parlees"] = choisir_parlees(mesures)
    return decision
