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

    def test_mot_court_en_capitales(self):
        self.assertIn("t:maj", traits("C'est TU qui décides", "proche"))
        self.assertIn("t:maj", traits("Le dossier ne part PAS.", "proche"))
        self.assertNotIn("t:maj", traits("Voyez la CAF ou EDF.", "proche"))

    def test_lettres_etirees_et_melange(self):
        self.assertIn("t:etire", traits("Nooooon, pas ça", "proche"))
        self.assertNotIn("t:etire", traits("Il est 22 h, c'est fini", "proche"))
        self.assertNotIn("t:etire", traits("www.exemple.fr", "proche"))
        self.assertNotIn("t:etire", traits("Le chapitre III, Louis XIII", "formel"))
        self.assertIn("t:?!", traits("Tu plaisantes ?!", "proche"))
        self.assertIn("t:?!", traits("Quoi !?", "proche"))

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
