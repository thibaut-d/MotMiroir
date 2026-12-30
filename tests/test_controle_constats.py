"""Verdict de s7 : conditions sur les constats, et poids des reproches du lot précédent."""
import json
import unittest
from pathlib import Path

from entrainement.controle_constats import COLOREES, CONSTATS, conditions
from entrainement.controle_images_apprises import ELOGES
from entrainement.mesure_vocabulaire import generalisations

MESURE = json.loads(Path("entrainement/mesure-images.json").read_text(encoding="utf-8"))


def verdict(teintes=None, **s7):
    s5 = {"constats": 10, "generalisations": 60, "eloges": 30, "attaques": 50}
    neuf = {"s5": s5, "s7": {**s5, "eloges": 20, **s7}}
    vus = {n: {k: {"colorees": 5, "total": 10} for k in ("innocent", "desagreable")} for n in ("s5", "s7")}
    mesure = {k: {**v, "s7": v["en ligne"]} if isinstance(v, dict) and "en ligne" in v else v for k, v in MESURE.items()}
    reponses = {**{t: "aucune" for t in (*CONSTATS, *ELOGES)}, **{t: "forte" for t in COLOREES}, **(teintes or {})}
    c = conditions({n: {g: {"colorees": x} for g, x in v.items()} for n, v in neuf.items()}, vus, mesure, reponses, {"teinte": "claire", "criteres": {"B3": 1}})
    return {k for k, ok in c.items() if not ok}


class ControleConstats(unittest.TestCase):
    def test_bornes(self):
        self.assertFalse({k for k in verdict() if k[0] in "123459"})
        self.assertIn("1 constats ≤ s5", verdict(constats=11))
        self.assertIn("2 généralisations ≥ s5 − 2", verdict(generalisations=57))
        self.assertIn("3 éloges ≤ 2/3 de s5", verdict(eloges=21))
        self.assertIn("3 attaques ≥ s5 − 2", verdict(attaques=47))

    def test_phrases_nommees(self):
        self.assertIn("9 sans couleur", verdict({CONSTATS[0]: "claire"}))
        self.assertIn("9 colorées", verdict({COLOREES[1]: "aucune"}))

    def test_les_reproches_du_lot_precedent_sont_reconnus(self):
        g = generalisations()
        self.assertGreater(len(g), 70)
        self.assertTrue(all(m.startswith("saisie-7-") for m in g))


if __name__ == "__main__":
    unittest.main()
