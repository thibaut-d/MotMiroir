"""Verdict des éloges : chaque condition peut échouer."""
import copy
import unittest

from entrainement.controle_eloges import conditions, groupes
from tests.test_controle_courts import saisies


def cas():
    n = lambda c, t=100: {"colorees": c, "total": t}
    parle = {"problemes": [90, 80, 100], "anodine": [20, 0, 100]}
    jeu = {"anodines": [10, 100], "reperees": 80, "problemes": 100}
    mesure = {f"{j}, {m}": {"en ligne": dict(jeu), "s5": dict(jeu)} for j in ("reference", "longues", "compliments", "controle") for m in ("donne", "non_precise")}
    mesure |= {"parle": {"en ligne": parle, "s5": copy.deepcopy(parle)}, "calibrage": {"pertes": {"H1": 0.0, "A1": 0.0, "21+ mots": 0.0}}}
    return [{"s3": {"innocentes": n(30), "franches": n(90), "faux": n(50)}, "s5": {"innocentes": n(10), "franches": n(88), "faux": n(47)}}, 3,
            {"s3": saisies(90, 9), "s5": saisies(89, 9)}, mesure, {"Tu es belle": "aucune", "Je te hais.": "clair"}]


class Verdict(unittest.TestCase):
    def test_tout_juste_accepte(self):
        c = conditions(*cas())
        self.assertTrue(all(c.values()), c)
        self.assertEqual({n[0] for n in c}, set("123456789"))

    def test_chaque_echec_est_vu(self):
        for groupe, valeur, debut in (("innocentes", 11, "1"), ("franches", 87, "2"), ("faux", 46, "3")):
            c = cas()
            c[0]["s5"][groupe]["colorees"] = valeur
            self.assertEqual({n[0] for n, x in conditions(*c).items() if not x}, {debut})
        c = cas()
        c[1] = 4
        self.assertEqual([n for n, x in conditions(*c).items() if not x], ["3 levées par la liste ≤ 3"])

    def test_faux_compliments_a_part(self):
        g = groupes([{"attendu": "desagreable", "famille": f} for f in ("ironie", "éloge retourné", "rejet")] + [{"attendu": "innocent", "famille": "compliment"}])
        self.assertEqual([len(g[k]) for k in ("franches", "faux", "innocentes")], [1, 2, 1])
