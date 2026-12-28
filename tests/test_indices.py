import unittest

from entrainement import indices
from entrainement.pretraitement import traits, traits_v2


class Radical(unittest.TestCase):
    def test_formes_reunies(self):
        for formes in (("arrives", "arriver", "arrivait", "arrivez"), ("reproche", "reproches", "reprocher"),
                       ("suis", "es", "sont"), ("menteur", "menteurs"), ("egoiste", "egoistes")):
            self.assertEqual(len({indices.radical(f) for f in formes}), 1, formes)

    def test_pour_reste_a_part(self):
        self.assertNotIn(indices.radical("pour"), {indices.radical(m) for m in ("pourri", "pourrir", "pourraient", "pourrions")})

    def test_mots_laisses(self):
        for mot in ("n'", "<prenom>", "tu", "pas"):
            self.assertEqual(indices.radical(mot), mot)


class Choix(unittest.TestCase):
    def test_identique_aux_deux_versions(self):
        t = "Tu n'écoutes JAMAIS rien !! 😡"
        self.assertEqual(sorted(indices.choisir("mbc")(t, "proche")), traits_v2(t, "proche"))
        self.assertEqual(sorted(indices.choisir("mspw")(t, "proche")), traits(t, "proche"))

    def test_triples_et_gardes(self):
        t = indices.choisir("mbw", {"b": {"b:tu_es"}})("tu es en retard", "proche")
        self.assertEqual({x for x in t if x[0] in "bw"}, {"b:tu_es", "w:tu_es_en", "w:es_en_retard"})

    def test_utilite_tient_compte_de_la_frequence(self):
        donnees = [{"texte": "a b", "registre": "proche"}] * 5 + [{"texte": "a c", "registre": "proche"}, {"texte": "d", "registre": "proche"}] * 2
        modele = {"traits": {"m:b": 0, "m:c": 1}, "tetes": {"rouge": {"poids": [[0, 1.0], [1, 1.0]]}}}
        u = indices.utilites(modele, donnees, indices.choisir("m"))
        self.assertGreater(u["m:b"], u["m:c"])
        self.assertEqual(indices.meilleurs(u, "m", 1), {"m:b"})

    def test_faute_de_frappe(self):
        for i in range(20):
            f = indices.fauter("tu exageres vraiment", i)
            self.assertLessEqual(abs(len(f) - 20), 1)
            self.assertEqual(f, indices.fauter("tu exageres vraiment", i))
        self.assertEqual(indices.fauter("tu es là", 1), "tu es là")

    def test_phrases_mises_de_cote_par_blocs(self):
        self.assertTrue(all(indices.tenue(f"diverse-{i}", 0) for i in range(1, 11)))
        self.assertTrue(indices.tenue("longue-11", 1))
        self.assertFalse(indices.tenue("ajout-1", 0))


class SansDestinataire(unittest.TestCase):
    def test_vue_avec_et_sans_a_poids_egal(self):
        donnees = [{"texte": "tu exageres", "registre": "proche", "poids": 0.8}, {"texte": "tu dors", "registre": "non_precise", "poids": 0.5}]
        doubles, permis = indices.sans_destinataire(donnees)
        self.assertEqual([(e["registre"], e["poids"]) for e in doubles], [("proche", 0.4), ("non_precise", 0.4), ("non_precise", 0.5)])
        self.assertEqual(permis["m"], {"m:tu"})  # « exageres », vu dans une seule phrase, reste écarté
        self.assertNotIn("r:non_precise", indices.choisir("mspw", permis)("tu dors", "non_precise"))


class Quantites(unittest.TestCase):
    def test_la_moins_chargee_a_moins_de_0_3_point(self):
        self.assertEqual(indices.moins_chargee({"a": 139.0, "b": 139.8, "c": 140.0}), "b")
        self.assertEqual(indices.moins_chargee({"a": 139.0, "b": 139.7, "c": 140.0}), "c")

    def test_lot_familier_mis_de_cote_et_non_dans_les_autres_variantes(self):
        self.assertTrue(indices.tenue("familiere-1500", 4))
        self.assertEqual(len(indices.QUANTITES), 4)


if __name__ == "__main__":
    unittest.main()
