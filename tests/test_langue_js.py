"""Découpage du petit modèle de langue : même suite de morceaux en Python et en JavaScript.

Le modèle n'est pas dans le dépôt : sans lui, ou sans la bibliothèque tokenizers, ces essais sont sautés.
Pour les lancer : archives-locales/langue/venv/Scripts/python -m unittest tests.test_langue_js
Une phrase sur onze est comparée ; toutes avec la variable TOUT=1 (44 065 textes, aucun écart le 30 décembre 2026).
"""
import json
import os
import shutil
import subprocess
import unittest
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
JETONS = [RACINE / "archives-locales" / "langue" / d / "jetons.json" for d in ("livrable-12-6-1", "francais-8-1")]
BIZARRES = ["", " ", "a", "É", "ﬁn de l’été… «\u00a0Œuvre\u00a0»", "Ｔｕ ｅｓ ｎｕｌ", "👩‍👩‍👧 bravo 🤦🏽‍♀️!!", "e\u0301te\u0301  a\u0300  la", "中文 et русский",
            "\u200bvide\ufeff", "½ ™ ①", "mot" * 80, "non " * 120, "\x07 bip", "ا هلا", "🇫🇷🇧🇪", "ç̧̧̧ z̴̢a̶l̷g̸o̵", "▁déjà▁là", "\tTab\u3000large"]
JS = """
const fs = require("fs");
require(process.argv[1]);
const decouper = MotMiroirDecoupe.creer(JSON.parse(fs.readFileSync(process.argv[2], "utf8")));
console.log(JSON.stringify(JSON.parse(fs.readFileSync(0, "utf8")).map(decouper)));
"""


def phrases():
    vues = set(BIZARRES)
    for f in sorted((RACINE / "donnees" / "v1").rglob("*.jsonl")):
        for ligne in f.read_text(encoding="utf-8").splitlines():
            t = json.loads(ligne).get("texte") if ligne.strip() else None
            if isinstance(t, str):
                vues.update((t, "hierarchie : " + t) if len(vues) % 4 == 0 else (t,))
    reste = sorted(vues - set(BIZARRES))
    return BIZARRES + (reste if "TOUT" in os.environ else reste[::11])


class Decoupe(unittest.TestCase):
    def test_memes_morceaux(self):
        try:
            from tokenizers import Tokenizer
        except ImportError:
            self.skipTest("bibliothèque tokenizers absente")
        jetons = [j for j in JETONS if j.exists()]
        if not jetons or not shutil.which("node"):
            self.skipTest("modèle ou Node absent")
        for j in jetons:
            with self.subTest(j.parent.name):
                self.comparer(Tokenizer.from_file(str(j)), j)

    def comparer(self, jeton, fichier):
        jeton.enable_truncation(96)
        textes = phrases()
        attendu = [e.ids for e in jeton.encode_batch(textes)]
        r = subprocess.run(["node", "-e", JS, str(RACINE / "app" / "langue" / "decoupe.js"), str(fichier)],
                           input=json.dumps(textes), capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(r.returncode, 0, r.stderr[-2000:])
        ecarts = [(t, a, b) for t, a, b in zip(textes, attendu, json.loads(r.stdout)) if a != b]
        self.assertEqual(ecarts[:5], [], f"{len(ecarts)} écarts sur {len(textes)}")
        print(f"{len(textes)} textes comparés")


if __name__ == "__main__":
    unittest.main()
