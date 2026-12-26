import unittest

from entrainement.calibrage import PLANCHER, justesse, raisons_au_seuil, seuil_calibre, seuil_des_raisons, seuils_croises, taux


def notes(propres, problemes=()):
    return [[p, False, True] for p in propres] + [[p, True, False] for p in problemes]


class Calibrage(unittest.TestCase):
    def test_plus_bas_seuil_sous_le_plafond(self):
        n = notes([i / 100 for i in range(100)], [0.97, 0.955, 0.5])
        s = seuil_calibre(n, 0.04)
        self.assertEqual(s, 0.951)
        self.assertEqual(taux(n, s), {"fausses_alertes": 0.04, "reperees": 2 / 3})
        self.assertGreater(taux(n, s - 0.001)["fausses_alertes"], 0.04)

    def test_ex_aequo_restent_sous_le_plafond(self):
        n = notes([0.6] * 10 + [0.1] * 90)
        self.assertEqual(taux(n, seuil_calibre(n, 0.05))["fausses_alertes"], 0)

    def test_plancher(self):
        self.assertEqual(seuil_calibre(notes([0.01] * 50), 0.04), PLANCHER)

    def test_sans_phrase_sans_probleme(self):
        self.assertEqual(seuil_calibre(notes([], [0.9])), 0.5)

    def test_un_pli_ne_regle_pas_son_propre_seuil(self):
        plis = [notes([0.4] * 10) for _ in range(5)] + [notes([0.7] * 10) for _ in range(5)]
        plis[0] = notes([0.9] * 10)
        s = seuils_croises(plis, 0.0)
        self.assertEqual(s[0], 0.401)
        self.assertEqual(s[1:5], [0.901] * 4)
        self.assertEqual(s[5:], [0.701] * 5)


class Raisons(unittest.TestCase):
    NOTES = [[0.9, [[0.8, True], [0.6, True]]], [0.9, [[0.5, True], [0.45, False]]], [0.9, [[0.4, False], [0.35, False]]], [0.1, [[0.95, False]]]]

    def test_phrase_non_coloree_ignoree(self):
        self.assertEqual(justesse(self.NOTES, 0.5, 0.7), (1.0, 1))

    def test_plus_bas_seuil_encore_assez_juste(self):
        s = seuil_des_raisons(self.NOTES, 0.5, 0.75)
        self.assertEqual(s, 0.41)
        self.assertEqual(justesse(self.NOTES, 0.5, s), (0.75, 4))

    def test_seules_les_raisons_changent(self):
        m = {"tetes": {n: {"seuil": 0.5} for n in ("rouge", "A1", "H1", "G1", "P1", "fam:A")}}
        self.assertEqual({n for n, t in raisons_au_seuil(m, 0.4)["tetes"].items() if t["seuil"] == 0.4}, {"A1"})


if __name__ == "__main__":
    unittest.main()
