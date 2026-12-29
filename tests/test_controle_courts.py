"""Verdict des compliments et rejets très courts : chaque condition peut échouer seule."""
import copy
import unittest

from entrainement.controle_courts import conditions


def saisies(d, i):
    return {"desagreable": {"colorees": d, "total": 100}, "innocent": {"colorees": i, "total": 100}}


def cas():
    jeu = {"reperees": 80, "problemes": 100, "anodines": [10, 100]}
    parle = {"problemes": [90, 0, 100], "anodine": [20, 0, 100]}
    mesure = {f"{j}, {m}": {"en ligne": dict(jeu), "s4": dict(jeu)} for j in ("reference", "longues", "compliments", "controle") for m in ("donne", "non_precise")}
    mesure |= {"parle": {"en ligne": parle, "s4": copy.deepcopy(parle)}, "calibrage": {"pertes": {"H1": 0.0, "A1": -0.02, "21+ mots": 0.01}}}
    return [{"s3": saisies(70, 30), "s4": saisies(85, 10)}, {"s3": saisies(90, 9), "s4": saisies(89, 9)}, mesure, {"Tu es belle": "aucune", "Je te hais.": "clair"}]


class Conditions(unittest.TestCase):
    def test_toutes_remplies_aux_limites(self):
        self.assertTrue(all(conditions(*cas()).values()))

    def test_chacune_peut_echouer(self):
        def neuf(c): c[0]["s4"] = saisies(84, 10)
        def innocentes(c): c[0]["s4"] = saisies(85, 11)
        def vus(c): c[1]["s4"] = saisies(88, 9)
        def reference(c): c[2]["reference, non_precise"]["s4"]["reperees"] = 77
        def compliments(c): c[2]["controle, donne"]["s4"]["anodines"] = [11, 100]
        def parle(c): c[2]["parle"]["s4"]["anodine"][0] = 23
        def plis(c): c[2]["calibrage"]["pertes"]["H1"] = -0.021
        def porteur(c): c[3]["Tu es belle"] = "clair"
        for f, debut in ((neuf, "1 dés"), (innocentes, "1 inn"), (vus, "2 dés"), (reference, "3 ref"), (compliments, "4 con"), (parle, "5"), (plis, "6"), (porteur, "7")):
            c = cas()
            f(c)
            manquees = [k for k, v in conditions(*c).items() if not v]
            self.assertEqual(len(manquees), 1, f.__name__)
            self.assertTrue(manquees[0].startswith(debut), manquees)


if __name__ == "__main__":
    unittest.main()
