import json
import tempfile
import unittest
from pathlib import Path

from entrainement.entrainer import compacter, exporter
from entrainement.inference import charger_modele

RACINE = Path(__file__).resolve().parents[1]


class Format(unittest.TestCase):
    def aller_retour(self, modele):
        with tempfile.TemporaryDirectory() as d:
            exporter(modele, Path(d) / "m.js")
            texte = (Path(d) / "m.js").read_text(encoding="utf-8")
            return charger_modele(Path(d) / "m.js"), json.loads(texte.split("=", 1)[1].strip().rstrip(";"))

    def test_sans_perte(self):
        m = {"version": "x", "traits": {"b:a": 0, "b:é": 1, "constructor": 2},
             "tetes": {"rouge": {"biais": -0.5, "poids": [[0, 0.123], [2, -1.007]]}, "A1": {"biais": 0.1, "poids": []}}}
        relu, brut = self.aller_retour(m)
        self.assertEqual(relu, m)
        self.assertEqual(brut["traits"], ["b:a", "b:é", "constructor"])
        self.assertEqual((brut["tetes"]["rouge"]["indices"], brut["tetes"]["rouge"]["valeurs"]), ([0, 2], [123, -1007]))
        self.assertNotIn("poids", brut["tetes"]["rouge"])

    def test_poids_plus_precis_gardes_tels_quels(self):
        m = {"traits": {"a": 0}, "tetes": {"rouge": {"biais": 0, "poids": [[0, 0.12345]]}}}
        relu, brut = self.aller_retour(m)
        self.assertEqual(relu, m)
        self.assertIn("poids", brut["tetes"]["rouge"])

    def test_modele_livre(self):
        m = charger_modele(RACINE / "app" / "modele-donnees.js")
        relu, _ = self.aller_retour(m)
        self.assertEqual(relu["traits"], m["traits"])
        self.assertEqual({n: sorted(t["poids"]) for n, t in relu["tetes"].items()},
                         {n: sorted(t["poids"]) for n, t in m["tetes"].items()})


if __name__ == "__main__":
    unittest.main()
