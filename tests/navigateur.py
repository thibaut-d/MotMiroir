"""Lance une page de test dans Edge sans interface et lit ce qu'elle écrit dans la console.

La page est copiée à côté des fichiers de app/. Elle appelle `finir(ecarts, total)`,
fourni par essais.js, qui écrit « TESTS OK n/n » ou « TESTS ECHEC n/m » et le détail.
"""
import re
import shutil
import subprocess
import tempfile
import time
from pathlib import Path

from tests.test_parite_js import APP, EDGE

PAGES = Path(__file__).resolve().parent / "navigateur"
RE_FIN = re.compile(r"TESTS (OK|ECHEC) (\d+)/(\d+)")


def lancer(page, fichiers=None, delai=60):
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
        d = Path(d)
        for f in APP.iterdir():
            if f.is_file():
                shutil.copy(f, d / f.name)
        shutil.copy(PAGES / "essais.js", d)
        shutil.copy(PAGES / page, d)
        for nom, texte in (fichiers or {}).items():
            (d / nom).write_text(texte, encoding="utf-8")
        profil = d / "profil"
        p = subprocess.Popen(
            [str(EDGE), "--headless", "--disable-gpu", "--no-first-run", "--enable-logging", "--log-level=0",
             "--remote-debugging-port=0", f"--user-data-dir={profil}", (d / page).as_uri()],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        try:
            journal, fin = profil / "chrome_debug.log", time.monotonic() + delai
            texte = ""
            while time.monotonic() < fin:
                if journal.exists():
                    texte = journal.read_text(encoding="utf-8", errors="replace")
                    if RE_FIN.search(texte):
                        time.sleep(0.3)
                        return journal.read_text(encoding="utf-8", errors="replace")
                time.sleep(0.2)
            return texte
        finally:
            subprocess.run(["taskkill", "/T", "/F", "/PID", str(p.pid)], capture_output=True)
            p.wait(timeout=10)


def verifier(cas, page, fichiers=None):
    journal = lancer(page, fichiers)
    m = RE_FIN.search(journal)
    cas.assertIsNotNone(m, journal[-3000:])
    cas.assertEqual(m.group(1), "OK", journal[m.start():m.start() + 5000])
    cas.assertGreater(int(m.group(3)), 0)
