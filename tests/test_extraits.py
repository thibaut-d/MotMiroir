import json
import re
import unittest
from html import unescape

from outils import extraire_base, extraire_cours, extraire_regles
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


class Cours(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.html = (APP / "cours.html").read_text(encoding="utf-8")

    def test_a_jour(self):
        self.assertEqual(self.html, extraire_cours.page(), "relancer python -m outils.extraire_cours")

    def test_code_explique_inchange(self):
        relu = json.loads(extraire_cours.EMPREINTES.read_text(encoding="utf-8"))
        self.assertEqual(relu, extraire_cours.empreintes(),
                         "le code, le modèle ou ses mesures ont changé : relire outils/cours-gabarit.html, le corriger, puis lancer python -m outils.extraire_cours --relu")

    def test_nouveau_modele_vieilles_mesures(self):
        avant = {"modele": "a", "validation croisée": "b", "contrôle": "c"}
        extraire_cours.verifier_mesures(avant, avant)
        extraire_cours.verifier_mesures(avant, {"modele": "x", "validation croisée": "y", "contrôle": "z"})
        with self.assertRaisesRegex(ValueError, "contrôle"):
            extraire_cours.verifier_mesures(avant, {"modele": "x", "validation croisée": "y", "contrôle": "c"})

    def test_recit_devenu_faux(self):
        with self.assertRaisesRegex(ValueError, "un fait périmé"):
            extraire_cours.verifier({"un fait vrai": True, "un fait périmé": False})

    def test_structure(self):
        ids = re.findall(r'\bid="([^"]+)"', self.html)
        self.assertEqual(len(ids), len(set(ids)))
        self.assertLessEqual(set(re.findall(r'href="#([^"]+)"', self.html)), set(ids))
        self.assertNotIn("{{", self.html)
        self.assertNotIn("style=", self.html)  # la politique de sécurité du site l'interdit
        self.assertEqual(self.html.count("<svg viewBox=\"-2 0 364"), 8)
        self.assertEqual(self.html.count("<summary>Solution"), 5)

    def test_l_essentiel_cite_les_memes_mesures(self):
        texte = unescape((APP / "index.html").read_text(encoding="utf-8"))
        v = extraire_cours.valeurs()
        rappel, alertes, calmes = (v[k].split("\u00a0")[0] for k in ("rappel", "a_tort", "alertes"))
        self.assertIn(f"{rappel} phrases à problème repérées sur 100", texte)
        self.assertIn(f"{alertes} phrases sans problème colorées à tort sur 100", texte)
        self.assertIn(f"Dans un message sans aucun problème, il se trompe moins : {calmes} phrases sur 100.", texte)
        self.assertIn(f'data-nombre="{rappel}"', texte)
        self.assertIn(f'data-nombre="{alertes}"', texte)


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
