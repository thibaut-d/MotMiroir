import unittest

from outils.augmentation_llm import verifier_paire


class VerifierPaire(unittest.TestCase):
    def test_paire_minimale_acceptee(self):
        self.assertEqual(verifier_paire("Tu es complètement égoïste.", "Tu es complètement épuisé.", "Tu es"), [])

    def test_reecriture_refusee(self):
        motifs = verifier_paire("J'exige une réparation immédiate.",
                                "Pourriez-vous programmer une réparation dès que possible ?", "")
        self.assertTrue(any("trop de mots" in m for m in motifs))

    def test_ajout_final_refuse(self):
        self.assertIn("simple ajout en fin de phrase",
                      verifier_paire("Nous attendons toujours la commande passée début mars.",
                                     "Nous attendons toujours la commande passée début mars, comme toujours.",
                                     "toujours"))

    def test_mot_piege_perdu_et_phrase_inchangee(self):
        self.assertIn("mot piège perdu", verifier_paire("Tu es toujours en retard.", "Tu es souvent en retard.", "toujours"))
        self.assertIn("inchangée", verifier_paire("Tu es là.", "tu es là", ""))


if __name__ == "__main__":
    unittest.main()
