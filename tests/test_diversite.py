import unittest
from collections import Counter

from outils import diversite as dv
from outils import reference as rf


class Diversite(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cases = dv.tirer(rf.sous_cas(), [f"m{i}" for i in range(30_000)], {"m1", "m2"})

    def test_proportions(self):
        n = Counter(c["groupe"] for c in self.cases)
        self.assertEqual(n, {"ordinaire": 1520, "voisine": 31 * 25 + 120, "probleme": 31 * 15 + 120})
        self.assertEqual(sum(c["critere"] == "H1" for c in self.cases), 240)

    def test_cases_completes_et_mots_neufs(self):
        mots = [m for c in self.cases for m in c["mots"]]
        self.assertEqual(len(mots), len(set(mots)))
        self.assertFalse({"m1", "m2"} & set(mots))
        for c in self.cases:
            self.assertIn(c["domaine"], dv.DOMAINES[c["registre"]])
            self.assertTrue(c["longueur"] and c["style"] and c["forme"] and c["auteur"])

    def test_sujets_et_actes_distincts_de_la_reference(self):
        self.assertFalse({d for l in dv.DOMAINES.values() for d in l} & {d for l in rf.DOMAINES.values() for d in l})
        self.assertFalse(set(dv.ACTES) & set(rf.ACTES))


if __name__ == "__main__":
    unittest.main()
