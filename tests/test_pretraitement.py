import unittest

from entrainement.pretraitement import emojis, mots, nettoyer, traits, traits_v2


class Mots(unittest.TestCase):
    def test_elisions_accents_minuscules(self):
        self.assertEqual(mots("L’autre m'a dit : ÉCOUTE"),
                         ["l'", "autre", "m'", "a", "dit", "ecoute"])

    def test_espace_insecable(self):
        self.assertEqual(nettoyer("Bonjour\u00a0!  Ça va ?"), "Bonjour ! Ça va ?")

    def test_qu_elide(self):
        self.assertEqual(mots("Qu'il vienne"), ["qu'", "il", "vienne"])


# Cas repris par le test de parité avec app/modele.js.
CAS = {
    "Nooon, trèèès bien": ["non", "tres", "bien"],
    "NOOOON": ["non"],
    "Louis XIII, chapitre III": ["<prenom>", "xiii", "chapitre", "iii"],
    "Tu es tjrs en retard, jms à l'heure": ["tu", "es", "toujours", "en", "retard", "jamais", "a", "l'", "heure"],
    "stp": ["s'", "il", "te", "plait"],
    "Karim arrive à 17h30": ["<prenom>", "arrive", "a", "<heure>"],
    "à 17 h, 8 heures ou 10:30": ["a", "<heure>", "<heure>", "ou", "<heure>"],
    "3 heureux": ["<nombre>", "heureux"],
    "le 3 mars ou le 12/03": ["le", "<date>", "ou", "le", "<date>"],
    "20 € et 1 000 euros": ["<somme>", "et", "<somme>"],
    "une rose sur la pierre": ["une", "rose", "sur", "la", "pierre"],
    "c bien": ["c", "bien"],
    "https://site.fr": ["https", "site", "fr"],
    "Il s'est marié hier": ["il", "s'", "est", "marie", "hier"],
    "Tu te maries, ma clémentine": ["tu", "te", "maries", "ma", "clementine"],
    "louis xiii, chapitre iii": ["<prenom>", "xiii", "chapitre", "iii"],
    "OUIIII MERCIII": ["oui", "merci"],
    "JAMAIIIS, TRÈÈÈS": ["jamais", "tres"],
    "24/7 et 1/2 heure": ["<nombre>", "<nombre>", "et", "<nombre>", "<heure>"],
    "10/10 !": ["<nombre>", "<nombre>"],
    "le 5/3/2026": ["le", "<date>"],
    "un partage 50/50": ["un", "partage", "<nombre>", "<nombre>"],
    "L’autre m'a dit : ÉCOUTE": ["l'", "autre", "m'", "a", "dit", "ecoute"],
}
EMOJIS = {
    "Super 😡": ["e:colere"], "ok :-)": ["e:sourire"], ":'(": ["e:tristesse"], "mdr": ["e:rire"],
    "xD": ["e:rire"], "🙄": ["e:agacement"], "❤️": ["e:affection"], "👍🏽": ["e:autre"],
    "🤷‍♀️ 🤦🏽‍♂️": ["e:agacement", "e:agacement"], "je t'aime <3": ["e:affection"], "<30 degrés": [],
    "bof :/": ["e:agacement"], "taxd": [], "https://site.fr": [],
}


class Version2(unittest.TestCase):
    def test_mots(self):
        for texte, attendu in CAS.items():
            with self.subTest(texte):
                self.assertEqual(mots(texte), attendu)

    def test_emojis(self):
        for texte, attendu in EMOJIS.items():
            with self.subTest(texte):
                self.assertEqual(emojis(texte), attendu)

    def test_chiffre_romain_n_est_pas_un_etirement(self):
        self.assertNotIn("t:etire", traits("Tu n'as pas lu le chapitre iii", "proche"))
        self.assertIn("t:etire", traits("ouiiii", "proche"))

    def test_jetons_sans_radical(self):
        t = traits("Karim, nooon 😡", "proche")
        for x in ("m:<prenom>", "s:<prenom>", "p:<prenom>_non", "t:etire", "e:colere"):
            self.assertIn(x, t)


class Traits(unittest.TestCase):
    def test_version_2_gardee_pour_les_anciennes_mesures(self):
        t = traits_v2("Karim, l'autre jour", "proche")
        for attendu in ("m:autre", "b:l'_autre", "c:aut", "r:proche"):
            self.assertIn(attendu, t)
        self.assertFalse([x for x in t if x.startswith(("c:<pr", "s:", "p:", "w:"))])

    def test_mots_radicaux_paires_triples_registre(self):
        t = traits("L'autre jour", "proche")
        for attendu in ("m:autre", "s:jour", "p:l'_autr", "w:l'_autre_jour", "r:proche"):
            self.assertIn(attendu, t)
        self.assertEqual(t, sorted(set(t)))

    def test_majuscules(self):
        self.assertIn("t:maj", traits("Tu ne m'ÉCOUTES jamais", "proche"))
        self.assertIn("t:maj", traits("NON MERCI", "proche"))
        self.assertNotIn("t:maj", traits("Je suis à la SNCF", "proche"))
        self.assertNotIn("t:maj", traits("Voyez avec les RH", "proche"))

    def test_mot_court_en_capitales(self):
        self.assertIn("t:maj", traits("C'est TU qui décides", "proche"))
        self.assertIn("t:maj", traits("Le dossier ne part PAS.", "proche"))
        self.assertNotIn("t:maj", traits("Voyez la CAF ou EDF.", "proche"))

    def test_lettres_etirees_et_melange(self):
        self.assertIn("t:etire", traits("Nooooon, pas ça", "proche"))
        self.assertNotIn("t:etire", traits("Il est 22 h, c'est fini", "proche"))
        self.assertNotIn("t:etire", traits("www.exemple.fr", "proche"))
        self.assertNotIn("t:etire", traits("Le chapitre III, Louis XIII", "formel"))
        self.assertIn("t:?!", traits("Tu plaisantes ?!", "proche"))
        self.assertIn("t:?!", traits("Quoi !?", "proche"))

    def test_ponctuation(self):
        t = traits("Vraiment ?? Non !!", "formel")
        self.assertIn("t:??", t)
        self.assertIn("t:!!", t)
        self.assertIn("t:?", t)
        self.assertIn("t:...", traits("Bon...", "formel"))
        self.assertIn("t:...", traits("Bon…", "formel"))

    def test_guillemets(self):
        self.assertIn("t:guil", traits("Il a dit « non »", "formel"))
        self.assertIn("t:guil", traits('Il a dit "non"', "formel"))

    def test_vide(self):
        self.assertEqual(traits("", "formel"), ["r:formel"])
        self.assertEqual(traits(" ... ", "proche"), ["r:proche", "t:..."])


if __name__ == "__main__":
    unittest.main()
