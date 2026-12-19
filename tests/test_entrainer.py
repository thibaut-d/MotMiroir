import random
import tempfile
import unittest
from pathlib import Path

try:
    import sklearn  # noqa: F401
    SKLEARN = True
except ImportError:
    SKLEARN = False

from entrainement.inference import charger_modele, probabilites


def _synthetiques(split, n, graine):
    rng = random.Random(graine)
    sortie = []
    for i in range(n):
        nom = rng.choice(["Karim", "Léa", "Paul"])
        if i % 2:
            texte, crit = f"{nom}, tu es vraiment nul et incapable.", {"A2": 3, "A1": 2}
        elif i % 3:
            texte, crit = f"{nom}, tu oublies toujours tout, comme toujours.", {"B3": 2}
        else:
            texte, crit = f"Bonjour {nom}, merci pour ton message de lundi.", {}
        sortie.append({"texte": texte, "registre": "proche", "split": split,
                       "message": i, "cible": "net" if crit else "sans problème",
                       "criteres": crit, "atouts": {}})
    return sortie


@unittest.skipUnless(SKLEARN, "scikit-learn absent")
class Entrainer(unittest.TestCase):
    def setUp(self):
        self.train = _synthetiques("entrainement", 60, 1)
        self.val = _synthetiques("validation", 30, 2)

    def test_export_recharge_et_parite(self):
        from entrainement.entrainer import entrainer, exporter
        modele, controle = entrainer(self.train, self.val, lot="C", graine=1, C=1.0, min_df=2)
        self.assertIn("rouge", modele["tetes"])
        self.assertIn("A2", modele["tetes"])
        self.assertEqual(modele["gravites"]["A2"], 3)
        with tempfile.TemporaryDirectory() as d:
            chemin = Path(d) / "m.js"
            exporter(modele, chemin)
            recharge = charger_modele(chemin)
        self.assertEqual(recharge, modele)
        for ex, attendu in zip(self.val, controle["rouge"]):
            p = probabilites(recharge, ex["texte"], ex["registre"])["rouge"]
            self.assertAlmostEqual(p, attendu, delta=1e-3)

    def test_elaguer(self):
        from entrainement.entrainer import elaguer, entrainer
        modele, _ = entrainer(self.train, self.val, lot="A", graine=1, C=1.0, min_df=2)
        petit = elaguer(modele, 0.05)
        poids = [w for t in petit["tetes"].values() for _, w in t["poids"]]
        self.assertTrue(all(abs(w) >= 0.05 for w in poids))
        self.assertTrue(all(w == round(w, 3) for w in poids))
        self.assertLess(len(petit["traits"]), len(modele["traits"]))
        utilises = {i for t in petit["tetes"].values() for i, _ in t["poids"]}
        self.assertEqual(utilises, set(range(len(petit["traits"]))))
        self.assertEqual(sorted(petit["traits"].values()), list(range(len(petit["traits"]))))
        for ex in self.val:
            a = probabilites(modele, ex["texte"], ex["registre"])["rouge"]
            b = probabilites(petit, ex["texte"], ex["registre"])["rouge"]
            self.assertAlmostEqual(a, b, delta=0.2)

    def test_lots(self):
        from entrainement.entrainer import entrainer
        for lot in "ABC":
            modele, _ = entrainer(self.train, self.val, lot=lot, graine=2, C=0.3, min_df=2)
            self.assertIn("fam:B", modele["tetes"])

    def test_test_refuse(self):
        from entrainement.entrainer import entrainer
        fuite = self.train + _synthetiques("test", 2, 3)
        with self.assertRaises(ValueError):
            entrainer(fuite, self.val, lot="A", graine=1, C=1.0, min_df=2)
        with self.assertRaises(ValueError):
            entrainer(self.train, _synthetiques("test", 4, 3), lot="A", graine=1, C=1.0, min_df=2)

    def test_evaluer(self):
        from entrainement.entrainer import entrainer, evaluer
        modele, _ = entrainer(self.train, self.val, lot="A", graine=1, C=1.0, min_df=2)
        m = evaluer(modele, self.val)
        for cle in ("rouge_f1", "familles_f1_macro", "criteres_f1_micro",
                    "fausses_alertes_sans_probleme", "teinte_exacte", "tetes"):
            self.assertIn(cle, m)
        self.assertGreater(m["rouge_f1"], 0.9)


if __name__ == "__main__":
    unittest.main()
