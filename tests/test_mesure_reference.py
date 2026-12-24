import unittest

try:
    import numpy as np
    from entrainement.mesure_reference import comparer, decompte
    PRET = True
except ModuleNotFoundError:
    PRET = False


@unittest.skipUnless(PRET, "scikit-learn absent")
class MesureReference(unittest.TestCase):
    def setUp(self):
        self.p = ([{"statut": "probleme", "groupe": "probleme", "criteres": ["B3"]}] * 40 + [{"statut": "probleme", "groupe": "probleme", "criteres": ["C1"]}] * 10
                  + [{"statut": "anodine", "groupe": "ordinaire", "criteres": []}] * 50)

    def vue(self, b3, c1, fa):
        o = np.zeros((100, 2))
        o[:b3] = 1
        o[40:40 + c1] = 1
        o[50:50 + fa] = 1
        return o

    def test_chaque_critere_pese_autant(self):
        self.assertAlmostEqual(decompte(self.p, self.vue(40, 0, 0))["reperees_moyenne_des_criteres"], 0.5)

    def test_petit_ecart_accepte_grande_chute_refusee(self):
        ref = self.vue(20, 5, 10)
        mieux = comparer(self.p, ref, self.vue(30, 6, 11))
        self.assertEqual(mieux["conditions"], {"note": True, "sans recul net": True, "criteres": True})
        self.assertAlmostEqual(mieux["ecarts"]["note"][0], (0.25 + 0.1) / 2 - 0.02, places=4)
        pire = comparer(self.p, ref, self.vue(5, 10, 10))
        self.assertEqual(pire["criteres_en_recul_net"], ["B3"])
        self.assertFalse(comparer(self.p, ref, self.vue(20, 5, 30))["conditions"]["sans recul net"])
        self.assertFalse(comparer(self.p, ref, ref)["conditions"]["note"])


if __name__ == "__main__":
    unittest.main()
