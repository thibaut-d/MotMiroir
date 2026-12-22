"""Intervalle corrigé pour plis répétés et règles de décision, fixées avant les mesures.

Voir docs/superpowers/specs/2026-12-21-nettoyage-augmentation-design.md, « Mesure ».
"""
import math
import statistics

from scipy.stats import t

GARDE_FOU = -0.01
PERTE_DE_RAPPEL = -0.10
ALERTES_COURTES = 0.01
COMPARAISONS = (("N", "R0"), ("N+regles", "N"), ("N+llm", "N"), ("N+tout", "N"),
                ("N+llm+paires", "N+llm"), ("N+llm+confirmation", "N+llm"),
                ("N+llm+citations", "N+llm+confirmation"),
                ("N+llm+courtes", "N+llm+citations"), ("N+llm+historique", "N+llm+citations"))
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
              for v, ref in COMPARAISONS if v in mesures}
    return {"gardes": gardes, "retenu": retenu, "ecarts": ecarts}
