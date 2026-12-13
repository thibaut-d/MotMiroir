import json
import unittest
from outils.audit_corpus import audit, DEMO


class TestAudit(unittest.TestCase):
    def test_groupes(self):
        r = audit(DEMO)
        self.assertEqual(r["lignes"], 4)
        self.assertEqual(r["fr_non_vides"], 3)
        self.assertEqual(r["fr_distinctes"], 2)
        self.assertEqual(r["occurrences_fr_en_double"], 1)
        self.assertEqual(r["groupes_notes_divergentes"], 1)
        self.assertNotIn("jamais", json.dumps(r))

    def test_exemples_contrastifs(self):
        cas = json.loads(DEMO.with_name("cas-fr.json").read_text(encoding="utf-8"))
        self.assertEqual({c["intervenir"] for c in cas}, {True, False})
        self.assertTrue(all(c["texte"] and c["motif"] for c in cas))
