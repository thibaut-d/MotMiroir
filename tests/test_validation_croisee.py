import unittest

try:
    from entrainement.validation_croisee import donnees_du_pli, plis, rares_f1
    SKLEARN = True
except ModuleNotFoundError as e:
    if e.name not in ("sklearn", "scipy", "numpy"):
        raise
    SKLEARN = False


def _ex(message, index=0, split="entrainement"):
    return {"texte": f"Tu oublies toujours la réunion numéro {message}.", "registre": "proche",
            "split": split, "message": message, "index": index, "cible": "net",
            "criteres": {"B5": 1}, "atouts": {}}


@unittest.skipUnless(SKLEARN, "scikit-learn absent")
class ValidationCroisee(unittest.TestCase):
    def setUp(self):
        self.exs = [_ex(1), _ex(2, split="validation"), _ex(3), _ex(3, 1)]
        self.llm = {}
        for e in self.exs:
            v = {k: x for k, x in e.items() if k != "split"}
            self.llm[e["message"], e["index"]] = [{**v, "texte": f"variante {k}", "augmente": True} for k in range(3)]

    def test_plis_par_message(self):
        p = plis(list(range(540)))
        self.assertEqual(len(p), 25)
        for a, e in p:
            self.assertFalse(a & e)
            self.assertEqual(a | e, set(range(540)))
            self.assertEqual(len(e), 108)
        for r in range(5):
            self.assertEqual(set().union(*(e for _, e in p[5 * r:5 * r + 5])), set(range(540)))
        self.assertEqual(p, plis(list(range(540))))

    def test_aucune_variante_d_un_message_evalue(self):
        for v in ("R0", "N", "N+regles", "N+llm", "N+tout"):
            originaux, donnees, evaluation = donnees_du_pli(self.exs, {1, 2}, v, self.llm, 1)
            self.assertLessEqual({d["message"] for d in donnees}, {1, 2})
            self.assertEqual({e["message"] for e in evaluation}, {3})
            self.assertFalse(any(e.get("augmente") for e in evaluation + originaux))
            self.assertEqual({d["split"] for d in donnees}, {"entrainement"})
            self.assertEqual({e["split"] for e in evaluation}, {"validation"})

    def test_volumes(self):
        n = {v: len(donnees_du_pli(self.exs, {1, 2}, v, self.llm, 1)[1]) for v in ("R0", "N", "N+llm")}
        self.assertEqual(n, {"R0": 2, "N": 2, "N+llm": 8})

    def test_paires_dans_l_apprentissage_seulement(self):
        paires = [{**_ex("paire-1"), "augmente": True}, {**_ex("paire-1"), "augmente": True}]
        for p in paires:
            del p["split"]
        o, d, e = donnees_du_pli(self.exs, {1, 2}, "N+llm+paires", self.llm, 1, paires)
        self.assertEqual((len(o), len(d)), (2, 10))
        self.assertEqual({x["split"] for x in d}, {"entrainement"})
        self.assertNotIn("paire-1", {x["message"] for x in e})
        self.assertEqual(len(donnees_du_pli(self.exs, {1, 2}, "N+llm", self.llm, 1, paires)[1]), 8)
        with self.assertRaises(ValueError):
            donnees_du_pli(self.exs, {1, 2}, "N+llm+paires", self.llm, 1)

    def test_courtes_dans_l_apprentissage_seulement(self):
        courtes = [{**_ex("courte-1"), "augmente": True}]
        o, d, e = donnees_du_pli(self.exs, {1, 2}, "N+llm+courtes", self.llm, 1, (), courtes)
        self.assertEqual(len(d), 9)
        self.assertNotIn("courte-1", {x["message"] for x in o + e})
        with self.assertRaises(ValueError):
            donnees_du_pli(self.exs, {1, 2}, "N+llm+courtes", self.llm, 1)

    def test_confirmation_ne_change_pas_les_donnees(self):
        self.assertEqual(donnees_du_pli(self.exs, {1, 2}, "N+llm+confirmation", self.llm, 1),
                         donnees_du_pli(self.exs, {1, 2}, "N+llm", self.llm, 1))

    def test_test_gele_refuse(self):
        with self.assertRaises(ValueError):
            donnees_du_pli(self.exs + [_ex(9, split="test")], {1}, "N", self.llm, 1)

    def test_rare_absent_du_pli_ignore(self):
        tetes = {"B5": {"f1": 0.0, "positifs": 0}, "A2": {"f1": 0.6, "positifs": 3},
                 "C3": {"f1": 0.2, "positifs": 1}, "B3": {"f1": 1.0, "positifs": 9},
                 "E1": {"f1": 0.0, "positifs": 2}}
        self.assertAlmostEqual(rares_f1(tetes, {"B5", "A2", "C3", "B3"}), 0.4)
        self.assertIsNone(rares_f1({}, set()))


if __name__ == "__main__":
    unittest.main()
