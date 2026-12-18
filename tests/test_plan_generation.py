import unittest
from collections import Counter

from outils.plan_generation import CIBLES, plan


class Plan(unittest.TestCase):
    def setUp(self):
        self.p = plan(300, graine=1)

    def test_taille_et_ids(self):
        self.assertEqual([s["id"] for s in self.p], list(range(1, 301)))

    def test_registres_equilibres(self):
        self.assertEqual(Counter(s["registre"] for s in self.p),
                         {"proche": 100, "professionnel": 100, "formel": 100})

    def test_cibles_selon_les_proportions(self):
        compte = Counter(s["cible"] for s in self.p)
        for cible, part in CIBLES.items():
            self.assertAlmostEqual(compte[cible], 300 * part, delta=3)

    def test_deterministe(self):
        self.assertEqual(plan(300, graine=1), self.p)
        self.assertNotEqual(plan(300, graine=2), self.p)

    def test_pas_de_doublon_exact(self):
        cles = Counter((s["relation"], s["theme"], s["cible"], s["longueur"]) for s in self.p)
        self.assertLessEqual(max(cles.values()), 3)


if __name__ == "__main__":
    unittest.main()
