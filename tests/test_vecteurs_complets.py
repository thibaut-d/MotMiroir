import unittest

import numpy as np

from entrainement.entrainer import ajuster
from entrainement.inference import probabilites
from entrainement.pretraitement import traits_v2
from entrainement.vecteurs_complets import Moyenne, a_l_echelle, au_seuil, choisir_seuil, meilleures_paires, ponderer, precalculer

EXS = [{"message": i, "index": 0, "texte": t, "registre": "proche", "criteres": c, "atouts": {}, "cible": s}
       for i, (t, c, s) in enumerate([("Sale menteur !", {"A2": 2}, "x"), ("Du pain.", {}, "sans problème")] * 8)]


class VecteursComplets(unittest.TestCase):
    def setUp(self):
        dense = a_l_echelle({"menteur": 0, "pain": 1}, np.array([[1, 0, 2], [0, 1, -1]], dtype=np.float32), [e["texte"] for e in EXS])
        self.modele, _ = ajuster(EXS, EXS, EXS, 0.3, 2, 1, seuil_fixe=0.5, traits_de=traits_v2, dense_de=dense)

    def test_contributions_precalculees_sans_arrondi(self):
        exact, livre = self.modele, precalculer(self.modele, niveaux=0)
        for t in ("Sale menteur !", "Du pain, menteur.", "Rien"):
            a, b = probabilites(exact, t, "proche"), probabilites(livre, t, "proche")
            for n in a:
                self.assertAlmostEqual(a[n], b[n], places=5)

    def test_arrondi_a_quinze_valeurs(self):
        C = precalculer(self.modele)["dense_de"].table
        self.assertLessEqual(max(len(np.unique(C[:, j])) for j in range(C.shape[1])), 15)

    def test_reduction_et_ponderation(self):
        V = np.random.default_rng(1).normal(size=(50, 6))
        self.assertEqual(ponderer(V, 3).shape, (50, 3))
        n = np.linalg.norm(ponderer(V, 6), axis=1)
        self.assertLess(n[0], n[-1])

    def test_meilleures_paires(self):
        self.assertEqual(len(meilleures_paires(self.modele, EXS, 1)), 1)
        self.assertTrue(all(p.startswith("b:") for p in meilleures_paires(self.modele, EXS, 9)))

    def test_seuil(self):
        p = {str(s): [{"fausses_alertes": f}] for s, f in zip((0.3, 0.35, 0.4, 0.45, 0.5, 0.55, 0.6), (9, 7, 5, 4, 3, 2, 1))}
        self.assertEqual(choisir_seuil(p, 5), "0.4")
        self.assertIsNone(choisir_seuil(p, 0))
        self.assertEqual(au_seuil(self.modele, 0.4)["tetes"]["rouge"]["seuil"], 0.4)
        self.assertEqual(self.modele["tetes"]["rouge"]["seuil"], 0.5)


if __name__ == "__main__":
    unittest.main()
