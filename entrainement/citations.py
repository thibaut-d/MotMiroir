"""Retire de l'analyse les propos rapportés entre guillemets (taxonomie, règle 4).

app/modele.js reproduit exactement cette fonction ; le test de parité le vérifie.
"""
import re

from entrainement.pretraitement import nettoyer

_L = "A-Za-zÀ-ÖØ-öø-ÿ"
_VERBES = ("dit|dis|disait|disais|disent|dites|disant|[ée]crit|[ée]cris|[ée]crivait|[ée]crivez|[ée]crivent|"
           "r[ée]pond|r[ée]ponds|r[ée]pondu|r[ée]pondait|r[ée]pondent|r[ée]pondez|r[ée]p[ée]t[ée]|r[ée]p[èe]te|"
           "r[ée]p[ée]tait|r[ée]torqu[ée]|lanc[ée]|lance|balanc[ée]|balance|sorti|cri[ée]|crie|criait|hurl[ée]|"
           "hurle|affirm[ée]|affirme|pr[ée]tend|pr[ée]tendu|expliqu[ée]|explique|annonc[ée]|annonce|demand[ée]|"
           "demande|trait[ée]e?|traite|gliss[ée]|not[ée]|ajout[ée]|conclu|"
           "pr[ée]viens|pr[ée]venu|maintiens|jure|promets|assure")
_PAROLE = re.compile(f"(?<![{_L}])(?:{_VERBES}|messages?|mails?|sms|texto|commentaire|courrier|selon)(?![{_L}])", re.I)
# « je te dis », « je vous l'ai déjà écrit », « mon message » : c'est l'auteur qui parle.
_AUTEUR = re.compile(
    f"(?<![{_L}])(?:(?:mon|mes)(?: (?:messages?|mails?|sms|texto|commentaire|courrier))?|(?:je|j') ?(?:(?:te|vous|me|lui|leur|le|la|les|ne|t'|l'|m'|n') ?)*"
    "(?:(?:ai|avais|vais) )?(?:(?:d[ée]j[àa]|toujours|juste|bien|encore) )*) ?$", re.I)
_CITATION = re.compile('"[^"]*"')
_FIN = re.compile(r"[.!?;]")
AVANT, APRES = 40, 30
MOTS_CITES = 4


def sans_citations(texte):
    """Texte nettoyé où les propos rapportés sont vidés : toute citation d'au moins
    MOTS_CITES mots, ou plus courte mais introduite ou suivie par un verbe de parole.
    Les paroles de l'auteur lui-même sont gardées."""
    propre = nettoyer(texte)
    sortie, fin = "", 0
    for m in _CITATION.finditer(propre):
        # Contexte dans la même phrase et entre deux citations.
        avant = _FIN.split(propre[fin:m.start()])[-1]
        suite = _FIN.split(propre[m.end():].split('"')[0])[0]
        introduite = [p for p in _PAROLE.finditer(avant) if len(avant) - p.end() <= AVANT]
        if introduite:
            rapportee = not _AUTEUR.search(avant[:introduite[-1].start()])
        else:
            suivie = list(_PAROLE.finditer(suite[:APRES]))
            auteur = any(_AUTEUR.search(suite[:p.start()]) for p in suivie)
            rapportee = not auteur and (bool(suivie) or len(m.group()[1:-1].split()) >= MOTS_CITES)
        sortie += propre[fin:m.start()] + ('""' if rapportee else m.group())
        fin = m.end()
    return sortie + propre[fin:]
