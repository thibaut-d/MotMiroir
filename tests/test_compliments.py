import unittest
from collections import Counter

from outils import compliments as co


class Compliments(unittest.TestCase):
    def test_proportions(self):
        for jeu, (_, sinceres, problemes, _) in co.JEUX.items():
            cases = co.tirer(jeu)
            self.assertTrue((co.JEUX[jeu][0] / "cases.jsonl").exists() and cases == co.rf._jsonl(co.JEUX[jeu][0] / "cases.jsonl"))
            self.assertEqual(Counter(c["groupe"] for c in cases), {"voisine": sinceres, "probleme": problemes})
            self.assertEqual([c["id"] for c in cases], list(range(1, sinceres + problemes + 1)))
            for c in cases:
                self.assertIn(c["domaine"], co.DOMAINES[c["registre"]])
                self.assertEqual("appui" in c, c["groupe"] == "voisine")

    def test_mots_du_test_non_enseignes(self):
        appris = set(co.APPUIS["apprentissage"]) | set(co.APPUIS["apprentissage2"])
        for jeu in ("test", "controle"):
            self.assertFalse(appris & set(co.APPUIS[jeu]))
        self.assertFalse(set(co.APPUIS["test"]) & set(co.APPUIS["controle"]))

    def test_registre_ne_trahit_pas_le_groupe(self):
        for jeu in co.JEUX:
            parts = {g: [c["registre"] == "proche" for c in co.tirer(jeu) if c["groupe"] == g] for g in ("voisine", "probleme")}
            for p in parts.values():
                self.assertAlmostEqual(sum(p) / len(p), 0.6, delta=0.02)


if __name__ == "__main__":
    unittest.main()
