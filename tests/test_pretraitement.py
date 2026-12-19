import unittest

from entrainement.pretraitement import mots, nettoyer, traits


class Mots(unittest.TestCase):
    def test_elisions_accents_minuscules(self):
        self.assertEqual(mots("L’autre m'a dit : ÉCOUTE"),
                         ["l'", "autre", "m'", "a", "dit", "ecoute"])

    def test_espace_insecable(self):
        self.assertEqual(nettoyer("Bonjour\u00a0!  Ça va ?"), "Bonjour ! Ça va ?")

    def test_qu_elide(self):
        self.assertEqual(mots("Qu'il vienne"), ["qu'", "il", "vienne"])


class Traits(unittest.TestCase):
    def test_mots_bigrammes_caracteres_registre(self):
        t = traits("L'autre jour", "proche")
        for attendu in ("m:autre", "b:l'_autre", "c:aut", "r:proche"):
            self.assertIn(attendu, t)
        self.assertEqual(t, sorted(set(t)))

    def test_majuscules(self):
        self.assertIn("t:maj", traits("Tu ne m'ÉCOUTES jamais", "proche"))
        self.assertIn("t:maj", traits("NON MERCI", "proche"))
        self.assertNotIn("t:maj", traits("Je suis à la SNCF", "proche"))
        self.assertNotIn("t:maj", traits("Voyez avec les RH", "proche"))

    def test_ponctuation(self):
        t = traits("Vraiment ?? Non !!", "formel")
        self.assertIn("t:??", t)
        self.assertIn("t:!!", t)
        self.assertIn("t:?", t)
        self.assertIn("t:...", traits("Bon...", "formel"))
        self.assertIn("t:...", traits("Bon…", "formel"))

    def test_guillemets(self):
        self.assertIn("t:guil", traits("Il a dit « non »", "formel"))
        self.assertIn("t:guil", traits('Il a dit "non"', "formel"))

    def test_vide(self):
        self.assertEqual(traits("", "formel"), ["r:formel"])
        self.assertEqual(traits(" ... ", "proche"), ["r:proche", "t:..."])


if __name__ == "__main__":
    unittest.main()
