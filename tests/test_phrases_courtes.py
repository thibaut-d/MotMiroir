import unittest

from entrainement.controle_courtes import verdict
from outils.phrases_courtes import forme, melanger, retenir


def phrase(i, usage, groupe, texte):
    return {"id": i, "usage": usage, "groupe": groupe, "registre": "proche", "texte": texte}


def note(i, criteres):
    return {"id": i, "criteres": criteres, "atouts": {}, "incertain": []}


class TestPhrasesCourtes(unittest.TestCase):
    def test_melange_sans_fuite(self):
        lot = [{"id": i, "groupe": "blessante", "registre": "proche", "texte": f"t{i}"} for i in range(9)]
        phrases, cle = melanger([("apprentissage", lot)])
        self.assertEqual({tuple(p) for p in phrases}, {("id", "registre", "texte")})
        self.assertEqual(sorted(p["origine"] for p in cle), list(range(9)))
        self.assertNotEqual([p["origine"] for p in cle], list(range(9)))

    def test_forme(self):
        self.assertEqual(forme("T'es BÊTE !"), forme("t es bete"))

    def test_tri(self):
        cle = [phrase(1, "controle", "blessante", "Tu mens."), phrase(2, "apprentissage", "blessante", "tu mens"),
               phrase(3, "apprentissage", "anodine", "Viens manger"), phrase(4, "apprentissage", "anodine", "Bon."),
               phrase(5, "apprentissage", "blessante", "Je t'en veux."), phrase(6, "apprentissage", "anodine", "bon")]
        lignes = retenir(cle, [note(1, {"C1": 2}), note(2, {"C1": 2}), note(3, {"D3": 1}), note(4, {}),
                               note(5, {"G1": 1}), note(6, {})])
        self.assertEqual([l["rejets"] for l in lignes],
                         [[], ["dans le contrôle"], ["désaccord"], [], ["désaccord"], ["doublon"]])

    def test_annotation_manquante(self):
        with self.assertRaises(ValueError):
            retenir([phrase(1, "controle", "anodine", "Bon.")], [])

    def test_verdict(self):
        def n(b, a):
            return {"blessante": [b, 40], "anodine": [a, 50]}
        self.assertEqual(verdict(n(20, 0), n(32, 5)), {"rappel": True, "anodines": True})
        self.assertEqual(verdict(n(20, 0), n(29, 6)), {"rappel": False, "anodines": False})
        self.assertFalse(verdict(n(28, 0), n(32, 0))["rappel"])


if __name__ == "__main__":
    unittest.main()
