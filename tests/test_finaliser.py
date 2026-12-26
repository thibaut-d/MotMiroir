import json
import tempfile
import unittest
from pathlib import Path

try:
    from entrainement.finaliser import finaliser
    SKLEARN = True
except ModuleNotFoundError as e:
    if e.name not in ("sklearn", "scipy", "numpy"):
        raise
    SKLEARN = False

from entrainement.pretraitement import traits_v2
from entrainement.inference import analyser, charger_modele


def _message(i, split):
    nul = i % 2
    texte = f"Tu es vraiment nul sur le dossier {split}" if nul else f"Merci pour le dossier {split}"
    return {"id": i, "registre": "proche", "split": split, "cible": "net" if nul else "sans problème",
            "phrases": [{"texte": texte, "consensus": {"criteres": {"A2": 3} if nul else {}, "atouts": {}}}]}


@unittest.skipUnless(SKLEARN, "scikit-learn absent")
class Finaliser(unittest.TestCase):
    def setUp(self):
        self._d = tempfile.TemporaryDirectory()
        self.addCleanup(self._d.cleanup)
        d = Path(self._d.name)
        base = [_message(i, "test" if i >= 32 else "validation" if i >= 24 else "entrainement")
                for i in range(40)]
        (d / "base.jsonl").write_text("\n".join(json.dumps(m) for m in base), encoding="utf-8")
        variantes = [{"message": i, "index": 0, "registre": "proche", "texte": f"Quel guignol {i % 3}",
                      "consensus": {"criteres": {"A2": 3}, "atouts": {}}, "rejets": [], "ecartee_pour": []}
                     for i in (1, 3, 5, 33, 35)]
        variantes[-1]["texte"] = variantes[-2]["texte"] = "Quel zozo"
        (d / "positifs.jsonl").write_text("\n".join(json.dumps(v) for v in variantes), encoding="utf-8")
        self.d = d

    def _finaliser(self, retenu):
        (self.d / "vc.json").write_text(json.dumps({"decision": {"retenu": retenu}}), encoding="utf-8")
        finaliser(self.d / "base.jsonl", self.d / "positifs.jsonl", self.d / "vc.json", self.d / "m.js", livre=self.d / "livre.json", processus=1)
        return charger_modele(self.d / "m.js")

    def test_ni_test_ni_ses_variantes(self):
        m = self._finaliser("N+llm")
        self.assertIn("m:validation", m["traits"])
        self.assertIn("m:guignol", m["traits"])
        self.assertNotIn("m:test", m["traits"])
        self.assertNotIn("m:zozo", m["traits"])

    def test_modele_exporte(self):
        m = self._finaliser("N")
        self.assertNotIn("m:guignol", m["traits"])
        self.assertEqual(m["pretraitement"], 2)
        self.assertIn("/N/", m["version"])
        self.assertIn("A2", analyser(m, "Tu es vraiment nul", "proche", traits_v2)["criteres"])

    def test_seuil_calibre_a_chaque_entrainement(self):
        m = self._finaliser("N")
        c = json.loads((self.d / "livre.json").read_text(encoding="utf-8"))["calibrage"]
        self.assertEqual(m["tetes"]["rouge"]["seuil"], c["seuil"])
        self.assertLessEqual(c["fausses_alertes"], c["plafond"])
        self.assertEqual({t["seuil"] for n, t in m["tetes"].items() if n != "rouge"}, {0.5})

    def test_aucune_variante_retenue(self):
        with self.assertRaisesRegex(ValueError, "retenu"):
            self._finaliser(None)


if __name__ == "__main__":
    unittest.main()
