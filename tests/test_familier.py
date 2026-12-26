import unittest
from collections import Counter

from outils import familier as fa
from outils import reference as rf


class Familier(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cases = fa.tirer(rf.sous_cas())

    def test_proportions(self):
        self.assertEqual(Counter(c["groupe"] for c in self.cases), {"ordinaire": 540, "probleme": 540, "voisine": 420})
        for code, attendu in fa.CLASSES.items():
            n = Counter(c["groupe"] for c in self.cases if c["critere"] == code)
            self.assertEqual((n["probleme"], n["voisine"]), attendu)

    def test_registre_et_style_ne_trahissent_pas_le_groupe(self):
        for groupe in ("ordinaire", "probleme", "voisine"):
            lot = [c for c in self.cases if c["groupe"] == groupe]
            self.assertAlmostEqual(sum(c["registre"] == "proche" for c in lot) / len(lot), 0.6, delta=0.01)
            self.assertAlmostEqual(sum(c["style"].startswith("parlé") for c in lot) / len(lot), 1 / 3, delta=0.01)

    def test_cases_completes(self):
        self.assertEqual([c["id"] for c in self.cases], list(range(1, 1501)))
        for c in self.cases:
            self.assertIn(c["domaine"], fa.DOMAINES[c["registre"]])
            self.assertTrue(c["longueur"] and c["style"] and c["forme"] and c["auteur"] and c["sous_cas"])


if __name__ == "__main__":
    unittest.main()
