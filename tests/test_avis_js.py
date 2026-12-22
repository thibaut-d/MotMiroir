import json
import unittest

from outils.preparer_site import APP, demande_de, lire_js
from serveur.consigne import contenu, systeme
from tests.navigateur import EDGE, verifier
from tests.test_consigne import CAS

DEMANDE = {"registre": "proche", "phrases": [
    {"n": 1, "texte": "Tu es « nul » !\tVraiment \\ \"nul\" 😀.", "signale": ["A1"]},
    {"n": 2, "texte": "À demain\u00a0?", "signale": []}]}


@unittest.skipUnless(EDGE, "Edge absent")
class AvisJS(unittest.TestCase):
    def test_avis(self):
        donnees = {"cas": CAS, "demande": DEMANDE, "systeme": systeme(), "contenu": contenu(DEMANDE),
                   "exemples": [demande_de(e["texte"], e["registre"]) for e in lire_js(APP / "exemples.js")]}
        verifier(self, "avis.html", {"attendu.js": "window.ATTENDU = " + json.dumps(donnees) + ";"})
