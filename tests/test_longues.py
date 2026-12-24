import unittest
from collections import Counter

from outils import longues as lg
from outils import reference as rf


class Longues(unittest.TestCase):
    def test_proportions_et_cases_completes(self):
        for lot, attendu in (("apprendre", {"ordinaire": 720, "voisine": 480, "probleme": 800}), ("mesurer", {"ordinaire": 128, "voisine": 128, "probleme": 256})):
            cases = lg.tirer(rf.sous_cas(), lot)
            self.assertEqual(Counter(c["groupe"] for c in cases), attendu)
            for c in cases:
                self.assertIn(c["domaine"], lg.LOTS[lot][3][c["registre"]])
                self.assertIn(c["longueur"], lg.LONGUEURS)
                self.assertEqual("place" in c, c["groupe"] == "probleme")

    def test_ecarte_les_phrases_coupees_ou_courtes(self):
        longue = "Je passerai demain matin " + "avec le petit camion bleu " * 4 + "si tout va bien"
        p = [{"texte": t, "rejets": []} for t in (longue + ".", longue + ". Merci beaucoup.", "Je passe demain.")]
        self.assertEqual([x["rejets"] for x in lg.verifier(p)], [[], ["plusieurs phrases"], ["trop courte"]])


if __name__ == "__main__":
    unittest.main()
