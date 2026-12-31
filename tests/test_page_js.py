import json
import re
import unittest
from pathlib import Path

from tests.navigateur import EDGE, verifier_index, verifier_page

RACINE = Path(__file__).resolve().parent.parent


def exemples():
    js = (RACINE / "app" / "exemples.js").read_text(encoding="utf-8")
    return json.loads(js[js.index("= [") + 2:js.rindex(";")])


class Exemples(unittest.TestCase):
    def test_absents_des_donnees(self):
        base = "".join(p.read_text(encoding="utf-8") for m in ("*.json", "*.jsonl")
                       for p in (RACINE / "donnees").rglob(m)
                       if "demo" not in p.parts)  # donnees/demo : journal des appels, jamais appris
        for e in exemples():
            for phrase in re.split(r"(?<=[.?!]) ", e["texte"])[1:]:
                self.assertNotIn(phrase, base)


@unittest.skipUnless(EDGE, "Edge absent")
class PageJS(unittest.TestCase):
    def test_page(self):
        verifier_index(self, "page-essais.js")

    def test_second_avis(self):
        verifier_index(self, "second-avis-essais.js")

    def test_modes(self):
        verifier_index(self, "modes-essais.js")

    def test_preferences(self):
        verifier_page(self, "preferences.html", "preferences-essais.js")

    def test_proposer(self):
        verifier_page(self, "proposer.html", "proposer-essais.js")
