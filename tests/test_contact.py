import unittest
from urllib.parse import urlencode

from serveur.contact import MessageInvalide, lire_message

DE, A = "formulaire@example.test", "destinataire@example.test"


def lire(**champs):
    return lire_message(urlencode({"message": "Bonjour", **champs}).encode(), DE, A)


class Contact(unittest.TestCase):
    def test_message_simple(self):
        m = lire()
        self.assertEqual(m["Subject"], "Le pèse-mots · Contact général")
        self.assertEqual(m["From"].addresses[0].display_name, "Le pèse-mots")
        self.assertTrue(m.as_bytes().isascii())  # l'accent passe par un relais ordinaire
        self.assertEqual((str(m["To"]), m["From"].addresses[0].addr_spec), (A, DE))
        self.assertNotIn("Reply-To", m)
        self.assertEqual(m.get_content().strip(), "Bonjour")

    def test_sujet_et_reponse(self):
        m = lire(sujet="Données personnelles", email="visiteur@example.test", site="")
        self.assertEqual(m["Subject"], "Le pèse-mots · Données personnelles")
        self.assertEqual(str(m["Reply-To"]), "visiteur@example.test")

    def test_espaces_insecables(self):
        self.assertEqual(lire(sujet="Une question\u00a0?\u202f!")["Subject"], "Le pèse-mots · Une question ? !")

    def test_refus(self):
        for nom, champs in {
            "leurre": {"site": "http://spam.test"},
            "sujet sur deux lignes": {"sujet": "a\nBcc: x@example.test"},
            "sujet long": {"sujet": "a" * 121},
            "message vide": {"message": "  "},
            "message long": {"message": "a" * 4001},
            "adresse invalide": {"email": "pas une adresse"},
            "adresse sur deux lignes": {"email": "a@example.test\nBcc: x@example.test"},
            "champ inconnu": {"cours": "x"},
        }.items():
            with self.subTest(nom), self.assertRaises(MessageInvalide):
                lire(**champs)
        with self.assertRaises(MessageInvalide):
            lire_message(b"message=a&message=b", DE, A)
        with self.assertRaises(MessageInvalide):
            lire_message(b"message=%ff", DE, A)

    def test_longueurs_limites(self):
        lire(sujet="a" * 120, message="a" * 4000)
        lire(message="a\r\n" * 2000)  # les retours à la ligne du navigateur comptent pour un caractère


if __name__ == "__main__":
    unittest.main()
