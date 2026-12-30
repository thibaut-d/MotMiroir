"""Liste d'éloges : ce qu'elle lève, ce qu'elle doit laisser, et la même réponse en Python et en JavaScript."""
import json
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from entrainement.eloges import elogieuse, lire
from entrainement.inference import analyser, charger_modele
from tests.test_injures import ESSAIS

RACINE = Path(__file__).resolve().parent.parent
LEVEES = ["Tu es belle", "Vous êtes adorable !", "tu es la plus belle", "T'es si drôle", "Je t'aime", "Tu me manques", "Ta gentillesse me touche.",
          "tu est un puit de sciences ?", "Tu es un puits de science.", "Vous êtes de vrais puits de science !", "T'es une encyclopédie vivante", "Tu es un cordon-bleu.",
          "Tu es un boute en train", "Tu as un cœur en or", "Vous êtes vraiment hors pair", "Tu as la beauté d'une reine"]
LAISSEES = ["Tu n'es pas belle", "T'es plus belle", "Tu es belle ?", "Tu es gentil mais lent", "Quel manque de classe.", "Si tu es gentille", "Tu te crois drôle",
            "Tu es belle...", "Belle réussite, encore une fois.", "Tu es presque intelligent", "On est mieux sans toi", "Tu es belle 🙄", "", "Bravo", "Tu es belle xzqwv",
            "Tu es un puits de science, mais tu ne sers à rien.", "Tu n'es pas un puits de science", "Quel puits de science !", "Toi, un puits de science ?",
            "Tu te crois un puits de science ?", "Tu es un puits sans fond.", "Tu es un boulet.", "Tu es un puits de science ou un menteur ?", "Tu es un puits de science...",
            "Vous avez l'enthousiasme d'une serpillière.", "Tu as la grâce d'un éléphant.", "Tu as le charme d'une porte de prison."]
SONDE = """
const fs = require("fs"); const [lex, modele, livre, inj, elo, textes] = process.argv.slice(1).map((f) => fs.readFileSync(f, "utf8"));
global.window = globalThis; (0, eval)(lex); (0, eval)(modele); (0, eval)(livre);
const M = Object.assign({}, window.MOTMIROIR_MODELE, { injures: JSON.parse(inj), eloges: JSON.parse(elo) });
console.log(JSON.stringify(JSON.parse(textes).map((t) => { const r = MotMiroir.analyser(M, t, "non_precise");
  return [MotMiroir.elogieuse(t, M), Object.keys(r.criteres).sort(), r.familles, r.teinte]; })));
"""


class Eloges(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.modele = {**charger_modele(RACINE / "app/modele-donnees.js"), "eloges": lire()}

    def test_levees(self):
        for t in LEVEES:
            with self.subTest(t):
                self.assertTrue(elogieuse(t, self.modele))
                self.assertEqual(analyser(self.modele, t, "non_precise")["teinte"], "aucune")

    def test_laissees_au_modele(self):
        for t in LAISSEES:
            with self.subTest(t):
                self.assertFalse(elogieuse(t, self.modele))

    def test_une_injure_reste_signalee(self):
        self.assertNotEqual(analyser(self.modele, "Tu es belle, connasse", "non_precise")["teinte"], "aucune")

    @unittest.skipUnless(shutil.which("node"), "Node absent")
    def test_meme_reponse_dans_le_navigateur(self):
        textes = ESSAIS + LEVEES + LAISSEES + [json.loads(l)["texte"] for l in (RACINE / "donnees/v1/complement/saisies4/apprentissage.jsonl").read_text(encoding="utf-8").splitlines()]
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "textes.json"
            f.write_text(json.dumps(textes), encoding="utf-8")
            s = subprocess.run(["node", "-e", SONDE, *(str(RACINE / n) for n in ("app/lexiques.js", "app/modele.js", "app/modele-donnees.js", "entrainement/injures.json", "entrainement/eloges.json")), str(f)],
                               capture_output=True, text=True, encoding="utf-8", check=True, timeout=60)
        for t, js in zip(textes, json.loads(s.stdout), strict=True):
            r = analyser(self.modele, t, "non_precise")
            with self.subTest(t):
                self.assertEqual(js, [elogieuse(t, self.modele), sorted(r["criteres"]), r["familles"], r["teinte"]])
