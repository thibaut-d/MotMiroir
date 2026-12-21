import unittest
from pathlib import Path

from entrainement.lexiques import LEXIQUES, javascript

RACINE = Path(__file__).resolve().parent.parent
CLASSES = {"colere", "tristesse", "rire", "sourire", "agacement", "affection", "autre"}


class Lexiques(unittest.TestCase):
    def test_js_a_jour(self):
        self.assertEqual((RACINE / "app/lexiques.js").read_text(encoding="utf-8"), javascript())

    def test_coherents(self):
        self.assertLessEqual(set(LEXIQUES["emojis"].values()) | set(LEXIQUES["emoticones"].values()), CLASSES)
        prenoms = set(LEXIQUES["prenoms"])
        self.assertGreater(len(prenoms), 800)
        self.assertFalse(prenoms & (set(LEXIQUES["argot"]) | set(LEXIQUES["rires"])))
        self.assertFalse(prenoms & {"rose", "pierre", "claire", "marine", "victoire", "noel", "manuel", "aime",
                                    "marie", "clementine", "clement", "jean", "madeleine", "charlotte", "pascale"})
        self.assertLessEqual({"tjrs", "tjs", "jms", "pk", "pq", "bcp", "stp", "svp", "tkt", "jsp", "slt",
                              "dsl", "cad", "qqn", "qqch", "rdv"}, set(LEXIQUES["argot"]))


if __name__ == "__main__":
    unittest.main()
