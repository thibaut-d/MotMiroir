import json
import tempfile
import unittest
from pathlib import Path

from entrainement.inference import analyser, charger_modele, decouper, probabilites

MODELE = {
    "version": "test", "pretraitement": 1,
    "traits": {"m:nul": 0, "m:toujours": 1, "t:?": 2},
    "tetes": {
        "rouge": {"biais": -2.0, "poids": [[0, 5.0], [1, 3.0]], "seuil": 0.5},
        "fam:A": {"biais": -2.0, "poids": [[0, 5.0]], "seuil": 0.5},
        "A2": {"biais": -2.0, "poids": [[0, 5.0]], "seuil": 0.5},
        "fam:B": {"biais": -2.0, "poids": [[1, 3.0]], "seuil": 0.5},
        "B3": {"biais": -2.0, "poids": [[1, 1.0]], "seuil": 0.5},
    },
    "gravites": {"A2": 3, "B3": 2},
    "libelles": {"A2": "Insulte", "B3": "Généralisation"},
}


class Inference(unittest.TestCase):
    def test_trait_inconnu_ignore(self):
        p = probabilites(MODELE, "Bonjour madame", "formel")
        self.assertAlmostEqual(p["A2"], 0.1192029, places=6)

    def test_vide(self):
        r = analyser(MODELE, "", "proche")
        self.assertEqual(r["score"], 0.0)
        self.assertEqual(r["teinte"], "aucune")
        self.assertEqual(r["criteres"], {})

    def test_critere_detecte(self):
        r = analyser(MODELE, "T'es nul", "proche")
        self.assertEqual(r["criteres"], {"A2": 3})
        self.assertEqual(r["score"], 1.0)
        self.assertEqual(r["teinte"], "soutenu")

    def test_famille_sans_critere(self):
        r = analyser(MODELE, "Toujours pareil", "proche")
        self.assertEqual(r["criteres"], {})
        self.assertEqual(r["familles"], ["B"])
        self.assertEqual(r["teinte"], "clair")

    def _seul(self, **tetes):
        """« tiens » n'allume que les têtes données ; la tête rouge dit non."""
        tete = {"biais": -2.0, "poids": [[3, 5.0]], "seuil": 0.5}
        return {**MODELE, "traits": {**MODELE["traits"], "m:tiens": 3},
                "tetes": {**MODELE["tetes"], **{n: tete for n in tetes}},
                "gravites": {**MODELE["gravites"], **{n: g for n, g in tetes.items() if g}}}

    def test_critere_sans_tete_rouge_ignore(self):
        modele = self._seul(D1=2, **{"fam:D": None})
        r = analyser(modele, "Tiens !!", "proche")
        self.assertEqual((r["criteres"], r["familles"], r["teinte"]), ({}, [], "aucune"))
        r = analyser(modele, "Tiens !!", "proche", confirmation=False)
        self.assertEqual((r["criteres"], r["teinte"]), ({"D1": 2, "H1": 2}, "soutenu"))
        self.assertIn("D1", analyser(modele, "Tiens, nul", "proche")["criteres"])

    def test_famille_g_et_atouts_sans_tete_rouge(self):
        r = analyser(self._seul(G2=2, P4=1, **{"fam:G": None}), "Tiens", "proche")
        self.assertEqual((r["criteres"], r["atouts"], r["familles"]), ({"G2": 2}, {"P4": 1}, ["G"]))

    def test_h1_par_regle(self):
        """La graphie précise une phrase déjà problématique : H1 s'ajoute alors."""
        modele = {**MODELE, "gravites": {**MODELE["gravites"], "H1": 2}}
        r = analyser(modele, "T'es nul ?!", "proche")
        self.assertIn("H1", r["criteres"])
        self.assertIn("H", r["familles"])

    def test_h1_sans_reproche_ignore(self):
        """L'enthousiasme et les noms en capitales ne sont pas H1 (taxonomie)."""
        modele = {**MODELE, "gravites": {**MODELE["gravites"], "H1": 2}}
        for phrase in ("Super, merci !!", "Madame DUPONT, voici le document.", "Vraiment ?!"):
            r = analyser(modele, phrase, "formel")
            self.assertEqual(r["criteres"], {}, phrase)
            self.assertEqual(r["teinte"], "aucune", phrase)

    def test_ponctuation_seule(self):
        for phrase in ("!!", "?!", "???", "..."):
            r = analyser(MODELE, phrase, "proche")
            self.assertEqual(r["score"], 0.0, phrase)
            self.assertEqual(r["criteres"], {}, phrase)

    def test_chargement_js(self):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "m.js"
            f.write_text("window.MOTMIROIR_MODELE = " + json.dumps(MODELE) + ";\n", encoding="utf-8")
            self.assertEqual(charger_modele(f), MODELE)

    def test_decouper(self):
        self.assertEqual(
            decouper("Bonjour. Tu es là ? Oui !\nÀ demain"),
            ["Bonjour.", "Tu es là ?", "Oui !", "À demain"])
        self.assertEqual(decouper("  \n "), [])
        self.assertEqual(decouper("M. Dupont est là."), ["M. Dupont est là."])


if __name__ == "__main__":
    unittest.main()
