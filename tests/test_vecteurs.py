import tempfile
import unittest
from pathlib import Path

import numpy as np

from entrainement.entrainer import ajuster, elaguer
from entrainement.inference import probabilites
from entrainement.vecteurs import Moyenne, Voisins, cle, lire


class Vecteurs(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.dossier = Path(d.name)
        self.npz = str(self.dossier / "v.npz")
        U = np.array([[1, 0], [0.9, 0.436], [0, 1]], dtype=np.float32)
        np.savez(self.npz, formes=np.array(["menteur", "escroc", "pain"]), unitaires=U, petits=np.array([[7, 0], [6, 3], [0, 7]], dtype=np.int8))

    def test_formes_du_pretraitement(self):
        f = self.dossier / "x.vec"
        f.write_text("4 300\n" + "\n".join(m + " 1" * 300 for m in ("Égoïste", "égoiste", "j'", "12")), encoding="utf-8")
        self.assertEqual(lire(f)[0], ["egoiste", "j"])
        self.assertEqual(cle("j'"), "j")

    def test_moyenne(self):
        m = Moyenne(self.npz, 2, ["menteur"])
        self.assertAlmostEqual(float(np.linalg.norm(m("Menteur"))), 2)
        self.assertAlmostEqual(float(np.linalg.norm(m("Menteur inconnuu"))), 1)
        self.assertEqual(list(m("zzz")), [0, 0])

    def test_voisins_des_mots_rares_seulement(self):
        v = Voisins(self.npz, [{"message": i, "index": 0, "texte": "menteur"} for i in range(5)])
        self.assertIn("m:menteur", v("Escroc", "proche"))
        self.assertNotIn("m:menteur", v("Pain", "proche"))
        self.assertNotIn("m:escroc", v("Menteur", "proche"))

    def test_inference_egale_apprentissage(self):
        exs = [{"message": i, "index": 0, "texte": t, "registre": "proche", "criteres": c, "atouts": {}, "cible": s}
               for i, (t, c, s) in enumerate([("Menteur !", {"A2": 2}, "x"), ("Du pain.", {}, "sans problème")] * 8)]
        modele, controle = ajuster(exs, exs, exs, 0.3, 2, 1, seuil_fixe=0.5, dense_de=Moyenne(self.npz, 1, ["menteur"]))
        self.assertTrue(any(modele["denses"]["A2"]))
        p = probabilites(modele, "Menteur !", "proche")
        self.assertAlmostEqual(p["A2"], controle["A2"][0], places=9)
        self.assertEqual(elaguer(modele, 0.01)["denses"], modele["denses"])


if __name__ == "__main__":
    unittest.main()
