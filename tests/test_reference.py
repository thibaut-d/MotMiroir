import unittest
from collections import Counter

from outils.reference import DOMAINES, ZONES, completer, reunir, sous_cas, tirer, trancher


class Reference(unittest.TestCase):
    def test_cases_equilibrees(self):
        cas = sous_cas()
        self.assertEqual(len(cas), 32)
        cases = tirer(cas, [f"m{i}" for i in range(21000)])
        self.assertEqual(len(cases), 2560)
        self.assertEqual(set(Counter(c["critere"] for c in cases if c["groupe"] == "probleme").values()), {40})
        for code, liste in cas.items():
            n = Counter(c["sous_cas"] for c in cases if c["groupe"] == "probleme" and c["critere"] == code)
            self.assertEqual(len(n), len(set(liste)))
            self.assertLessEqual(max(n.values()) - min(n.values()), 1)
            r = Counter(c["registre"] for c in cases if c["groupe"] == "probleme" and c["critere"] == code)
            self.assertLessEqual(max(r.values()) - min(r.values()), 1)
        self.assertTrue(all(c["domaine"] in DOMAINES[c["registre"]] for c in cases))
        mots = [m for c in cases for m in c["mots"]]
        self.assertEqual(len(mots), len(set(mots)))
        self.assertEqual(cases, tirer(cas, [f"m{i}" for i in range(21000)]))

    def test_complement(self):
        mots = [f"m{i}" for i in range(23000)]
        deja = tirer(sous_cas(), mots)
        c = completer(sous_cas(), mots, deja)
        self.assertEqual(Counter(x["groupe"] for x in c), {"probleme": 96, "voisine": 48, "ordinaire": 48})
        self.assertEqual(set(Counter(x["critere"] for x in c if x["groupe"] == "probleme").values()), {3})
        self.assertEqual((c[0]["id"], len({x["id"] for x in c})), (2561, 192))
        n = Counter(x["domaine"] for x in c)
        self.assertEqual(set(n), set(ZONES))
        self.assertLessEqual(max(n.values()) - min(n.values()), 1)
        self.assertFalse({m for x in c for m in x["mots"]} & {m for x in deja for m in x["mots"]})

    def test_trancher(self):
        p = [{"id": i, "groupe": g, "critere": c, "rejets": []} for i, g, c in
             ((1, "probleme", "B3"), (2, "voisine", "B3"), (3, "probleme", "G1"), (4, "probleme", "C1"), (5, "voisine", "A1"), (6, "probleme", "D1"))]
        a = [{"id": i, "criteres": c} for i, c in ((1, {"B3": 1}), (2, {}), (3, {"G1": 2}), (4, {"C1": 1}), (5, {"C1": 1, "A1": 1}), (6, {"B1": 1}))]
        b = [{"id": i, "criteres": c} for i, c in ((1, {"C1": 1}), (2, {}), (3, {"G2": 1}), (4, {}), (5, {"C1": 2}), (6, {"B1": 1}))]
        r = trancher(p, a, b)
        self.assertEqual([x["statut"] for x in r], ["probleme", "anodine", "effacee", None, "probleme", "probleme"])
        self.assertEqual([x["criteres"] for x in r], [["B3"], [], ["G1"], ["C1"], ["C1"], ["B1"]])
        self.assertEqual(r[3]["rejets"], ["désaccord"])
        with self.assertRaises(ValueError):
            trancher(p, a[1:], b)

    def test_reunir(self):
        cases = [{"id": 1}, {"id": 2}, {"id": 3}]
        textes = [{"id": 1, "texte": "le chat dort sur le tapis"}, {"id": 2, "texte": "Le chat dort sur le tapis."}, {"id": 3, "texte": "il pleut des cordes"}]
        r = reunir(cases, textes, [{"il", "pleut", "des", "cordes"}])
        self.assertEqual([x["rejets"] for x in r], [[], ["proche d'une autre"], ["proche d'une phrase connue"]])
        with self.assertRaises(ValueError):
            reunir(cases, textes[:2], [])


if __name__ == "__main__":
    unittest.main()
