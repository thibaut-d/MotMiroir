import json
import tempfile
import unittest
from pathlib import Path

from entrainement.donnees import ajoutees
from outils.ajout import reunir, trancher


class Ajout(unittest.TestCase):
    def test_reunir(self):
        def p(t):
            return {"id": 1, "type": "question", "groupe": "blessante", "registre": "proche", "texte": t}
        lots = [[p("Tu viens quand au juste ?")], [p("tu viens quand, au juste"), p("Encore une excuse bidon ?"), p("Il pleut fort ce soir ?")]]
        lignes = reunir(lots, [{"texte": "Il pleut fort ce soir."}], par_type=1)
        self.assertEqual([l["rejets"] for l in lignes], [[], ["proche d'une autre"], [], ["proche d'une phrase réservée"]])
        self.assertEqual([l["id"] for l in lignes], [1, 2, 3, 4])
        self.assertEqual(sum(l["verifiee"] for l in lignes), 1)
        self.assertFalse(any(l["verifiee"] and l["rejets"] for l in lignes))

    def test_trancher(self):
        lignes = [{"id": i, "type": "ironie" if i < 10 else "sincere", "groupe": "blessante" if i < 10 else "anodine",
                   "registre": "proche", "texte": f"t{i}", "rejets": [], "verifiee": True} for i in range(20)]
        notes = [{"id": i, "criteres": {"F1": 2} if i < 9 else ({"B1": 1} if i in (10, 11) else {})} for i in range(20)]
        finales, bilan = trancher(lignes, notes)
        self.assertEqual(bilan["ironie/blessante"], {"confirmees": 9, "verifiees": 10, "garde": True})
        self.assertFalse(bilan["sincere/anodine"]["garde"])  # 8 sur 10
        self.assertEqual([l["id"] for l in finales if not l["rejets"]], list(range(9)))
        with self.assertRaises(ValueError):
            trancher(lignes, notes[1:])

    def test_etiquettes_partielles(self):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "a.jsonl"
            f.write_text("\n".join(json.dumps({"id": i, "groupe": g, "registre": "formel", "texte": g, "rejets": r})
                                   for i, (g, r) in enumerate([("blessante", []), ("anodine", []), ("anodine", ["x"])])), encoding="utf-8")
            a, b = ajoutees(f)
        self.assertEqual((a["cibles"], b["cibles"]), ({"rouge"}, set()))
        self.assertEqual((a["connus"], b["connus"]), ({"rouge"}, {"rouge"}))

    def test_poids(self):
        try:
            from entrainement.validation_croisee import donnees_du_pli
        except ModuleNotFoundError:
            self.skipTest("scikit-learn absent")
        exs = [{"texte": f"p {i}", "registre": "proche", "split": "entrainement", "message": i, "index": 0, "cible": "",
                "criteres": {}, "atouts": {}} for i in range(5)]
        partiel = {**exs[0], "connus": {"rouge"}, "cibles": {"rouge"}}
        hist = [{**partiel, "message": "historique-1"}] * 2
        aj = [{**partiel, "message": "ajout-1"}] * 4
        comp = [{**exs[0], "message": "complement-1", "augmente": True}]
        for v, h, a in (("a", .4, 2), ("b", .4, 4), ("c", 2, 4)):
            _, d, _ = donnees_du_pli(exs, {0, 1, 2, 3}, "N+llm+ajout-" + v, {}, 0, historique=hist, complement=comp, ajout=aj)
            sincere = [{**partiel, "message": "ajout-9", "type": "sincere"}]
            self.assertEqual(sum(x["message"] == "ajout-9" for x in donnees_du_pli(
                exs, {0}, "N+llm+ajout-d", {}, 0, historique=hist, complement=comp, ajout=aj + sincere)[1]), 0)
            ciblees = donnees_du_pli(exs, {0, 1}, "N+llm+ajout-f", {}, 0, historique=hist, complement=comp, ajout=aj + sincere,
                                     cible=[{**partiel, "message": "cible-1"}] * 2)[1]
            polies = donnees_du_pli(exs, {0, 1}, "N+llm+ajout-g", {}, 0, historique=hist, complement=comp, ajout=aj,
                                    cible=[{**partiel, "message": "cible-1"}], polies=[{**partiel, "message": "polie-1"}])[1]
            self.assertAlmostEqual(sum(x["poids"] for x in polies if str(x["message"]).startswith(("ajout", "cible", "polie"))), 2)
            self.assertEqual(sum(x["message"] == "polie-1" for x in polies), 1)
            legere = donnees_du_pli(exs, {0, 1}, "N+llm+ajout-g-leger3", {}, 0, historique=hist, complement=comp, ajout=aj,
                                    cible=[{**partiel, "message": "cible-1"}], polies=[{**partiel, "message": "polie-1"}])[1]
            self.assertEqual(legere, polies)  # seul l'allègement change
            self.assertAlmostEqual(sum(x["poids"] for x in ciblees if str(x["message"]).startswith(("ajout", "cible"))), 3)
            for nom, attendu in (("historique", h), ("ajout", a)):
                self.assertAlmostEqual(sum(x["poids"] for x in d if str(x["message"]).startswith(nom)), attendu)


if __name__ == "__main__":
    unittest.main()
