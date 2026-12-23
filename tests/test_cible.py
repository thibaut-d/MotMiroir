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


if __name__ == "__main__":
    unittest.main()
