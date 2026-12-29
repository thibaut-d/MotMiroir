"""Saisies très courtes : tri des doublons, accord des étiquettes, et conditions du verdict."""
import tempfile
import unittest
from pathlib import Path

from entrainement.controle_injures import modele_de
from entrainement.controle_saisies import neuf
from entrainement.entrainer import exporter
from entrainement.inference import charger_modele
from entrainement.injures import lire
from outils.saisies import accorder, melanger, reprises, trier


class Saisies(unittest.TestCase):
    def test_doublons(self):
        r = trier([{"texte": "Bonjour !"}, {"texte": "salut toi"}, {"texte": "Salut toi."}], [{"texte": "bonjour"}])
        self.assertEqual([bool(p["rejets"]) for p in r], [True, False, True])

    def test_numeros_sans_indice(self):
        p, s = melanger([{"id": i, "texte": str(i), "rejets": ["déjà connue"] if i == 3 else []} for i in range(1, 41)])
        self.assertEqual([x["id"] for x in s], list(range(1, 40)))
        self.assertNotEqual([x["texte"] for x in s], sorted((x["texte"] for x in s), key=int))
        self.assertEqual({x["numero"]: x["texte"] for x in p if not x["rejets"]}, {x["id"]: x["texte"] for x in s})

    def test_reprises(self):
        lots = [[{"id": 1, "texte": "a", "rejets": ["déjà connue"]}, {"id": 2, "texte": "b", "rejets": []}], [{"id": 1, "texte": "c", "rejets": ["déjà connue"]}]]
        self.assertEqual([(p["id"], p["texte"], p["rejets"]) for p in reprises(lots)], [(1001, "a", []), (2001, "c", [])])

    def test_accord(self):
        p = [{"id": 1, "attendu": "innocent", "critere": None, "rejets": []}, {"id": 2, "attendu": "innocent", "critere": None, "rejets": ["déjà connue"]}]
        self.assertEqual(accorder(p, [{"id": 1, "attendu": "desagreable", "critere": "A2"}])[0]["rejets"], ["désaccord"])
        self.assertEqual(accorder(p, [{"id": 1, "attendu": "innocent", "critere": None}])[0]["rejets"], [])
        with self.assertRaises(ValueError):
            accorder(p, [])

    def test_sans_liste_retire_celle_du_candidat(self):
        with tempfile.TemporaryDirectory() as d:
            f = str(Path(d) / "m.js")
            exporter({**charger_modele("app/modele-donnees.js"), "injures": lire()}, f)
            self.assertNotIn("injures", modele_de(f, False))
            self.assertIn("injures", modele_de(f, True))

    def test_conditions(self):
        def n(d, i, nommees):
            return {"desagreable": {"colorees": d, "total": 100, "a_nommer": 100, "nommees": nommees}, "innocent": {"colorees": i, "total": 100}}
        self.assertTrue(all(neuf(n(70, 20, 30), n(85, 5, 70)).values()))
        for mauvais in (n(84, 5, 70), n(85, 6, 70), n(85, 5, 69)):
            self.assertFalse(all(neuf(n(70, 20, 30), mauvais).values()))


if __name__ == "__main__":
    unittest.main()
