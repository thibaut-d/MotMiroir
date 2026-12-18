import csv
import tempfile
import unittest
from pathlib import Path

from outils.annotation_humaine import (
    comparer, exporter_feuille, kappa, lire_codes, lire_feuille, rouge,
)

MESSAGES = [
    {"id": 1, "registre": "proche", "relation": "couple", "situation": "S1",
     "phrases": ["Tu es toujours en retard.", "On se voit à 20 h ?"]},
    {"id": 2, "registre": "formel", "relation": "administration", "situation": "S2",
     "phrases": ["Je maintiens ma demande."]},
]


def annot(id_, *phrases):
    return {"id": id_, "indicateurs": [], "incertain": [], "phrases": [
        {"phrase": "", "criteres": [{"code": c, "gravite": g} for c, g in p.items()],
         "atouts": [], "incertain": [], "propos_rapporte": False, "commentaire": ""}
        for p in phrases]}


class LireCodes(unittest.TestCase):
    def test_codes_et_gravites(self):
        self.assertEqual(lire_codes("A1:2 B3:1"), {"A1": 2, "B3": 1})

    def test_separateurs_et_casse(self):
        self.assertEqual(lire_codes(" a1:2, b3:1 ;c1:3"), {"A1": 2, "B3": 1, "C1": 3})

    def test_vide(self):
        self.assertEqual(lire_codes(""), {})
        self.assertEqual(lire_codes("  -  "), {})

    def test_code_inconnu_refuse(self):
        with self.assertRaises(ValueError):
            lire_codes("Z9:2")

    def test_gravite_hors_bornes_refusee(self):
        with self.assertRaises(ValueError):
            lire_codes("A1:4")
        with self.assertRaises(ValueError):
            lire_codes("A1")


class Rouge(unittest.TestCase):
    def test_famille_g_ne_colore_pas(self):
        self.assertFalse(rouge({"G1": 2}))
        self.assertTrue(rouge({"G1": 2, "H1": 1}))

    def test_atout_ne_colore_pas(self):
        self.assertFalse(rouge({}))


class Kappa(unittest.TestCase):
    def test_accord_parfait(self):
        self.assertEqual(kappa([(True, True), (False, False)]), 1.0)

    def test_desaccord_total(self):
        self.assertAlmostEqual(kappa([(True, False), (False, True)]), -1.0)

    def test_une_seule_classe(self):
        self.assertEqual(kappa([(True, True), (True, True)]), 1.0)


class Feuille(unittest.TestCase):
    def test_aller_retour(self):
        with tempfile.TemporaryDirectory() as d:
            chemin = Path(d) / "feuille.csv"
            exporter_feuille(MESSAGES, chemin)
            with open(chemin, encoding="utf-8-sig", newline="") as f:
                lignes = list(csv.DictReader(f, delimiter=";"))
            self.assertEqual(len(lignes), 3)
            self.assertEqual(lignes[0]["phrase"], "Tu es toujours en retard.")
            self.assertNotIn("criteres_llm", lignes[0])
            lignes[0].update(criteres="B3:2 C1:1", gene="2")
            lignes[2].update(criteres="", gene="0")
            with open(chemin, "w", encoding="utf-8-sig", newline="") as f:
                w = csv.DictWriter(f, fieldnames=list(lignes[0]), delimiter=";")
                w.writeheader()
                w.writerows(lignes)
            lu = lire_feuille(chemin)
            self.assertEqual(lu[(1, 1)]["criteres"], {"B3": 2, "C1": 1})
            self.assertEqual(lu[(1, 1)]["gene"], 2)
            self.assertNotIn((1, 2), lu)  # ligne non remplie : ignorée
            self.assertEqual(lu[(2, 1)]["criteres"], {})


class Comparer(unittest.TestCase):
    def test_mesures(self):
        humain = {
            (1, 1): {"criteres": {"B3": 2}, "gene": 2},
            (1, 2): {"criteres": {}, "gene": 0},
            (2, 1): {"criteres": {"D3": 1}, "gene": 1},
        }
        llm = [annot(1, {"B3": 2, "C1": 1}, {}), annot(2, {})]
        m = comparer(humain, llm)
        self.assertEqual(m["phrases"], 3)
        self.assertEqual(m["rouge_accord"], 2)
        self.assertEqual(m["familles"]["B"], (1, 1, 1))  # humain, llm, les deux
        self.assertEqual(m["familles"]["C"], (0, 1, 0))
        self.assertEqual(m["memes_criteres"], 1)
        self.assertEqual(len(m["desaccords"]), 2)


if __name__ == "__main__":
    unittest.main()
