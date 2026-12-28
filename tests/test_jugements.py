import unittest
from collections import Counter

from outils import compliments as co
from outils import jugements as ju
from outils import reference as rf


class Jugements(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cases = {jeu: ju.tirer(jeu, rf.sous_cas()) for jeu in ju.JEUX}

    def test_cases_enregistrees_et_quantites(self):
        for k, (jeu, cases) in enumerate(self.cases.items()):
            self.assertEqual(cases, rf._jsonl(ju.JEUX[jeu][0] / "cases.jsonl"))
            attendu = {n: q[k] for d in (ju.PROBLEMES, ju.ANODINES) for n, q in d.items()}
            self.assertEqual(Counter(c["critere"] or c["forme"] for c in cases), attendu)
            self.assertEqual([c["id"] for c in cases], list(range(1, len(cases) + 1)))

    def test_qualites_neuves(self):
        deja = {a for liste in co.APPUIS.values() for a in liste}
        a, b = (ju.APPUIS[j] for j in ("apprentissage", "controle"))
        self.assertFalse(deja & {*a, *b})
        self.assertFalse(set(a) & set(b))
        self.assertEqual(len({*a, *b}), len(a) + len(b))

    def test_registre_et_longueur_ne_trahissent_pas_le_groupe(self):
        for cases in self.cases.values():
            for cle, valeurs in (("registre", ju.DOMAINES), ("longueur", ju.LONGUEURS)):
                for v in set(valeurs):
                    parts = [sum(c[cle] == v for c in cases if c["groupe"] == g) / sum(c["groupe"] == g for c in cases) for g in ("voisine", "probleme")]
                    self.assertAlmostEqual(*parts, delta=0.02)
            for c in cases:
                self.assertIn(c["domaine"], ju.DOMAINES[c["registre"]])

    def test_double_confirmation_du_controle(self):
        base = {"id": 1, "texte": "Exemple.", "rejets": []}
        a = [{**base, "criteres": {"B3": 2}}, {**base, "criteres": {}}]
        b = [{**base, "criteres": {"B3": 1, "A1": 1}}, {**base, "criteres": {}, "rejets": ["désaccord"]}]
        r = ju.confirmer(a, b)
        self.assertEqual((r[0]["criteres"], r[0]["rejets"], r[1]["rejets"]), ({"B3": 2, "A1": 1}, [], ["désaccord"]))


if __name__ == "__main__":
    unittest.main()
