import json
import unittest

try:
    from entrainement.decision import decider, intervalle
    SCIPY = True
except ModuleNotFoundError as e:
    if e.name not in ("scipy", "numpy"):
        raise
    SCIPY = False


def _serie(objectif, rares=0.4, bruit=0.0):
    return [{"objectif": objectif + (bruit if i % 2 else -bruit), "rares_f1": rares + (bruit if i % 2 else -bruit)}
            for i in range(24)]


@unittest.skipUnless(SCIPY, "scipy absent")
class Decision(unittest.TestCase):
    def test_intervalle_corrige(self):
        m, bas, haut = intervalle([0.01, 0.03] * 12 + [0.02])
        self.assertAlmostEqual(m, 0.02)
        self.assertAlmostEqual(haut - m, 1.7109 * (0.29 * 0.0001) ** 0.5, places=5)
        self.assertAlmostEqual(m - bas, haut - m)

    def _retenu(self, **m):
        base = {"R0": _serie(0.6), "N": _serie(0.6), "N+regles": _serie(0.6),
                "N+llm": _serie(0.6), "N+tout": _serie(0.6)}
        base.update({k.replace("_", "+"): v for k, v in m.items()})
        return decider(base)["retenu"]

    def test_decision_enregistrable(self):
        mesures = {v: _serie(0.6, bruit=0.01) for v in ("R0", "N", "N+regles", "N+llm", "N+tout")}
        d = json.loads(json.dumps(decider(mesures)))
        self.assertEqual(d["retenu"], "N")
        self.assertEqual(len(d["ecarts"]["N+llm - N"]["rares_f1"]), 3)

    def test_nettoyage_rejete(self):
        self.assertIsNone(self._retenu(N=_serie(0.58)))

    def test_nettoyage_garde_s_il_n_est_pas_moins_bon(self):
        pareil = _serie(0.595)
        self.assertEqual(self._retenu(N=pareil, N_regles=pareil, N_llm=pareil, N_tout=pareil), "N")

    def test_llm_garde_sur_les_criteres_rares(self):
        self.assertEqual(self._retenu(N_llm=_serie(0.595, rares=0.45)), "N+llm")

    def test_llm_refuse_par_le_garde_fou(self):
        self.assertEqual(self._retenu(N_llm=_serie(0.58, rares=0.45)), "N")

    def test_regles_gardees_sur_l_objectif(self):
        self.assertEqual(self._retenu(N_regles=_serie(0.62)), "N+regles")

    def test_gain_incertain_refuse(self):
        self.assertEqual(self._retenu(N_regles=_serie(0.602, bruit=0.05)), "N")

    def _paires(self, alertes, objectif=0.6, bruit=0.0):
        m = {v: _serie(0.6) for v in ("R0", "N", "N+regles", "N+tout")}
        m["N+llm"] = _serie(0.6, rares=0.45)
        m["N+llm+paires"] = _serie(objectif, rares=0.45)
        for v, serie in m.items():
            for i, x in enumerate(serie):
                x["fausses_alertes"] = 0.13
        for i, x in enumerate(m["N+llm+paires"]):
            x["fausses_alertes"] = alertes + (bruit if i % 2 else -bruit)
        return decider(m)

    def test_paires(self):
        self.assertEqual(self._paires(0.10)["retenu"], "N+llm+paires")
        self.assertIn("N+llm+paires - N+llm", self._paires(0.10)["ecarts"])
        self.assertEqual(self._paires(0.13)["retenu"], "N+llm")
        self.assertEqual(self._paires(0.12, bruit=0.05)["retenu"], "N+llm")
        self.assertEqual(self._paires(0.10, objectif=0.58)["retenu"], "N+llm")

    def test_confirmation(self):
        def essai(alertes, rappel, bruit=0.0):
            m = {v: _serie(0.6) for v in ("R0", "N", "N+regles", "N+tout", "N+llm", "N+llm+confirmation")}
            for v, serie in m.items():
                for i, x in enumerate(serie):
                    nouveau = v.endswith("confirmation")
                    x["rouge_rappel"] = rappel if nouveau else 0.80
                    x["fausses_alertes"] = alertes + (bruit if i % 2 else -bruit) if nouveau else 0.13
            return decider(m)
        d = essai(0.07, 0.72)
        self.assertTrue(d["gardes"]["N+llm+confirmation"])
        self.assertEqual(d["retenu"], "N")  # règle d'affichage : le modèle à entraîner ne change pas
        self.assertFalse(essai(0.07, 0.69)["gardes"]["N+llm+confirmation"])
        self.assertFalse(essai(0.12, 0.79, bruit=0.05)["gardes"]["N+llm+confirmation"])

    def test_courtes(self):
        def garde(alertes, objectif=0.6):
            m = {v: _serie(0.6) for v in ("R0", "N", "N+regles", "N+tout", "N+llm", "N+llm+confirmation", "N+llm+citations")}
            m["N+llm+courtes"] = _serie(objectif)
            for v, serie in m.items():
                for x in serie:
                    x["fausses_alertes"] = alertes if v == "N+llm+courtes" else 0.08
                    x["rouge_rappel"] = 0.73
            return decider(m)["gardes"]["N+llm+courtes"]
        self.assertTrue(garde(0.085))
        self.assertFalse(garde(0.10))
        self.assertFalse(garde(0.08, objectif=0.58))

    def test_les_deux(self):
        les_deux = {"N_regles": _serie(0.62), "N_llm": _serie(0.61, rares=0.45)}
        self.assertEqual(self._retenu(**les_deux, N_tout=_serie(0.62, rares=0.46)), "N+tout")
        self.assertEqual(self._retenu(**les_deux, N_tout=_serie(0.55)), "N+llm")


if __name__ == "__main__":
    unittest.main()
