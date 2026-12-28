import copy
import unittest

from entrainement.controle_destinataire import verdict


def compte(anodines, reperees, nommees, justes, tort, insultes=0):
    return {"anodines": [anodines, 150], "fausses_insultes": insultes, "reperees": reperees, "nommees": nommees, "problemes": 150, "A1_justes": justes, "A1_a_tort": tort}


class Verdict(unittest.TestCase):
    def setUp(self):
        y = {"tout": compte(60, 140, 90, 20, 30), "eloges": compte(30, 0, 0, 0, 0, 1)}
        z = {"tout": compte(40, 128, 90, 18, 20), "eloges": compte(20, 0, 0, 0, 0, 1)}
        zd = {**z, "tout": {**z["tout"], "reperees": 133}}
        self.r = {"non_precise": {"y": y, "z": z}, "donne": {"y": copy.deepcopy(y), "z": zd}}

    def test_limites_admises(self):
        self.assertTrue(all(verdict(self.r).values()), verdict(self.r))

    def test_une_phrase_de_trop(self):
        for mode, bloc, cle, valeur, condition in (("non_precise", "eloges", "anodines", [21, 80], "4 éloges colorés"), ("non_precise", "tout", "reperees", 127, "4 repérées"),
                                                   ("non_precise", "tout", "nommees", 89, "4 nommées"), ("donne", "tout", "A1_a_tort", 21, "5 A1 à tort"),
                                                   ("donne", "tout", "A1_justes", 17, "5 A1 vrais"), ("donne", "tout", "reperees", 132, "5 repérées")):
            r = copy.deepcopy(self.r)
            r[mode]["z"][bloc][cle] = valeur
            self.assertEqual([c for c, ok in verdict(r).items() if not ok], [condition])


if __name__ == "__main__":
    unittest.main()
