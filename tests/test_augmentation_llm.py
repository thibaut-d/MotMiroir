import unittest

from outils.augmentation_llm import retenir, verifier_paire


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


class Retenir(unittest.TestCase):
    def _lignes(self, anodine=(), probleme=("B3",), commentaire="", base="Rien à voir du tout ici."):
        textes = {"anodine": "Tu gardes toujours les clés du garage.", "probleme": "Tu perds toujours les clés du garage."}
        cle = [{"id": i, "paire": 1, "moitie": h, "code": "B3", "mot_piege": "toujours", "registre": "proche",
                "texte": t} for i, (h, t) in enumerate(textes.items())]
        codes = {"anodine": anodine, "probleme": probleme}
        notes = [{"id": x["id"], "phrases": [{"phrase": x["texte"], "atouts": [], "incertain": [],
                  "criteres": [{"code": c, "gravite": 1} for c in codes[x["moitie"]]],
                  "commentaire": commentaire}]} for x in cle]
        return retenir([{"phrases": [{"texte": base}]}], cle, notes)

    def test_bonne_paire(self):
        lignes = self._lignes(probleme=("B3", "C1"))
        self.assertEqual([l["rejets"] for l in lignes], [[], []])
        self.assertEqual(lignes[1]["consensus"]["criteres"], {"B3": 1, "C1": 1})

    def test_rejets(self):
        for attendu, champs in (("critère dans la phrase anodine", {"anodine": ("F1",)}),
                                ("critère visé absent", {"probleme": ("C1",)}),
                                ("peu naturelle", {"commentaire": "Peu naturelle"}),
                                ("voisine de la base", {"base": "Tu perds toujours les clés du garage !"})):
            with self.subTest(attendu):
                self.assertEqual([l["rejets"] for l in self._lignes(**champs)], [[attendu]] * 2)


if __name__ == "__main__":
    unittest.main()
