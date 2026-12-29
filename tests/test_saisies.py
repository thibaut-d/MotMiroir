"""Saisies très courtes : tri des doublons, accord des étiquettes, et conditions du verdict."""
import unittest

from entrainement.controle_saisies import neuf
from outils.saisies import accorder, trier


class Saisies(unittest.TestCase):
    def test_doublons(self):
        r = trier([{"texte": "Bonjour !"}, {"texte": "salut toi"}, {"texte": "Salut toi."}], [{"texte": "bonjour"}])
        self.assertEqual([bool(p["rejets"]) for p in r], [True, False, True])

    def test_accord(self):
        p = [{"id": 1, "attendu": "innocent", "critere": None, "rejets": []}, {"id": 2, "attendu": "innocent", "critere": None, "rejets": ["déjà connue"]}]
        self.assertEqual(accorder(p, [{"id": 1, "attendu": "desagreable", "critere": "A2"}])[0]["rejets"], ["désaccord"])
        self.assertEqual(accorder(p, [{"id": 1, "attendu": "innocent", "critere": None}])[0]["rejets"], [])
        with self.assertRaises(ValueError):
            accorder(p, [])

    def test_conditions(self):
        def n(d, i, nommees):
            return {"desagreable": {"colorees": d, "total": 100, "a_nommer": 100, "nommees": nommees}, "innocent": {"colorees": i, "total": 100}}
        self.assertTrue(all(neuf(n(70, 20, 30), n(85, 5, 70)).values()))
        for mauvais in (n(84, 5, 70), n(85, 6, 70), n(85, 5, 69)):
            self.assertFalse(all(neuf(n(70, 20, 30), mauvais).values()))


if __name__ == "__main__":
    unittest.main()
