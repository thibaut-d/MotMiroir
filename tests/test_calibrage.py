import unittest

from entrainement.calibrage import PLANCHER, seuil_calibre, seuils_croises, taux


def notes(propres, problemes=()):
    return [[p, False, True] for p in propres] + [[p, True, False] for p in problemes]


class Calibrage(unittest.TestCase):
    def test_plus_bas_seuil_sous_le_plafond(self):
        n = notes([i / 100 for i in range(100)], [0.97, 0.955, 0.5])
        s = seuil_calibre(n, 0.04)
        self.assertEqual(s, 0.951)
        self.assertEqual(taux(n, s), {"fausses_alertes": 0.04, "reperees": 2 / 3})
        self.assertGreater(taux(n, s - 0.001)["fausses_alertes"], 0.04)

    def test_ex_aequo_restent_sous_le_plafond(self):
        n = notes([0.6] * 10 + [0.1] * 90)
        self.assertEqual(taux(n, seuil_calibre(n, 0.05))["fausses_alertes"], 0)

    def test_plancher(self):
        self.assertEqual(seuil_calibre(notes([0.01] * 50), 0.04), PLANCHER)

    def test_sans_phrase_sans_probleme(self):
        self.assertEqual(seuil_calibre(notes([], [0.9])), 0.5)

    def test_un_pli_ne_regle_pas_son_propre_seuil(self):
        plis = [notes([0.4] * 10) for _ in range(5)] + [notes([0.7] * 10) for _ in range(5)]
        plis[0] = notes([0.9] * 10)
        s = seuils_croises(plis, 0.0)
        self.assertEqual(s[0], 0.401)
        self.assertEqual(s[1:5], [0.901] * 4)
        self.assertEqual(s[5:], [0.701] * 5)


if __name__ == "__main__":
    unittest.main()
