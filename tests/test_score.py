import unittest

from outils.score import POIDS, score, teinte


class Score(unittest.TestCase):
    def test_sans_critere(self):
        self.assertEqual(score({}), 0.0)

    def test_un_critere(self):
        self.assertAlmostEqual(score({"B3": 2}), 0.6 * 0.65)

    def test_pas_une_somme(self):
        self.assertAlmostEqual(score({"B3": 2, "C1": 2}), 1 - (1 - 0.39) ** 2)

    def test_insulte_grave_sature(self):
        self.assertAlmostEqual(score({"A2": 3, "B3": 1}), 1.0)

    def test_plancher(self):
        self.assertAlmostEqual(score({"B5": 1}), 0.15)

    def test_atouts_plafonnes(self):
        self.assertAlmostEqual(score({"A2": 3}, {"P1": 2, "P2": 2, "P4": 3}), 0.70)

    def test_atouts_et_plancher(self):
        self.assertAlmostEqual(score({"B5": 1}, {"P2": 3}), 0.15)

    def test_famille_g_hors_rouge(self):
        self.assertEqual(score({"G1": 3}), 0.0)
        self.assertAlmostEqual(score({"G1": 2}, famille_g=True), 0.5 * 0.65)

    def test_tous_les_criteres_ont_un_poids(self):
        attendus = {f"{f}{i}" for f, n in zip("ABCDEFGH", (5, 5, 5, 5, 3, 4, 3, 2))
                    for i in range(1, n + 1)}
        self.assertEqual(set(POIDS), attendus)

    def test_teinte(self):
        self.assertEqual(teinte(0.0), "aucune")
        self.assertEqual(teinte(0.15), "clair")
        self.assertEqual(teinte(0.35), "moyen")
        self.assertEqual(teinte(0.6), "soutenu")


if __name__ == "__main__":
    unittest.main()
