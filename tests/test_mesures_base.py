import unittest

from outils.mesures_base import accord_par_famille, effectifs, kappa, taux_ciblage


def phrase(opus, sonnet, consensus):
    return {"texte": "", "annotations": {"opus": {"criteres": opus}, "sonnet": {"criteres": sonnet}},
            "consensus": {"criteres": consensus, "atouts": {}}}


BASE = [
    {"id": 1, "cible": "ciblé", "phenomene_code": "B5",
     "phrases": [phrase({"B5": 1}, {"B5": 1}, {"B5": 1}), phrase({}, {}, {})],
     "indicateurs": {"consensus": {}}},
    {"id": 2, "cible": "ciblé", "phenomene_code": "A5",
     "phrases": [phrase({"A5": 2}, {}, {})], "indicateurs": {"consensus": {}}},
    {"id": 3, "cible": "net",
     "phrases": [phrase({"B5": 2}, {"F1": 1}, {})], "indicateurs": {"consensus": {}}},
]


class Mesures(unittest.TestCase):
    def test_kappa_parfait(self):
        self.assertEqual(kappa([(True, True), (False, False), (True, True)]), 1.0)

    def test_kappa_exemple_connu(self):
        paires = [(True, True), (True, False), (False, False), (False, False)]
        self.assertAlmostEqual(kappa(paires), 0.5)

    def test_ciblage_echec_compte(self):
        self.assertEqual(taux_ciblage(BASE), {"B5": (1, 1), "A5": (0, 1)})

    def test_non_cible_ignore(self):
        self.assertNotIn("F1", taux_ciblage(BASE))

    def test_effectifs_consensus(self):
        self.assertEqual(effectifs(BASE), {"B5": 1})
        self.assertEqual(effectifs(BASE, source="opus"), {"B5": 2, "A5": 1})

    def test_accord_par_famille(self):
        acc = accord_par_famille(BASE)
        self.assertEqual(acc["B"], kappa([(True, True), (False, False), (False, False), (True, False)]))
        self.assertIn("A", acc)


if __name__ == "__main__":
    unittest.main()
