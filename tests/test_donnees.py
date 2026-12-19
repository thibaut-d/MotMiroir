import json
import tempfile
import unittest
from pathlib import Path

from entrainement.donnees import cibles, exemples


def _message(id_, split, phrases, cible="net"):
    return {"id": id_, "registre": "proche", "split": split, "cible": cible,
            "phrases": [{"texte": t, "consensus": {"criteres": c, "atouts": a}}
                        for t, c, a in phrases]}


class Donnees(unittest.TestCase):
    def test_exemples_et_cibles(self):
        base = [_message(1, "entrainement", [
            ("Tu es nul.", {"A2": 3, "B3": 1}, {}),
            ("Je voudrais, si possible…", {"G2": 2}, {"P4": 1}),
        ])]
        with tempfile.TemporaryDirectory() as d:
            chemin = Path(d) / "base.jsonl"
            chemin.write_text("\n".join(json.dumps(m) for m in base), encoding="utf-8")
            ex = exemples(chemin)
        self.assertEqual(len(ex), 2)
        self.assertEqual(ex[0]["message"], 1)
        self.assertEqual(ex[0]["split"], "entrainement")
        self.assertEqual(cibles(ex[0]), {"rouge", "fam:A", "fam:B", "A2", "B3"})
        self.assertEqual(cibles(ex[1]), {"fam:G", "G2", "P4"})


if __name__ == "__main__":
    unittest.main()
