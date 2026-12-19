import json
import os
import tempfile
import unittest

from outils.copie_annotateurs import copie, main

MESSAGE = {"id": 301, "registre": "proche", "relation": "couple", "theme": "t", "cible": "ciblé",
           "longueur": "1 à 3 phrases", "phenomene": "d", "phenomene_code": "B5",
           "situation": "S", "phrases": ["a", "b"]}


class Copie(unittest.TestCase):
    def test_champs_caches(self):
        self.assertEqual(copie([MESSAGE]), [{"id": 301, "registre": "proche", "relation": "couple",
                                             "situation": "S", "phrases": ["a", "b"]}])

    def test_fichiers_par_tranche(self):
        with tempfile.TemporaryDirectory() as d:
            with open(os.path.join(d, "messages-301-400.json"), "w", encoding="utf-8") as f:
                json.dump([MESSAGE], f)
            main(d)
            with open(os.path.join(d, "a-annoter-301-400.json"), encoding="utf-8") as f:
                self.assertNotIn("phenomene_code", json.load(f)[0])


if __name__ == "__main__":
    unittest.main()
