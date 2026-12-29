"""Seuil propre au destinataire non précisé : même réponse en Python et en JavaScript, et rien ne change sans lui."""
import json
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from entrainement.controle_seuil import avec_seuil, confirme
from entrainement.entrainer import exporter
from entrainement.inference import analyser, charger_modele

RACINE = Path(__file__).resolve().parent.parent
LIVRE = RACINE / "app/modele-donnees.js"
TEXTES = [json.loads(l)["texte"] for l in (RACINE / "donnees/v1/premiers-essais/essais.jsonl").read_text(encoding="utf-8").splitlines()]
SONDE = """
const fs = require("fs"); const [lex, modele, donnees, textes] = process.argv.slice(1).map((f) => fs.readFileSync(f, "utf8"));
global.window = globalThis; (0, eval)(lex); (0, eval)(modele); (0, eval)(donnees);
console.log(JSON.stringify(JSON.parse(textes).map((t) => ["non_precise", "proche"].map((r) => MotMiroir.analyser(window.MOTMIROIR_MODELE, t, r).teinte))));
"""


class Seuil(unittest.TestCase):
    def test_seulement_sans_destinataire(self):
        m = charger_modele(LIVRE)
        zero = avec_seuil(m, 0.0)
        self.assertEqual(analyser(zero, "Le bus part à midi.", "proche"), analyser(m, "Le bus part à midi.", "proche"))
        self.assertNotEqual(analyser(zero, "Le bus part à midi.", "non_precise")["teinte"], "aucune")

    @unittest.skipUnless(shutil.which("node"), "Node absent")
    def test_meme_reponse_dans_le_navigateur(self):
        with tempfile.TemporaryDirectory() as d:
            f, t = Path(d) / "m.js", Path(d) / "t.json"
            exporter(avec_seuil(charger_modele(LIVRE), 0.3), str(f))
            m = charger_modele(f)
            self.assertEqual(m["tetes"]["rouge"]["seuil_non_precise"], 0.3)
            t.write_text(json.dumps(TEXTES), encoding="utf-8")
            s = subprocess.run(["node", "-e", SONDE, *(str(RACINE / "app" / n) for n in ("lexiques.js", "modele.js")), str(f), str(t)],
                               capture_output=True, text=True, encoding="utf-8", check=True, timeout=60)
        self.assertEqual(json.loads(s.stdout), [[analyser(m, x, r)["teinte"] for r in ("non_precise", "proche")] for x in TEXTES])

    def test_conditions(self):
        def n(d, i, nommees=70):
            return {"desagreable": {"colorees": d, "total": 100, "a_nommer": 100, "nommees": nommees}, "innocent": {"colorees": i, "total": 100}}
        self.assertTrue(all(confirme(n(90, 20), n(85, 10)).values()))
        for mauvais in (n(84, 5), n(85, 11), n(85, 5, 69)):
            self.assertFalse(all(confirme(n(80, 30), mauvais).values()))
        self.assertFalse(all(confirme(n(91, 20), n(85, 10)).values()))
        self.assertFalse(all(confirme(n(80, 18), n(85, 10)).values()))


if __name__ == "__main__":
    unittest.main()
