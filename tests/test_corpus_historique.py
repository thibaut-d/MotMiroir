import unittest

from outils.corpus_historique import proches, retrouvee, statut, trier


def ligne(fr, rating, tips):
    return {"fr": fr, "rating": rating, "tips": tips}


class TestCorpusHistorique(unittest.TestCase):
    def test_statut(self):
        self.assertEqual(statut("1", ["reproach"]), "blessante")
        self.assertEqual(statut("5", ["fact"]), "anodine")
        self.assertIsNone(statut("4", ["fact", "reproach"]))
        self.assertIsNone(statut("1", ["fact"]))
        self.assertIsNone(statut("3", ["reproach"]))

    def test_tri(self):
        p = trier([ligne("Tu mens.", "0", "reproach"), ligne("tu mens", "1", "labelling"),
                   ligne("Ça va ?", "5", "clarity"), ligne("ça va", "0", "provocation"),
                   ligne("Déjà vu.", "5", "fact"), ligne("Sale nazi", "0", "labelling")], {"deja vu"})
        self.assertEqual([(x["texte"], x["tips"]) for x in p], [("Tu mens.", ["labelling", "reproach"])])

    def test_proches(self):
        controle = [{"id": 1, "texte": "Tu ne ranges jamais ta chambre"}]
        autres = [{"id": 2, "texte": "tu ne ranges jamais ta chambre !"}, {"id": 3, "texte": "Tu ranges la cave"}]
        self.assertEqual(proches(autres, controle), {2})

    def test_retrouvee(self):
        self.assertTrue(retrouvee("fam:D", {"D3": 1}))
        self.assertFalse(retrouvee("B3", {"B1": 1}))


if __name__ == "__main__":
    unittest.main()
