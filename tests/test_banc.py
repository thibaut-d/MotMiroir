"""Le banc commun est à jour, et la page Préférences montre ses chiffres."""
import json
import re
import unittest

from entrainement.banc import PAGE, RACINE, REGLAGE, SORTIE, page, sources
from outils.preparer_site import lire_js

BANC = json.loads(SORTIE.read_text(encoding="utf-8"))


class Banc(unittest.TestCase):
    def test_fait_avec_les_modeles_actuels(self):
        self.assertEqual(BANC["sources"], sources(), "un modèle a changé : relancer python -m entrainement.banc mesurer")

    def test_page_a_jour(self):
        self.assertEqual(PAGE.read_text(encoding="utf-8"), page(BANC))

    def test_memes_modes_partout(self):
        modes = re.findall(r'\{ id: "([\w-]+)"', (RACINE / "app/modes.js").read_text(encoding="utf-8"))
        self.assertGreaterEqual(len(modes), 3)
        self.assertEqual(modes, list(BANC["qualite"]))
        self.assertEqual(set(modes), set(BANC["vitesse"]["modes"]))

    def test_reglage_complet(self):
        r = lire_js(REGLAGE)
        self.assertEqual(set(r["melange"]), {"part", "seuil", "seuil_non_precise"})
        self.assertEqual(set(r["seule"]), {"seule", "seuil", "seuil_non_precise", "raisons"})

    def test_chiffres_ecrits_dans_les_pages(self):
        c = BANC["qualite"]["deux-vitesses"]["contrôle 9"]
        s = BANC["qualite"]["rapide"]["contrôle 9"]
        texte = (RACINE / "app/preferences.html").read_text(encoding="utf-8").replace("&nbsp;", " ")
        self.assertIn(f"{c['innocent']['total'] + c['desagreable']['total']} messages courts", texte)
        methode = (RACINE / "app/methode.html").read_text(encoding="utf-8").replace("\u00a0", " ")
        part = lambda x: f"{round(100 * x['colorees'] / x['total'])} %"
        self.assertIn(f"sans problème colorés à tort, de {part(s['innocent'])} à {part(c['innocent'])} ; désagréables repérés, {part(c['desagreable'])} dans les deux cas", methode)
        self.assertEqual(part(s["desagreable"]), part(c["desagreable"]))


if __name__ == "__main__":
    unittest.main()
