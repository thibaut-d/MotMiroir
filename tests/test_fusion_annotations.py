import unittest

from outils.fusion_annotations import fusionner, repartir, statistiques

MESSAGES = [
    {"id": 1, "registre": "proche", "relation": "couple", "theme": "t", "cible": "net",
     "situation": "S", "phrases": ["Tu es toujours en retard.", "On se voit à 20 h ?"]},
    {"id": 2, "registre": "formel", "relation": "administration", "theme": "t",
     "cible": "sans problème", "situation": "S", "phrases": ["Je maintiens ma demande."]},
]


def ann(id_, phrases, indicateurs=()):
    return {"id": id_, "indicateurs": [{"code": c, "gravite": g} for c, g in indicateurs],
            "incertain": [], "phrases": [
                {"phrase": "", "criteres": [{"code": c, "gravite": g} for c, g in cr.items()],
                 "atouts": [{"code": c, "gravite": g} for c, g in at.items()],
                 "incertain": [], "propos_rapporte": False, "commentaire": ""}
                for cr, at in phrases]}


A = [ann(1, [({"B3": 2, "C1": 1}, {}), ({}, {"P4": 2})], [("I1", 1)]), ann(2, [({}, {})])]
B = [ann(1, [({"B3": 1}, {}), ({}, {"P4": 3})]), ann(2, [({}, {})])]


class Fusion(unittest.TestCase):
    def setUp(self):
        self.base = fusionner(MESSAGES, {"opus": A, "sonnet": B})

    def test_consensus_intersection_gravite_min(self):
        p = self.base[0]["phrases"][0]
        self.assertEqual(p["consensus"]["criteres"], {"B3": 1})
        self.assertFalse(p["accord"])
        self.assertTrue(p["a_relire"])

    def test_atouts_et_accord(self):
        p = self.base[0]["phrases"][1]
        self.assertEqual(p["consensus"]["atouts"], {"P4": 2})
        self.assertTrue(p["accord"])
        self.assertFalse(p["a_relire"])

    def test_annotations_conservees(self):
        p = self.base[0]["phrases"][0]
        self.assertEqual(p["annotations"]["opus"]["criteres"], {"B3": 2, "C1": 1})
        self.assertEqual(p["texte"], "Tu es toujours en retard.")

    def test_indicateurs_consensus(self):
        self.assertEqual(self.base[0]["indicateurs"]["consensus"], {})
        self.assertEqual(self.base[0]["indicateurs"]["opus"], {"I1": 1})

    def test_provenance_recopiee(self):
        self.assertEqual(self.base[1]["cible"], "sans problème")

    def test_nombre_de_phrases_incoherent_refuse(self):
        with self.assertRaises(ValueError):
            fusionner(MESSAGES, {"opus": A, "sonnet": [B[0], ann(2, [({}, {}), ({}, {})])]})

    def test_statistiques(self):
        s = statistiques(self.base)
        self.assertEqual(s["phrases"], 3)
        self.assertEqual(s["accord_exact"], 2)
        self.assertEqual(s["accord_rouge"], 3)


class Repartition(unittest.TestCase):
    def test_proportions_et_stabilite(self):
        ids = list(range(1, 301))
        r = repartir(ids, graine=7)
        self.assertEqual(sorted(r), ids)
        compte = {k: sum(v == k for v in r.values()) for k in ("entrainement", "validation", "test")}
        self.assertEqual(compte, {"entrainement": 240, "validation": 30, "test": 30})
        self.assertEqual(repartir(ids, graine=7), r)


if __name__ == "__main__":
    unittest.main()
