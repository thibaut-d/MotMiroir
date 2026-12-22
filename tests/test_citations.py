import unittest

from entrainement.citations import sans_citations
from entrainement.inference import analyser
from tests.test_inference import MODELE

RETIREES = {
    "Il m'a écrit « tu es nul » hier.": 'Il m\'a écrit "" hier.',
    'Le gardien m\'a dit : "vos enfants sont des sauvages".': 'Le gardien m\'a dit : "".',
    "« Tu es nul », m'a-t-elle répondu.": '"", m\'a-t-elle répondu.',
    "Il a DIT “tu es nul” puis “dégage”.": 'Il a DIT "" puis "dégage".',
    "J'ai reçu un message : « tu es nul ».": 'J\'ai reçu un message : "".',
    "À chaque fois tu réponds « on verra » et rien ne change.": 'À chaque fois tu réponds "" et rien ne change.',
    # Au moins quatre mots : verbe de parole inutile.
    "Mon oncle a grommelé « tu finiras seul comme ton père ».": 'Mon oncle a grommelé "".',
    "Avec son « tu n'es qu'une bonne à rien », elle m'a blessée.": 'Avec son "", elle m\'a blessée.',
}
GARDEES = (
    "Je te dis « tu es nul ».", "Je te l'ai déjà dit : « tu es nul ».", "« Tu es nul », je te l'ai écrit.",
    "Quel « génie » tu fais.", "« bénévole » ne veut pas dire « quand ça m'arrange »",
    "Ne me fais pas le coup du « j'avais pas vu ».", "Tu es nul.", "Il a dit « tu es nul",
    "Tu as tout dit. Quel « génie » !", "Je te préviens : « tu vas le regretter toute ta vie ».",
    "Quand je disais « tu es vraiment trop nul », je le pensais.", "Mon message disait « tu es vraiment trop nul ».",
    "« Tu es vraiment trop nul », je le maintiens.", "Tu parles de « bonne volonté » sans rien faire.",
)


class Citations(unittest.TestCase):
    def test_retirees(self):
        for texte, attendu in RETIREES.items():
            with self.subTest(texte):
                self.assertEqual(sans_citations(texte), attendu)

    def test_gardees(self):
        for texte in GARDEES:
            with self.subTest(texte):
                self.assertNotIn('""', sans_citations(texte))

    def test_analyse(self):
        self.assertEqual(analyser(MODELE, "Il m'a écrit « tu es nul ».", "proche")["teinte"], "aucune")
        self.assertEqual(analyser(MODELE, "Il m'a écrit « tu es nul ».", "proche", citations=False)["criteres"], {"A2": 3})
        self.assertEqual(analyser(MODELE, "T'es nul, tu m'as dit « bonjour ».", "proche")["criteres"], {"A2": 3})


if __name__ == "__main__":
    unittest.main()
