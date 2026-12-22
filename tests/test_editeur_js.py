import unittest

from tests.navigateur import EDGE, verifier


@unittest.skipUnless(EDGE, "Edge absent")
class EditeurJS(unittest.TestCase):
    def test_editeur(self):
        verifier(self, "editeur.html")
