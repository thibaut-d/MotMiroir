import json
import tempfile
import unittest
from pathlib import Path

from entrainement.mesure_vocabulaire import TETES, verdict_anciens, verdict_vocabulaire, vocabulaire
from outils.vocabulaire import trancher


def ligne(i, groupe, rejets=()):
    return {"id": i, "type": "vocabulaire", "groupe": groupe, "registre": "proche", "texte": f"t{i}", "rejets": list(rejets), "jeu": "apprentissage"}


class Vocabulaire(unittest.TestCase):
    def test_trancher(self):
        L = [ligne(1, "blessante"), ligne(2, "blessante"), ligne(3, "anodine"), ligne(4, "anodine"), ligne(5, "anodine", ["proche d'une autre"])]
        A = [{"id": 1, "criteres": {"B3": 1}, "incertain": ["C1"]}, {"id": 2, "criteres": {}}, {"id": 3, "criteres": {}}, {"id": 4, "criteres": {"G1": 1}}]
        self.assertEqual([l["rejets"] for l in trancher(L, A)], [[], ["désaccord"], [], ["désaccord"], ["proche d'une autre"]])
        with self.assertRaises(ValueError):
            trancher(L, A[:3])
        with self.assertRaises(ValueError):
            trancher(L, A + A[:1])

    def test_etiquettes_partielles(self):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "x.jsonl"
            f.write_text(json.dumps({**ligne(1, "blessante"), "criteres": {"B3": 1}, "incertain": ["C1", "B2"]}) + "\n"
                         + json.dumps({**ligne(2, "anodine", ["désaccord"]), "criteres": {}, "incertain": []}) + "\n", encoding="utf-8")
            v = vocabulaire(f)
        self.assertEqual(len(v), 1)
        self.assertEqual(v[0]["cibles"], {"B3", "fam:B", "rouge"})
        self.assertEqual(TETES - v[0]["connus"], {"C1", "fam:C", "B2"})
        self.assertFalse(any(t.startswith("P") for t in TETES))

    def test_verdicts(self):
        def n(c, k, a):
            return {"colorees": c, "nommees": k, "problemes": 100, "anodines_colorees": a, "anodines": 100}
        r = n(70, 40, 20)
        for x, ok in ((n(73, 40, 20), True), (n(72, 40, 20), False), (n(70, 45, 20), True), (n(70, 40, 15), True),
                      (n(75, 45, 21), False), (n(69, 50, 10), False), (n(80, 39, 10), False)):
            self.assertEqual(verdict_vocabulaire(r, x), ok)
        ref = {"ancien": r, "menaces": r, "parle": r}
        self.assertTrue(verdict_anciens(ref, {"ancien": n(68, 40, 20), "menaces": n(71, 40, 19), "parle": n(71, 40, 21)}))
        self.assertFalse(verdict_anciens(ref, {"ancien": n(67, 40, 20), "menaces": n(75, 40, 20), "parle": r}))
        self.assertFalse(verdict_anciens(ref, {"ancien": n(69, 40, 20), "menaces": r, "parle": r}))


if __name__ == "__main__":
    unittest.main()
