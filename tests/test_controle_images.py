"""Verdict des images : groupes, images neuves et conditions."""
import unittest

from entrainement.controle_images_apprises import cles, connues, groupes, total


class ControleImages(unittest.TestCase):
    def test_une_image_se_reconnait_sans_accent_ni_pluriel(self):
        self.assertEqual(cles("Puits de sciences"), cles("puit de science"))
        self.assertIn(cles("cordon-bleu"), connues([]))
        self.assertIn(cles("fine lame"), connues([{"image": "fines lames"}, {"image": ""}]))

    def test_groupes(self):
        l = [{"famille": "image élogieuse", "image": "fine lame"}, {"famille": "image élogieuse", "image": "ciment"},
             {"famille": "éloge retourné", "image": "ciment"}, {"famille": "généralisation", "image": ""}]
        g = groupes(l, {cles("fine lame")})
        self.assertEqual({n: len(x) for n, x in g.items()}, {"eloges": 2, "attaques": 1, "generalisations": 1, "eloges, image neuve": 1, "attaques, image neuve": 1})

    def test_total(self):
        self.assertEqual(total({"innocent": {"colorees": 2, "total": 5}, "desagreable": {"colorees": 0, "total": 0}}), {"colorees": 2, "total": 5})


if __name__ == "__main__":
    unittest.main()
