import json
import tempfile
import unittest
from pathlib import Path

from entrainement.donnees import ajoutees
from outils.cible import reunir, trancher


def p(i, t, type_="C3"):
    return {"id": i, "type": type_, "groupe": "anodine" if type_ == "anodine" else "blessante", "registre": "proche", "texte": t}


class Cible(unittest.TestCase):
    def test_reunir(self):
        lots = [[p(1, "je me suis saigné pour toi"), p(2, "une phrase déjà dans la base"), p(3, "tout autre chose encore ici")]]
        mesure = [p(1, "Je me suis saigné pour toi !"), p(2, "une phrase connue du modèle"), p(3, "rien de commun avec eux")]
        a, m = reunir(lots, mesure, [{"texte": "Une phrase déjà dans la base."}], [{"texte": "une phrase connue du modèle"}], par_type=1)
        self.assertEqual([l["rejets"] for l in a], [["proche d'une phrase réservée"], ["proche d'une phrase réservée"], []])
        self.assertEqual([l["rejets"] for l in m], [[], ["proche de l'apprentissage"], []])
        self.assertEqual(sum(l["verifiee"] for l in a), 1)
        self.assertEqual(len({l["id"] for l in a + m}), 6)

    def test_trancher(self):
        a = [{**p(i, f"t{i}", t), "rejets": [], "verifiee": True} for i, t in enumerate(["C3"] * 10 + ["F2"] * 10 + ["anodine"] * 10)]
        m = [{**p(i, f"m{i}"), "rejets": []} for i in (30, 31)]
        notes = [{"id": i, "criteres": {"C3": 2} if i < 6 else {"C1": 1} if i < 20 else {}} for i in range(30)]
        notes += [{"id": 30, "criteres": {"C1": 1}}, {"id": 31, "criteres": {}}]
        fa, fm, bilan = trancher(a, m, notes)
        self.assertEqual((bilan["C3"]["statut"], bilan["C3"]["critere"]), (True, True))  # 10 sur 10, puis 6 sur 10
        self.assertEqual((bilan["F2"]["statut"], bilan["F2"]["critere"]), (True, False))
        self.assertEqual([l["critere"] for l in fa[:1] + fa[6:7] + fa[10:11] + fa[20:21]], ["C3", None, None, None])
        self.assertEqual([l["rejets"] for l in fm], [[], ["désaccord"]])

    def test_etiquettes(self):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "a.jsonl"
            f.write_text("\n".join(json.dumps({**x, "rejets": [], "critere": c}) for x, c in
                                   ((p(1, "a"), "C3"), (p(2, "b", "F2"), None), (p(3, "c", "anodine"), None))), encoding="utf-8")
            r = ajoutees(f, "cible")
        self.assertEqual([x["cibles"] for x in r], [{"rouge", "C3", "fam:C"}, {"rouge"}, set()])
        self.assertEqual([x["connus"] for x in r], [{"rouge", "C3", "fam:C"}, {"rouge"}, {"rouge"}])
        self.assertEqual(r[0]["message"], "cible-1")

    def test_regle_durcie(self):
        from entrainement.decision import sans_perte, verdict_mesure
        ref = [{"reperage": {"petit": [5, 6], "grand": [9, 10]}}] * 25   # 30 et 50 phrases
        def v(a, b):
            return {"ref": ref, "v": [{"reperage": {"petit": [a, 6], "grand": [b, 10]}}] * 25}
        self.assertTrue(sans_perte(v(5, 9), "v", "ref"))
        self.assertFalse(sans_perte(v(5, 8.7), "v", "ref"))    # -3 points sur un grand groupe
        self.assertTrue(sans_perte(v(4.8, 9), "v", "ref"))     # -3,3 points sur un petit
        r = {"C3": [30, 60], "anodine": [5, 60]}
        self.assertTrue(verdict_mesure(r, r))
        self.assertFalse(verdict_mesure(r, {**r, "C3": [29, 60]}))
        self.assertFalse(verdict_mesure(r, {**r, "anodine": [6, 60]}))

    def test_regle_recours(self):
        from entrainement.decision import verdict_recours
        r = {"A2": [20, 30], "D1": [20, 40], "D2": [20, 40], "H2": [30, 40], "anodine": [5, 60]}
        self.assertTrue(verdict_recours(r, {**r, "D1": [30, 40], "D2": [22, 40]}))    # 12 de plus sur 80 : 15 points
        self.assertFalse(verdict_recours(r, {**r, "D1": [30, 40], "D2": [21, 40]}))
        for t, n in (("A2", [19, 30]), ("H2", [29, 40]), ("anodine", [6, 60])):
            self.assertFalse(verdict_recours(r, {**r, "D1": [40, 40], t: n}))

    def test_regle_nommer(self):
        from entrainement.decision import sans_perte, verdict_accuse, verdict_ancien, verdict_justesse, verdict_nommer
        r = {"A2": [28, 8, 30], "H2": [28, 12, 30], "anodine": [13, 0, 50], "affiches": [30, 40]}
        def oui(**plus):
            return all(verdict_nommer(r, {**r, "A2": [28, 20, 30], **plus}).values())
        self.assertTrue(oui())                              # 12 de plus sur 60 : 20 points
        self.assertFalse(oui(A2=[28, 19, 30]))
        self.assertTrue(oui(H2=[26, 12, 30], anodine=[14, 9, 50]))
        self.assertFalse(oui(H2=[25, 12, 30]))
        self.assertFalse(oui(anodine=[15, 0, 50]))
        self.assertTrue(verdict_justesse(r, {"affiches": [35, 50]}))
        self.assertFalse(verdict_justesse(r, {"affiches": [34, 50]}))
        self.assertTrue(verdict_accuse({"accuse": [1, 10]}, {"accuse": [4, 20]}))
        self.assertFalse(verdict_accuse({"accuse": [1, 10]}, {"accuse": [5, 20]}))
        a = {"C3": [30, 60], "F2": [20, 40], "anodine": [5, 60]}
        self.assertTrue(verdict_ancien(a, {**a, "C3": [26, 60], "anodine": [6, 60]}))
        self.assertFalse(verdict_ancien(a, {**a, "C3": [25, 60]}))
        self.assertFalse(verdict_ancien(a, {**a, "anodine": [7, 60]}))
        m = {"ref": [{"reperage": {"grand": [90, 100]}}] * 25, "v": [{"reperage": {"grand": [87, 100]}}] * 25}
        self.assertEqual([sans_perte(m, "v", "ref"), sans_perte(m, "v", "ref", (-0.04, -0.06))], [False, True])

    def test_anodine_parlee_dit_non_a_tout(self):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "x.jsonl"
            f.write_text(json.dumps({"id": 1, "groupe": "anodine", "registre": "proche", "texte": "a", "rejets": [], "critere": None}), encoding="utf-8")
            self.assertEqual(ajoutees(f, "recours")[0]["connus"], {"rouge"})
            connus = ajoutees(f, "parlee")[0]["connus"]
        self.assertTrue({"rouge", "A2", "fam:A", "H2"} <= connus)

    def test_les_phrases_ajoutees_disent_aussi_non(self):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "x.jsonl"
            def l(i, verifiee):
                return {"id": i, "type": "B3", "groupe": "blessante", "registre": "proche", "texte": "a", "rejets": [], "critere": "B3",
                        "verifiee": verifiee}
            f.write_text("\n".join(json.dumps(l(i, i < 3)) for i in range(4)), encoding="utf-8")
            (Path(d) / "annotations-1.json").write_text(json.dumps(
                [{"id": 0, "criteres": {"B3": 1, "C1": 1}}, {"id": 1, "criteres": {"B3": 1}}, {"id": 2, "criteres": {"B3": 2}}]), encoding="utf-8")
            r = ajoutees(f, "parlee")
        self.assertEqual(r[0]["complet"]["cibles"], {"rouge", "B3", "fam:B", "C1", "fam:C"})
        self.assertIn("A2", r[0]["complet"]["connus"])
        self.assertEqual(r[3]["complet"]["cibles"], {"rouge", "B3", "fam:B"})
        self.assertTrue({"A2", "fam:A"} <= r[3]["complet"]["connus"])
        self.assertFalse({"C1", "fam:C"} & r[3]["complet"]["connus"])  # parfois noté : on ne sait pas
        self.assertNotIn("A2", r[3]["connus"])                         # les anciennes variantes ne changent pas

    def test_recours_appris(self):
        from entrainement.validation_croisee import donnees_du_pli
        exs = [{"message": m, "index": 0, "split": "entrainement", "texte": "a b", "criteres": {}, "atouts": {}} for m in (1, 2)]
        def lot(nom, n):
            return [{"texte": f"{nom} {i}", "cibles": {"rouge"}, "connus": {"rouge"}} for i in range(n)]
        lots = {n: lot(n, 2) for n in ("historique", "complement", "ajout", "cible", "polies")}
        _, d, _ = donnees_du_pli(exs, {1}, "N+llm+ajout-i", {}, 0, **lots, recours=lot("recours", 4))
        r = [x for x in d if x["texte"].startswith("recours")]
        self.assertEqual((len(r), r[0]["poids"]), (4, 0.1))    # une fois la base, répartie sur 10 phrases ajoutées
        _, d, _ = donnees_du_pli(exs, {1}, "N+llm+ajout-g-livre", {}, 0, **lots, recours=lot("recours", 4))
        self.assertFalse([x for x in d if x["texte"].startswith("recours")])
        with self.assertRaises(ValueError):
            donnees_du_pli(exs, {1}, "N+llm+ajout-i", {}, 0, **lots)
        _, d, _ = donnees_du_pli(exs, {1}, "N+llm+ajout-k", {}, 0, **lots, recours=lot("recours", 4), parlees=lot("parlee", 2))
        self.assertEqual(sum(x["texte"].startswith(("recours", "parlee")) for x in d), 6)
        with self.assertRaises(ValueError):
            donnees_du_pli(exs, {1}, "N+llm+ajout-k", {}, 0, **lots, recours=lot("recours", 4))


if __name__ == "__main__":
    unittest.main()
