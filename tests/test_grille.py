import json
import re
import unittest

from entrainement.inference import charger_modele
from outils.extraire_grille import FAMILLES, RACINE, TAXONOMIE, extraire, fichiers


class Grille(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.g = extraire(TAXONOMIE.read_text(encoding="utf-8"), json.loads(FAMILLES.read_text(encoding="utf-8")))

    def test_trente_deux_criteres_complets(self):
        self.assertEqual(len(self.g["criteres"]), 32)
        for c in self.g["criteres"].values():
            self.assertTrue(c["libelle"] and c["definition"] and c["conseil"])

    def test_huit_familles(self):
        self.assertEqual("".join(sorted(self.g["familles"])), "ABCDEFGH")
        self.assertTrue(self.g["general"])
        for f in self.g["familles"].values():
            self.assertTrue(f["libelle"] and f["conseil"])

    def test_libelles_identiques_au_modele(self):
        libelles = charger_modele(RACINE / "app" / "modele-donnees.js")["libelles"]
        for code, c in self.g["criteres"].items():
            self.assertEqual(c["libelle"], libelles[code])
        for code, f in self.g["familles"].items():
            self.assertEqual(f["libelle"], libelles["fam:" + code])

    def test_aucun_renvoi_bibliographique(self):
        for c in self.g["criteres"].values():
            self.assertIsNone(re.search(r"\[|\*\*", c["definition"] + c["conseil"]))

    def test_conseils_courts(self):
        page = fichiers()[RACINE / "app" / "grille.js"]
        g = json.loads(page[page.index("= {") + 2:page.rindex(";")])
        for c in [*g["criteres"].values(), *g["familles"].values()]:
            self.assertTrue(0 < len(c["court"]) <= 65, c["court"])

    def test_fichiers_generes_a_jour(self):
        for chemin, contenu in fichiers().items():
            self.assertEqual(chemin.read_text(encoding="utf-8"), contenu, chemin.name)


if __name__ == "__main__":
    unittest.main()
