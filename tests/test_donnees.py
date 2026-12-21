import json
import tempfile
import unittest
from pathlib import Path

from entrainement.donnees import cibles, exemples, paires_retenues, variantes_llm

RACINE = Path(__file__).resolve().parent.parent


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
        self.assertEqual([e["index"] for e in ex], [0, 1])
        self.assertEqual(ex[0]["split"], "entrainement")
        self.assertEqual(cibles(ex[0]), {"rouge", "fam:A", "fam:B", "A2", "B3"})
        self.assertEqual(cibles(ex[1]), {"fam:G", "G2", "P4"})

    def test_variantes_llm_sans_ecartees(self):
        v = variantes_llm(RACINE / "donnees/v1/augmentation/positifs/positifs.jsonl")
        toutes = [x for liste in v.values() for x in liste]
        self.assertEqual(len(toutes), 696)
        self.assertFalse({"C4", "E2", "E3"} & {c for x in toutes for c in x["criteres"]})
        self.assertTrue(all((x["message"], x["index"]) == cle for cle, l in v.items() for x in l))
        self.assertTrue(all(x["augmente"] and "split" not in x for x in toutes))
        self.assertEqual({k for k in toutes[0]},
                         {"texte", "registre", "message", "index", "cible", "criteres", "atouts", "augmente"})

    def test_paires_retenues(self):
        lignes = [{"paire": 7, "moitie": h, "registre": "proche", "texte": h, "rejets": r,
                   "consensus": {"criteres": c, "atouts": {}}}
                  for h, c, r in (("anodine", {}, []), ("probleme", {"B3": 1}, []), ("refusee", {}, ["x"]))]
        with tempfile.TemporaryDirectory() as d:
            chemin = Path(d) / "p.jsonl"
            chemin.write_text("\n".join(json.dumps(x) for x in lignes), encoding="utf-8")
            p = paires_retenues(chemin)
        self.assertEqual([x["texte"] for x in p], ["anodine", "probleme"])
        self.assertEqual({(x["message"], x["index"]) for x in p}, {("paire-7", 0)})
        self.assertEqual(cibles(p[1]), {"rouge", "fam:B", "B3"})


if __name__ == "__main__":
    unittest.main()
