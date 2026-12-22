import contextlib
import io
import os
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from outils import enregistrer_exemples as E
from outils import preparer_essai
from outils.preparer_site import APP, lire_js, verifier
from serveur.fournisseurs import Echec, Simule


class Faux(Simule):
    def __init__(self, libelle, cout=15_000, maximum=60_000, erreur=None):
        super().__init__()
        self.libelle, self.cout, self.maximum, self.erreur, self.appels = libelle, cout, maximum, erreur, 0

    def cout_max(self, demande):
        return self.maximum

    def appeler(self, demande):
        self.appels += 1
        if self.erreur:
            raise self.erreur
        return super().appeler(demande)[0], self.cout


class Enregistrement(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.app, self.journal = Path(d.name) / "app", Path(d.name) / "j" / "appels.json"
        self.app.mkdir()
        for nom in ("exemples.js", "mesures.js"):
            shutil.copy(APP / nom, self.app)
        E.ecrire_js(self.app / "exemples.js", [{**e, "avis": None} for e in lire_js(APP / "exemples.js")])

    def lancer(self, commande, *fournisseurs):
        with contextlib.redirect_stdout(io.StringIO()):
            return commande(list(fournisseurs), self.app, self.journal)

    def test_parcours_complet(self):
        a, b = Faux("A"), Faux("B", cout=90_000, maximum=90_000)
        self.lancer(E.essais, a, b)
        self.assertEqual((a.appels, b.appels), (8, 2))
        m = lire_js(self.app / "mesures.js")
        self.assertEqual((m["cout_moyen"], m["appels"]), (0.015, 8))  # le secours ne fausse pas la moyenne
        self.lancer(E.exemples, a, b)
        self.assertEqual((a.appels, b.appels), (13, 2))
        self.assertEqual(verifier(lire_js(self.app / "exemples.js"), m), [])
        self.assertTrue((self.app / "exemples.js").read_text(encoding="utf-8").startswith("// Exemples écrits"))
        self.lancer(E.essais, a, b)
        self.lancer(E.exemples, a, b)
        self.assertEqual((a.appels, b.appels), (13, 2))  # rien n'est relancé

    def test_plafond(self):
        a, b = Faux("A", cout=300_000, maximum=350_000), Faux("B")
        with self.assertRaises(E.PlafondAtteint):
            self.lancer(E.essais, a, b)
        self.assertEqual(a.appels, 3)
        with self.assertRaises(E.PlafondAtteint):
            self.lancer(E.exemples, a, b)
        self.assertEqual(a.appels, 3)
        self.assertLessEqual(sum(x["cout"] for x in E.lire_journal(self.journal)), E.PLAFOND)

    def test_cout_inconnu_compte_au_maximum_et_secours(self):
        a, b = Faux("A", erreur=Echec(None, "délai")), Faux("B")
        journal = self.lancer(E.exemples, a, b)
        self.assertEqual((a.appels, b.appels), (5, 5))
        self.assertEqual(sum(x["cout"] for x in journal), 5 * 60_000 + 5 * 15_000)
        self.assertEqual({e["avis"]["modele"] for e in lire_js(self.app / "exemples.js")}, {"B"})

    def test_erreur_imprevue_sans_message(self):
        self.lancer(E.exemples, Faux("A", erreur=RuntimeError("cle-secrete-123")), Faux("B"))
        self.assertNotIn("cle-secrete-123", self.journal.read_text(encoding="utf-8"))

    def test_cles(self):
        env = self.app / ".env"
        env.write_text("ANTHROPIC_API_KEY=\nAUTRE=x\n", encoding="utf-8")
        with mock.patch.dict(os.environ, {}, clear=True):
            with self.assertRaises(SystemExit):
                E.charger_cles(env)
            env.write_text('# note\nANTHROPIC_API_KEY=\nOPENAI_API_KEY="abc"\nAUTRE=x\n', encoding="utf-8-sig")
            self.assertEqual(E.charger_cles(env), ["OPENAI_API_KEY"])
            self.assertEqual(dict(os.environ), {"OPENAI_API_KEY": "abc"})

    def test_un_seul_fournisseur_puis_un_second(self):
        b = Faux("B")
        self.lancer(E.essais, b)
        self.assertEqual((b.appels, lire_js(self.app / "mesures.js")["appels"]), (10, 10))
        a = Faux("A", cout=20_000)
        self.lancer(E.essais, a, b)
        self.assertEqual((a.appels, b.appels), (8, 10))
        self.assertEqual(lire_js(self.app / "mesures.js")["cout_moyen"], 0.02)


class VersionEssai(unittest.TestCase):
    def test_dossier(self):
        with tempfile.TemporaryDirectory() as d:
            dist = preparer_essai.preparer(Path(d) / "essai")
            html = (dist / "index.html").read_text(encoding="utf-8")
            self.assertLess(html.index("essai.js"), html.index("second-avis.js"))
            self.assertIn("Version d'essai privée", html)
            self.assertNotIn("contact.html", html)
            self.assertFalse((dist / "contact.html").exists())


if __name__ == "__main__":
    unittest.main()
