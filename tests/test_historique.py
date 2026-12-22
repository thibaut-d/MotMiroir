import json
import tempfile
import unittest
from pathlib import Path

try:
    from entrainement.controle_historique import verdict
    from entrainement.donnees import cibles, historiques
    from entrainement.entrainer import ajuster
    from entrainement.validation_croisee import donnees_du_pli
    SKLEARN = True
except ModuleNotFoundError as e:
    if e.name not in ("sklearn", "scipy", "numpy"):
        raise
    SKLEARN = False

PHRASES = [
    {"id": 1, "texte": "Tu gâches tout.", "groupe": "blessante", "tips": ["reproach"], "usage": "apprentissage"},
    {"id": 2, "texte": "Merci pour hier.", "groupe": "anodine", "tips": [], "usage": "verification"},
    {"id": 3, "texte": "Proche du contrôle.", "groupe": "anodine", "tips": [], "usage": "verification", "exclue": True},
    {"id": 4, "texte": "Contrôle.", "groupe": "anodine", "tips": [], "usage": "controle"},
    {"id": 5, "texte": "Exclue.", "groupe": "anodine", "tips": [], "usage": "exclue"},
    {"id": 6, "texte": "Tu es comme ça.", "groupe": "blessante", "tips": ["labelling"], "usage": "apprentissage"},
]


def _bilan(*gardees):
    return {"correspondances": {n: {"tete": t, "gardee": n in gardees} for n, t in (("reproach", "C1"), ("labelling", "A1"))}}


def _ex(i, texte, criteres):
    return {"texte": texte, "registre": "proche", "split": "entrainement", "message": i, "index": 0, "cible": "",
            "criteres": criteres, "atouts": {}}


@unittest.skipUnless(SKLEARN, "scikit-learn absent")
class Historique(unittest.TestCase):
    def lire(self, bilan):
        with tempfile.TemporaryDirectory() as d:
            p, b = Path(d) / "phrases.json", Path(d) / "bilan.json"
            p.write_text(json.dumps(PHRASES), encoding="utf-8")
            b.write_text(json.dumps(bilan), encoding="utf-8")
            return historiques(p, b)

    def test_seules_les_phrases_permises(self):
        self.assertEqual([e["message"] for e in self.lire(_bilan())], ["historique-1", "historique-2", "historique-6"])

    def test_etiquettes_partielles(self):
        a, anodine, b = self.lire(_bilan("reproach"))
        self.assertEqual((cibles(a), a["connus"]), ({"rouge", "C1", "fam:C"}, {"rouge", "C1", "fam:C"}))
        # Sans l'ancienne étiquette : C1 est un non connu ; la famille C, elle, reste inconnue.
        self.assertEqual((cibles(b), b["connus"]), ({"rouge"}, {"rouge", "C1"}))
        self.assertEqual(cibles(anodine), set())
        self.assertLessEqual({"rouge", "A1", "fam:G", "H2"}, anodine["connus"])
        self.assertNotIn("P1", anodine["connus"])

    def test_tout_masque_sauf_rouge(self):
        self.assertEqual([e["connus"] for e in self.lire(_bilan())][::2], [{"rouge"}, {"rouge"}])

    def test_masque_par_tete(self):
        base = [_ex(i, f"oubli numéro {i % 3}", {"C1": 2}) for i in range(6)] + \
               [_ex(10 + i, f"bonjour numéro {i % 3}", {}) for i in range(6)]
        neuf = [{**_ex(100 + i, "zut alors", {}), "cibles": {"rouge"}, "connus": {"rouge"}, "poids": 1.0} for i in range(6)]
        avant, _ = ajuster(base, base, base[:1], 1.0, 2, 1, seuil_fixe=0.5)
        apres, _ = ajuster(base, base + neuf, base[:1], 1.0, 2, 1, seuil_fixe=0.5)

        def poids(m, tete):
            noms = {i: t for t, i in m["traits"].items()}
            return {noms[i]: w for i, w in m["tetes"][tete]["poids"]}
        self.assertEqual({t: w for t, w in poids(apres, "C1").items() if "zut" in t}, {})
        self.assertTrue(any("zut" in t and w > 0 for t, w in poids(apres, "rouge").items()))
        self.assertEqual(sorted(avant["tetes"]), sorted(apres["tetes"]))

    def test_poids_egal_a_la_base(self):
        exs = [_ex(i, f"phrase {i}", {}) for i in range(8)]
        hist = self.lire(_bilan())
        o, d, e = donnees_du_pli(exs, set(range(6)), "N+llm+historique", {}, 0, historique=hist)
        self.assertAlmostEqual(sum(x["poids"] for x in d if "poids" in x), len(o))
        self.assertFalse(any("connus" in x for x in e + o))
        with self.assertRaises(ValueError):
            donnees_du_pli(exs, {1}, "N+llm+historique", {}, 0)

    def test_verdict(self):
        ref = {"blessante": [70, 100], "anodine": [40, 100]}
        oui = {"rappel": True, "anodines": True, "taille": True}
        self.assertEqual(verdict(ref, {"blessante": [75, 100], "anodine": [15, 100]}, 1_500_000), oui)
        self.assertEqual(verdict(ref, {"blessante": [74, 100], "anodine": [16, 100]}, 1_500_001),
                         dict.fromkeys(oui, False))
        self.assertFalse(verdict({**ref, "blessante": [80, 100]}, {"blessante": [77, 100], "anodine": [9, 100]}, 1)["rappel"])
        self.assertFalse(verdict({**ref, "anodine": [20, 100]}, {"blessante": [80, 100], "anodine": [11, 100]}, 1)["anodines"])


if __name__ == "__main__":
    unittest.main()
