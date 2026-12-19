import unittest
from collections import Counter

import re
from pathlib import Path

from outils.plan_generation import CIBLES, PHENOMENES, plan, plan_cible


class Plan(unittest.TestCase):
    def setUp(self):
        self.p = plan(300, graine=1)

    def test_taille_et_ids(self):
        self.assertEqual([s["id"] for s in self.p], list(range(1, 301)))

    def test_registres_equilibres(self):
        self.assertEqual(Counter(s["registre"] for s in self.p),
                         {"proche": 100, "professionnel": 100, "formel": 100})

    def test_cibles_selon_les_proportions(self):
        compte = Counter(s["cible"] for s in self.p)
        for cible, part in CIBLES.items():
            self.assertAlmostEqual(compte[cible], 300 * part, delta=3)

    def test_deterministe(self):
        self.assertEqual(plan(300, graine=1), self.p)
        self.assertNotEqual(plan(300, graine=2), self.p)

    def test_pas_de_doublon_exact(self):
        cles = Counter((s["relation"], s["theme"], s["cible"], s["longueur"]) for s in self.p)
        self.assertLessEqual(max(cles.values()), 3)



class PlanCible(unittest.TestCase):
    def setUp(self):
        self.p = plan_cible(100, graine=1, debut=301)
        self.cibles = [s for s in self.p if s["cible"] == "ciblé"]

    def test_ids(self):
        self.assertEqual(sorted(s["id"] for s in self.p), list(range(301, 601)))

    def test_repartition_ciblee(self):
        self.assertEqual(len(self.cibles), 200)
        self.assertEqual(len(PHENOMENES), 22)
        compte = Counter(s["phenomene_code"] for s in self.cibles)
        self.assertEqual(set(compte), set(PHENOMENES))
        self.assertTrue(all(c in (9, 10) for c in compte.values()), compte)

    def test_registres_par_critere(self):
        for code in PHENOMENES:
            r = Counter(s["registre"] for s in self.cibles if s["phenomene_code"] == code)
            vals = [r.get(x, 0) for x in ("proche", "professionnel", "formel")]
            self.assertLessEqual(max(vals) - min(vals), 1, code)

    def test_libres(self):
        libres = [s for s in self.p if s["cible"] != "ciblé"]
        self.assertEqual(len(libres), 100)
        self.assertTrue(all("phenomene" not in s and "phenomene_code" not in s for s in libres))
        compte = Counter(s["cible"] for s in libres)
        for cible, part in CIBLES.items():
            self.assertAlmostEqual(compte[cible], 100 * part, delta=3)

    def test_pas_de_code_dans_phenomene(self):
        interdit = re.compile(r"\b[A-IP]\d\b|pseudo|critère|taxonomie|gravité", re.I)
        for code, descriptions in PHENOMENES.items():
            self.assertGreaterEqual(len(descriptions), 3, code)
            for d in descriptions:
                self.assertIsNone(interdit.search(d), (code, d))

    def test_pas_de_formule_du_guide(self):
        """Ni mot des titres de fiches, ni citation du guide : sinon phrases de manuel."""
        guide = Path(__file__).resolve().parent.parent / "docs" / "taxonomie.md"
        texte = guide.read_text(encoding="utf-8").lower()
        citations = {c.strip(" .,!?…") for c in re.findall(r"« ([^»]{8,}?) »", texte)
                     if c.count(" ") >= 2}
        titres = ("insult", "mépris", "condescend", "sous-entendu", "sarcas", "ironi",
                  "témoin", "culpabilis", "ultimatum", "généralis", "menace", "reproche",
                  "impuissan", "grossi", "minimis")
        for code, descriptions in PHENOMENES.items():
            for d in descriptions:
                d = d.lower()
                for mot in titres:
                    self.assertNotIn(mot, d, (code, d))
                for c in citations:
                    self.assertNotIn(c, d, (code, d))

    def test_phenomene_present(self):
        for s in self.cibles:
            self.assertIn(s["phenomene"], PHENOMENES[s["phenomene_code"]])

    def test_deterministe(self):
        self.assertEqual(plan_cible(100, graine=1, debut=301), self.p)
        self.assertNotEqual(plan_cible(100, graine=2, debut=301), self.p)


if __name__ == "__main__":
    unittest.main()
