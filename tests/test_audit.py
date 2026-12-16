import json
import unittest
from outils.audit_corpus import audit, normaliser, DEMO

NORMALISATION = DEMO.with_name("exemple-normalisation.csv")


class TestAudit(unittest.TestCase):
    def test_groupes(self):
        r = audit(DEMO)
        self.assertEqual(r["lignes"], 4)
        self.assertEqual(r["fr_non_vides"], 3)
        self.assertEqual(r["fr_distinctes"], 2)
        self.assertEqual(r["occurrences_fr_en_double"], 1)
        self.assertEqual(r["groupes_notes_divergentes"], 1)
        self.assertNotIn("jamais", json.dumps(r))
        self.assertNotIn("groupes_sur_plusieurs_folds", r["normalise"])

    def test_normaliser(self):
        self.assertEqual(normaliser("  Je m’en  FICHE… "), "je m'en fiche")
        self.assertEqual(normaliser("Tu viens ?"), "tu viens")

    def test_normalisation_et_folds(self):
        r = audit(NORMALISATION)
        self.assertEqual(r["fr_distinctes"], 5)
        self.assertEqual(r["groupes_notes_divergentes"], 0)
        n = r["normalise"]
        self.assertEqual(n["fr_distinctes"], 3)
        self.assertEqual(n["groupes_doublons"], 2)
        self.assertEqual(n["groupes_notes_divergentes"], 1)
        self.assertEqual(n["groupes_ecart_2_ou_plus"], 1)
        self.assertEqual(n["groupes_sur_plusieurs_folds"], 1)
        self.assertNotIn("fiche", json.dumps(r))

    def test_exemples_contrastifs(self):
        cas = json.loads(DEMO.with_name("cas-fr.json").read_text(encoding="utf-8"))
        self.assertEqual({c["intervenir"] for c in cas}, {True, False})
        self.assertTrue(all(c["texte"] and c["motif"] for c in cas))
