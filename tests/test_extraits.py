import json
import re
import unittest
from html import unescape

from outils import extraire_base, extraire_regles
from outils.extraire_grille import RACINE
from outils.preparer_site import lire_js
from tests.navigateur import EDGE, verifier_page

APP = RACINE / "app"
NOTES = {"criteres": {"B3": 1}, "atouts": {}}


class Base(unittest.TestCase):
    def test_a_jour(self):
        for chemin, contenu in extraire_base.fichiers().items():
            self.assertEqual(chemin.read_text(encoding="utf-8"), contenu, chemin.name)

    def test_gele_invisible(self):
        base = lire_js(APP / "base.js")
        geles = {m["id"] for m in extraire_base.lignes(extraire_base.BASE) if m["split"] == "test"}
        self.assertEqual((len(base["messages"]), len(geles)), (540, 60))  # les chiffres donnés sur la page
        self.assertFalse(geles & {m["id"] for m in base["messages"]})
        self.assertNotIn('"split"', (APP / "base.js").read_text(encoding="utf-8"))

    def test_ecarts(self):
        p = {"a_relire": False, "annotations": {"a": NOTES, "b": {**NOTES, "criteres": {"B3": 2}}}}
        self.assertEqual(extraire_base.ecart(p), "gravite")
        self.assertEqual(extraire_base.ecart({**p, "a_relire": True}), "codes")
        self.assertEqual(extraire_base.ecart({**p, "annotations": {"a": NOTES, "b": NOTES}}), "")

    def test_relectures(self):
        m = {"id": 1, "split": "entrainement", "registre": "proche", "situation": "", "phrases": [
            {"texte": "a", "a_relire": False, "annotations": {"a": NOTES, "b": NOTES}, "consensus": {"criteres": {"B3": 1}, "atouts": {}}}]}
        r = {"version": "v1", "phrase": "1-1", "avis": "accord", "apres": {}, "remarque": "", "pseudonyme": "Zoé"}
        page, service = extraire_base.extraire([m], [r])
        self.assertEqual(page[0]["phrases"][0]["relectures"][0]["pseudonyme"], "Zoé")
        self.assertEqual(service["1-1"]["criteres"], {"B3": 1})  # l'annotation d'origine reste
        with self.assertRaises(ValueError):
            extraire_base.extraire([{**m, "split": "test"}], [r])


class Regles(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.html = (APP / "regles.html").read_text(encoding="utf-8")

    def test_a_jour(self):
        self.assertEqual(self.html, extraire_regles.page())

    def test_complet(self):
        self.assertEqual(len(re.findall(r'<details class="critere" id="[A-H]\d"', self.html)), 32)
        self.assertEqual(len(re.findall(r'<details class="critere" id="P\d"', self.html)), 7)
        self.assertEqual(len(re.findall(r'<li id="r\d+"', self.html)), 20)
        ids = re.findall(r'id="([^"]+)"', self.html)
        self.assertEqual(len(ids), len(set(ids)))
        self.assertLessEqual(set(re.findall(r'href="#([^"]+)"', self.html)), set(ids))

    def test_consignes_gardees(self):
        self.assertEqual(self.html.count("<h4>Ce qui en fait partie</h4>"), 39)
        with self.assertRaises(ValueError):
            extraire_regles.fiche("B3", "x", "- **Définition.** a\n- **Nouvelle rubrique.** b\n")

    def test_sans_notes_internes(self):
        texte = unescape(re.sub(r"<[^>]+>", "", self.html))
        for motif in (r"décisions? \d", r"\[[A-Z]{3}", r"\*\*", r"`", r"\.md\b", r"tip_", r"^\|"):
            self.assertIsNone(re.search(motif, texte, re.M), motif)

    def test_noms_des_atouts(self):
        noms = dict(re.findall(r'id="P\d"><summary><b>(P\d)</b> ([^<]+)<', self.html))
        js = (APP / "contribuer.js").read_text(encoding="utf-8")
        self.assertEqual(noms, dict(re.findall(r'(P\d): "([^"]+)"', js)))


@unittest.skipUnless(EDGE, "Edge absent")
class Contribuer(unittest.TestCase):
    def test_page(self):
        verifier_page(self, "contribuer.html", "contribuer-essais.js")


if __name__ == "__main__":
    unittest.main()
