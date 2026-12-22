"""Parité entre l'inférence Python et app/modele.js, vérifiée dans Edge sans interface."""
import re
import shutil
import subprocess
import tempfile
import time
import unittest
from pathlib import Path

from entrainement.parite import ecrire

RACINE = Path(__file__).resolve().parent.parent
APP = RACINE / "app"
EDGE = next((p for p in (
    Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"),
    Path(r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"),
) if p.exists()), None) or (shutil.which("msedge") and Path(shutil.which("msedge")))


def lancer_parite(version_js=None, version_modele=None):
    """Lance parite.html dans Edge sans interface et lit la ligne PARITE du journal.

    Sous Windows, Edge sans interface n'écrit pas le DOM sur la sortie standard :
    la page écrit son résultat dans la console, qu'Edge consigne dans
    chrome_debug.log. --dump-dom fait quitter Edge une fois la page chargée.
    """
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
        d = Path(d)
        for nom in ("lexiques.js", "modele.js", "modele-donnees.js", "parite.html"):
            shutil.copy(APP / nom, d / nom)
        ecrire(APP / "modele-donnees.js", d / "parite-attendu.js")
        if version_js is not None:
            js = d / "modele.js"
            texte = js.read_text(encoding="utf-8")
            js.write_text(re.sub(r"PRETRAITEMENT_VERSION = \d+", f"PRETRAITEMENT_VERSION = {version_js}", texte),
                          encoding="utf-8")
        if version_modele is not None:
            js = d / "modele-donnees.js"
            texte = js.read_text(encoding="utf-8")
            js.write_text(re.sub(r'"pretraitement":\d+', f'"pretraitement":{version_modele}', texte), encoding="utf-8")
        profil = d / "profil"
        subprocess.run(
            [str(EDGE), "--headless", "--disable-gpu", "--no-first-run",
             "--enable-logging", "--log-level=0", "--dump-dom",
             f"--user-data-dir={profil}", (d / "parite.html").as_uri()],
            capture_output=True, timeout=120)
        journal = profil / "chrome_debug.log"
        fin = time.monotonic() + 60
        while time.monotonic() < fin:
            if journal.exists():
                texte = journal.read_text(encoding="utf-8", errors="replace")
                if "PARITE " in texte:
                    time.sleep(1)
                    return journal.read_text(encoding="utf-8", errors="replace")
            time.sleep(0.5)
        return journal.read_text(encoding="utf-8", errors="replace") if journal.exists() else ""


@unittest.skipUnless(EDGE and (APP / "modele-donnees.js").exists(), "Edge ou modèle absent")
class PariteJS(unittest.TestCase):
    def test_parite(self):
        journal = lancer_parite()
        m = re.search(r"PARITE (OK|ECHEC) (\d+)/(\d+)", journal)
        self.assertIsNotNone(m, journal[-2000:])
        detail = journal[m.start():m.start() + 6000]
        self.assertEqual(m.group(1), "OK", detail)
        self.assertEqual(m.group(2), m.group(3))

    def test_version_differente_signalee(self):
        self.assertIn("PARITE ECHEC", lancer_parite(version_js=99))

    def test_modele_d_une_autre_version_signale(self):
        self.assertIn("PARITE ECHEC", lancer_parite(version_modele=1))

    def test_cas_du_pretraitement_couverts(self):
        from entrainement.parite import PHRASES
        from tests.test_citations import GARDEES, RETIREES
        from tests.test_pretraitement import CAS, EMOJIS
        self.assertLessEqual(set(CAS) | set(EMOJIS) | set(RETIREES) | set(GARDEES), {t for t, _ in PHRASES})


if __name__ == "__main__":
    unittest.main()
