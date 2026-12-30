import unittest

from entrainement.controle_sens import milieu
from entrainement.inference import charger_modele, probabilites


class Melange(unittest.TestCase):
    def test_seule_la_couleur_change(self):
        s7 = charger_modele("app/modele-donnees.js")
        avant = probabilites(s7, "Tu es nul.", "non_precise")
        apres = probabilites({**s7, "langue": lambda t, r: {"rouge": -20.0}, "part_du_sac": 0.5}, "Tu es nul.", "non_precise")
        self.assertLess(apres["rouge"], 0.01)
        self.assertEqual({n: p for n, p in avant.items() if n != "rouge"}, {n: p for n, p in apres.items() if n != "rouge"})

    def test_seuil_entre_les_deux_egalites(self):
        seuil, haut, bas = milieu([0.9, 0.8, 0.6, 0.3, 0.2], [0.9, 0.4, 0.6, 0.5, 0.1], [1, 1, 1, 0, 0], 0.5)
        self.assertEqual((haut, bas), (0.3, 0.8))
        self.assertTrue(0.3 < seuil < 0.8)


if __name__ == "__main__":
    unittest.main()
