"""Liste d'injures : ce qu'elle voit, ce qu'elle doit laisser, et la même réponse en Python et en JavaScript.

Avertissement : ce test cite de vraies injures."""
import json
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from entrainement.inference import analyser, charger_modele
from entrainement.injures import SOURCE, lire, reperer

RACINE = Path(__file__).resolve().parent.parent
ESSAIS = [json.loads(l)["texte"] for l in (RACINE / "donnees/v1/premiers-essais/essais.jsonl").read_text(encoding="utf-8").splitlines()]
VUES = {
    "A2": ["Connard", "c*nnard", "CONNNARD !!", "fdp", "va te faire foutre", "Espèce de gland", "t'es un gland", "sale porc", "tes con",
           "Franchement tu es un connard et tu le sais.", "bâtard", "s4lope", "vous êtes des clowns", "p***", "b@tard", "bitches", "gros cave",
           "cretain", "enfoirrer", "conart", "pov tach", "gro por", "ptit c*n", "t kon ou koi", "b o u f f o n", "grosse vache"],
    "H2": ["merde", "m*rde", "tabarnak", "ptn", "Putain !!", "oh merde", "putain de merde"],
}
LAISSEES = ["Putain trop bien !!", "Bordel, on a gagné !", "Merde, j'ai raté mon train", "On visite Bitche demain", "jean@exemple.fr", "Le gland tombe du chêne.", "J'ai pris un bâtard à la boulangerie.", "Il m'a traité de connard.", "Quelle gueule de bois !",
            "T'es crevé, repose-toi.", "Tes moules sont trop cuites.", "un clown", "Le porc est en promotion.", "Je suis juif", "Un chili con carne",
            "Tu es un ami.", "Vous êtes malade depuis hier", "On m'a pris pour un imbécile.", "La pédale de frein est dure.", "La ferme de mon oncle", "", "***", "1/2",
            "Il est tard", "Je vais bien", "Mon cabas est plein", "Une hostie", "Viens emmener ton chat", "Certain ?", "J'ai lu Gogol", "a b c d e",
            "La grosse vache broute.", "T'es tard ce soir", "Quel ton !", "Un grand boulevard", "Ma salopette bleue", "J'attends le salon"]
SONDE = """
const fs = require("fs"); const [lex, modele, livre, inj, textes] = process.argv.slice(1).map((f) => fs.readFileSync(f, "utf8"));
global.window = globalThis; (0, eval)(lex); (0, eval)(modele); (0, eval)(livre);
const M = Object.assign({}, window.MOTMIROIR_MODELE, { injures: JSON.parse(inj) });
console.log(JSON.stringify(JSON.parse(textes).map((t) => { const r = MotMiroir.analyser(M, t, "non_precise");
  return [MotMiroir.reperer(t, M.injures), Object.keys(r.criteres).sort(), r.familles, r.teinte]; })));
"""


class Injures(unittest.TestCase):
    def test_reconnues(self):
        for code, textes in VUES.items():
            for t in textes:
                with self.subTest(t):
                    self.assertIn(code, reperer(t, lire()))

    def test_sens_ordinaire(self):
        for t in LAISSEES:
            with self.subTest(t):
                self.assertEqual(reperer(t, lire()), set())

    def test_sans_lexique_rien_ne_change(self):
        modele = charger_modele(RACINE / "app/modele-donnees.js")
        nu = {c: v for c, v in modele.items() if c != "injures"}
        r = analyser({**nu, "injures": lire()}, "salaud", "non_precise")
        self.assertIn("A2", r["criteres"])
        self.assertNotEqual(r["teinte"], "aucune")
        self.assertNotIn("A2", analyser(nu, "salaud", "non_precise")["criteres"])

    @unittest.skipUnless(shutil.which("node"), "Node absent")
    def test_meme_reponse_dans_le_navigateur(self):
        modele = {**charger_modele(RACINE / "app/modele-donnees.js"), "injures": lire()}
        textes = ESSAIS + LAISSEES + [t for l in VUES.values() for t in l]
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "textes.json"
            f.write_text(json.dumps(textes), encoding="utf-8")
            s = subprocess.run(["node", "-e", SONDE, *(str(RACINE / "app" / n) for n in ("lexiques.js", "modele.js", "modele-donnees.js")), str(SOURCE), str(f)],
                               capture_output=True, text=True, encoding="utf-8", check=True, timeout=60)
        for t, js in zip(textes, json.loads(s.stdout), strict=True):
            r = analyser(modele, t, "non_precise")
            with self.subTest(t):
                self.assertEqual(js, [sorted(reperer(t, modele["injures"])), sorted(r["criteres"]), r["familles"], r["teinte"]])


if __name__ == "__main__":
    unittest.main()
