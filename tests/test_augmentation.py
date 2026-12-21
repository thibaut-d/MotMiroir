import random
import re
import unittest

from entrainement.augmentation import PROTEGES, SYNONYMES, augmenter, variantes_regles
from entrainement.donnees import cibles
from entrainement.pretraitement import mots, traits


def _ex(texte, criteres, split="entrainement"):
    return {"texte": texte, "registre": "proche", "split": split, "message": 1, "index": 0,
            "cible": "net", "criteres": criteres, "atouts": {}}


class Augmentation(unittest.TestCase):
    def test_etiquettes_conservees(self):
        ex = _ex("Karim, tu es encore arrivé en retard à la réunion.", {"B3": 2})
        variantes = augmenter(ex, random.Random(1), 4)
        self.assertEqual(len(variantes), 4)
        for v in variantes:
            self.assertEqual(cibles(v), cibles(ex))
            self.assertTrue(v["augmente"])
            self.assertEqual(v["registre"], "proche")
        self.assertTrue(any(v["texte"] != ex["texte"] for v in variantes))

    def test_traits_modifies(self):
        """Chaque variante change au moins un trait : sinon elle n'apprend rien."""
        ex = _ex("Tu es encore arrivé en retard à la réunion de lundi.", {"B3": 2})
        origine = traits(ex["texte"], "proche")
        for v in augmenter(ex, random.Random(5), 20):
            self.assertNotEqual(traits(v["texte"], "proche"), origine, v["texte"])

    def test_deterministe(self):
        ex = _ex("Élodie, tu es encore arrivée en retard à la réunion.", {"B3": 2})
        a = [v["texte"] for v in augmenter(ex, random.Random(7), 3)]
        b = [v["texte"] for v in augmenter(ex, random.Random(7), 3)]
        self.assertEqual(a, b)

    def test_h1_intact(self):
        ex = _ex("Tu ne m'ÉCOUTES JAMAIS !!!", {"H1": 2})
        for v in augmenter(ex, random.Random(3), 10):
            lettres = [c for c in v["texte"] if c.isalpha()]
            self.assertTrue(all(c.isupper() for c in lettres if c in "ÉCOUTESJAMAIS"))
            self.assertTrue(v["texte"].endswith("!!!"))
            self.assertIn("ÉCOUTES", v["texte"])

    def test_h1_ponctuation_et_etirement_conserves(self):
        for texte, trait in (("Tu as encore oublié le pain ce soir!!!", "t:!!"),
                             ("Nooon mais tu te moques de moi là franchement", "t:etire")):
            ex = _ex(texte, {"H1": 1})
            for v in augmenter(ex, random.Random(11), 40):
                self.assertIn(trait, traits(v["texte"], "proche"), v["texte"])

    def test_faute_ne_cree_pas_d_etirement(self):
        ex = _ex("Vous aviez annoncé une livraison lundi et rien n'est arrivé", {"B1": 1})
        for g in range(30):
            for v in augmenter(ex, random.Random(g), 5):
                self.assertNotIn("t:etire", traits(v["texte"], "proche"), v["texte"])

    def test_mots_proteges_intacts(self):
        ex = _ex("Tu es toujours en retard, je me sens ignoré et tu le fais exprès.", {"B3": 2, "B5": 1})
        for g in range(50):
            for v in augmenter(ex, random.Random(g), 3):
                for x in ("Tu es", "toujours", "je me sens", "exprès"):
                    self.assertIn(x, v["texte"])

    def test_synonyme_ajoute_un_mot(self):
        ex = _ex("La réunion de lundi est reportée à la semaine prochaine.", {"B3": 1})
        textes = [v["texte"] for g in range(50) for v in augmenter(ex, random.Random(g), 1)]
        self.assertTrue(any(s in t for t in textes for s in SYNONYMES["réunion"]))

    def test_synonyme_garde_la_capitale(self):
        ex = _ex("Bonjour, tu es là ?", {})
        textes = " ".join(v["texte"] for g in range(40) for v in augmenter(ex, random.Random(g), 1))
        self.assertIn("Bonsoir,", textes)

    def test_synonymes_coherents(self):
        """Ni mot protégé, ni élision cassée : même type d'initiale que le mot remplacé."""
        voyelle = lambda m: mots(m)[0][0] in "aeiouy"
        proteges = {m for suite in PROTEGES for m in suite.split()}
        self.assertGreater(len(SYNONYMES), 150)
        for mot, autres in SYNONYMES.items():
            self.assertNotIn(mot, autres)
            for x in [mot, *autres]:
                self.assertFalse(set(re.findall(r"\w+", x)) & proteges, x)
                self.assertEqual(voyelle(x), voyelle(mot), (mot, x))

    def test_volume(self):
        exs = [{**_ex(f"La réunion numéro {i} commence bientôt, prévenez le groupe.", {}), "message": i}
               for i in range(10)]
        v = variantes_regles(exs, {(2, 0), (5, 0), (99, 0)}, random.Random(1))
        self.assertEqual(len(v), 16)
        self.assertEqual(sum(x["message"] == 2 for x in v), 4)

    def test_hors_entrainement_refuse(self):
        with self.assertRaises(ValueError):
            augmenter(_ex("Bonjour.", {}, split="validation"), random.Random(1), 1)


if __name__ == "__main__":
    unittest.main()
