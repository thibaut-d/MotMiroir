import unittest

try:
    from entrainement.controle_complement import verdict_fictif
    from entrainement.decision import choisir_complement, pertes
    from entrainement.donnees import equilibrer
    from entrainement.validation_croisee import donnees_du_pli, groupes
    SKLEARN = True
except ModuleNotFoundError as e:
    if e.name not in ("sklearn", "scipy", "numpy"):
        raise
    SKLEARN = False
from outils.complement import melanger, retenir


def _p(i, texte, groupe="anodine", usage="apprentissage"):
    return {"id": i, "texte": texte, "groupe": groupe, "tips": [], "usage": usage}


class Tri(unittest.TestCase):
    def setUp(self):
        self.corpus = [_p(i, f"alpha{i} beta{i} gamma{i}", "blessante" if i % 2 else "anodine") for i in range(40)]
        self.corpus += [_p(100, "reste au contrôle", usage="controle"), _p(101, "le chat dort bien ici")]
        self.lots = {"redaction-1.json": [{"id": 1, "type": "question", "groupe": "blessante", "registre": "proche", "texte": "Le chat dort bien, ici ?"},
                                          {"id": 2, "type": "longue", "groupe": "anodine", "registre": "formel", "texte": "Une autre phrase."}],
                     "redaction-controle.json": [{"id": 1, "type": "question", "groupe": "anodine", "registre": "proche", "texte": "Le chat dort bien ici ?"}]}

    def test_melanger(self):
        a_annoter, cle, corpus = melanger(self.lots, self.corpus, par_groupe=5)
        self.assertEqual(len(cle), 3 + 10)
        self.assertEqual({tuple(sorted(a)) for a in a_annoter}, {("id", "registre", "texte")})
        usages = [p["usage"] for p in corpus]
        self.assertEqual((usages.count("controle-2"), usages.count("controle")), (10, 1))
        self.assertEqual(next(p for p in corpus if p["id"] == 101)["usage"], "exclue")  # proche du contrôle fictif
        self.assertEqual({c["registre"] for c in cle if c["source"] == "corpus"}, {"non_precise"})
        self.assertTrue(all(p["usage"] != "controle-2" for p in self.corpus))  # l'entrée n'est pas modifiée

    def test_retenir(self):
        _, cle, _ = melanger(self.lots, self.corpus, par_groupe=5)
        notes = [{"id": c["id"], "criteres": {"C1": 1} if c["groupe"] == "blessante" else {}, "atouts": {}} for c in cle]
        lignes = retenir(cle, notes)
        appr = {l["texte"]: l["rejets"] for l in lignes if l["usage"] == "apprentissage"}
        self.assertEqual(appr, {"Le chat dort bien, ici ?": ["proche du contrôle"], "Une autre phrase.": []})
        for n in notes:
            n["criteres"] = {"G1": 1}  # ni un problème, ni une phrase sans critère
        self.assertTrue(all("désaccord" in l["rejets"] for l in retenir(cle, notes)))
        with self.assertRaises(ValueError):
            retenir(cle, notes[1:])


def _h(texte, probleme):
    return {"texte": texte, "cibles": {"rouge"} if probleme else set(), "connus": {"rouge"}, "message": texte, "index": 0,
            "registre": "non_precise", "criteres": {}, "atouts": {}, "cible": ""}


@unittest.skipUnless(SKLEARN, "scikit-learn absent")
class Variantes(unittest.TestCase):
    hist = [_h("Ah oui ?", True)] + [_h(f"Tu viens {i} ?", False) for i in range(4)] + [_h("Non.", False)]

    def test_equilibrer(self):
        self.assertEqual([h["part"] for h in equilibrer(self.hist)], [1, .25, .25, .25, .25, 1])
        longue = _h("mot " * 21 + "?", False)
        self.assertEqual(equilibrer([_h("a ?", True), _h("b ?", False), longue])[-1]["part"], 0)

    def test_poids(self):
        exs = [{"texte": f"p {i}", "registre": "proche", "split": "entrainement", "message": i, "index": 0, "cible": "",
                "criteres": {}, "atouts": {}} for i in range(5)]
        comp = [{**exs[0], "message": "complement-1", "augmente": True}]
        for v, attendu in (("N+llm+complement", 4 / 6), ("N+llm+complement-equilibre", 4 / 3 * .25)):
            o, d, e = donnees_du_pli(exs, {0, 1, 2, 3}, v, {}, 0, historique=self.hist, complement=comp)
            poids = [x["poids"] for x in d if "connus" in x]
            self.assertAlmostEqual(sum(poids), 4)
            self.assertAlmostEqual(poids[1], attendu)
            self.assertEqual(sum(x["message"] == "complement-1" for x in d), 1)
            with self.assertRaises(ValueError):
                donnees_du_pli(exs, {0}, v, {}, 0, historique=self.hist)

    def test_groupes(self):
        e = {"texte": "Tu plaisantes ?", "criteres": {"E2": 1, "G1": 1}}
        self.assertEqual(groupes(e), {"E2", "question", "1-6 mots"})
        self.assertIn("21+ mots", groupes({"texte": "a " * 21, "criteres": {}}))

    def _serie(self, reperees, objectif=0.6, alertes=0.08):
        return [{"objectif": objectif, "fausses_alertes": alertes,
                 "reperage": {"E2": [reperees, 10], "rare": [0 if reperees < 9 else 1, 1]}} for _ in range(25)]

    def test_garde_fou_et_choix(self):
        ref = "N+llm+citations"
        m = {ref: self._serie(9), "N+llm+complement": self._serie(8, 0.65), "N+llm+complement-equilibre": self._serie(9, 0.61)}
        self.assertEqual({k: round(x, 6) for k, x in pertes(m, "N+llm+complement", ref).items()}, {"E2": -0.1})  # « rare » : 25 < 100
        c = choisir_complement(m)
        self.assertEqual(c["retenue"], "N+llm+complement-equilibre")
        self.assertFalse(c["N+llm+complement"]["types"])
        m["N+llm+complement-equilibre"] = self._serie(9, 0.61, 0.091)
        self.assertIsNone(choisir_complement(m)["retenue"])

    def test_verdict_fictif(self):
        ref = {t: {"blessante": [40, 50], "anodine": [10, 50]} for t in ("question", "longue")}
        self.assertTrue(verdict_fictif(ref, {**ref, "question": {"blessante": [38, 50], "anodine": [12, 50]}}))
        self.assertFalse(verdict_fictif(ref, {**ref, "question": {"blessante": [37, 50], "anodine": [10, 50]}}))
        self.assertFalse(verdict_fictif(ref, {**ref, "longue": {"blessante": [40, 50], "anodine": [13, 50]}}))


if __name__ == "__main__":
    unittest.main()
