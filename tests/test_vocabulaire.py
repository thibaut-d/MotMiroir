import json
import tempfile
import unittest
from pathlib import Path

from entrainement.mesure_vocabulaire import TETES, verdict_vocabulaire, vocabulaire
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

    def test_verdict(self):
        r = {"vocabulaire": [70, 100], "anodine": [20, 100]}
        for b, a, ok in ((73, 20, True), (72, 20, False), (75, 21, False), (70, 15, True), (69, 10, False)):
            self.assertEqual(verdict_vocabulaire(r, {"vocabulaire": [b, 100], "anodine": [a, 100]}), ok)


if __name__ == "__main__":
    unittest.main()
