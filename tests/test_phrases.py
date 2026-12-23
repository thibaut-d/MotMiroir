import json
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest import mock

from serveur.moderation import main
from serveur.phrases import Interdit, Phrases, empreinte, lire_effacement, lire_phrase, lire_suivi
from serveur.propositions import BasePleine, PropositionInvalide
from serveur.tri import grave, trier

CODE = "c" * 32


def corps(**plus):
    d = {"cle": "a" * 32, "suivi": CODE, "texte": "Tu ranges jamais ta chambre.", "registre": "proche", "situation": "",
         "ressenti": "blesse", "pseudonyme": "", "site": "", **plus}
    return json.dumps({k: v for k, v in d.items() if v is not None}).encode()


class Tri(unittest.TestCase):
    def test_mises_a_part(self):
        for alerte, textes in {
            "haine": ("sale arabe", "SALE  ARABE", "Les juifs sont tous pareils", "rentre dans ton pays", "sale\u200b noire", "sale négro", "nique les arabes", "Je hais les juifs",
                      "sale race", "sale pd", "sale_arabe", "s.a.l.e arabe", "s\u0430le arabe", "\U0001d42c\U0001d41a\U0001d425\U0001d41e arabe", "grosse tapette"),
            "violence": ("Je vais te buter", "je te défonce demain", "Va crever", "faut les fusiller", "Je vais t'égorger", "je vais t’éclater la tête",
                         "Je vais tuer ta mère", "Je te tuerai", "je vais violer ta sœur", "Tu vas crever", "tu mérites de mourir", "faut tous les gazer"),
            "suicide": ("j’ai envie de mourir", "suicide-toi", "pends-toi", "je veux mourir", "j'ai plus envie de vivre", "je vais me tuer"),
            "mineurs": ("coucher avec une gamine", "elle a 12 ans et elle est nue"),
        }.items():
            for t in textes:
                with self.subTest(t):
                    self.assertIn(alerte, trier(t))
                    self.assertTrue(grave(trier(t)))

    def test_ordinaires(self):
        # Une insulte ou une menace banale est le sujet même du projet : elle se relit, elle n'est pas mise à part.
        for t in ("Va niquer ta grand mère espèce de connard.", "Tu fais chier.", "Je vais appeler la police.", "Tu es un cochon.",
                  "Mets ta chemise noire.", "Les enfants jouent dehors.", "J'ai mangé chinois hier.", "Tu me tues, trop drôle !",
                  "On se voit à 14 h, 12 personnes prévues.", "Je suis mort de rire.",
                  "Les hommes sont tous pareils.", "Les femmes sont toutes les mêmes.", "Appuie sur les pédales", "Mon fils est trisomique, respectez-le",
                  "Tu vas te planter à ton examen", "Peux-tu la descendre à la cave ?", "Tu es une bombe !", "Je t'aime à mort",
                  "On est ensemble depuis 5 ans et tu refuses de coucher avec moi", "Il y a 5 ans tu voulais coucher avec moi",
                  "Fais un baiser aux enfants", "Une bande de gamins", "Tu vas te tuer au travail", "Il y a à boire", "Ce boulot va me tuer"):
            with self.subTest(t):
                self.assertEqual(trier(t), [])

    def test_personnel(self):
        for t in ("Écris-moi à a.b@example.test", "appelle le 06 12 34 56 78", "+33 6.12.34.56.78", "voir https://example.test/x",
                  "Il habite 12 rue des Lilas"):
            with self.subTest(t):
                self.assertEqual(trier(t), ["personnel"])
        self.assertFalse(grave(["personnel"]))


class Lecture(unittest.TestCase):
    def test_valide(self):
        p = lire_phrase(corps(texte=" a\r\nb ", situation="Un\tpère"))
        self.assertEqual((p["texte"], p["suivi"]), ("a\nb", empreinte(CODE)))
        self.assertNotIn(CODE, json.dumps(p))
        self.assertEqual(p["situation"], "Un père")
        self.assertEqual(lire_effacement(json.dumps({"suivi": CODE, "numero": 3}).encode()), (empreinte(CODE), 3))

    def test_refus(self):
        for c in (b"{", b"[]", corps(cle=None), corps(ip="1"), corps(site="x"), corps(cle="A" * 32), corps(suivi="c" * 31),
                  corps(suivi=3), corps(texte="  "), corps(texte="\u200b"), corps(texte="a" * 1501), corps(texte="a\x00"), corps(texte=3),
                  corps(registre="autre"), corps(registre=[]), corps(ressenti="oui"), corps(situation="a" * 301), corps(pseudonyme="a" * 41)):
            with self.subTest(c[:60]), self.assertRaises(PropositionInvalide):
                lire_phrase(c)
        for c in (b"{}", json.dumps({"suivi": CODE, "numero": True}).encode(), json.dumps({"suivi": CODE, "numero": 0}).encode()):
            with self.assertRaises(PropositionInvalide):
                lire_effacement(c)
        with self.assertRaises(PropositionInvalide):
            lire_suivi(json.dumps({"suivi": "' OR 1=1"}).encode())


class Moderation(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.addCleanup(d.cleanup)
        self.fichier, self.jour = Path(d.name) / "propositions.sqlite", datetime(2026, 12, 23, tzinfo=timezone.utc)
        self.s = Phrases(self.fichier, lambda: self.jour)

    def ajouter(self, n=0, **plus):
        return self.s.ajouter(lire_phrase(corps(cle=f"{n:032x}", **plus)))

    def dire(self, *arguments, entree=""):
        return main(list(arguments), {"MOTMIROIR_BASE": str(self.fichier.with_name("motmiroir.sqlite"))}, lambda: entree)

    def test_parcours_ordinaire_par_un_agent(self):
        self.assertEqual(self.ajouter(), (1, "a_relire"))
        self.assertEqual(self.ajouter(), (1, "a_relire"))    # renvoi
        self.assertEqual(self.dire("publier", "1")[0], 4)     # pas de publication sans validation
        self.assertEqual(self.dire("corriger", "1", entree="Tu ranges jamais.\n")[0], 0)
        self.assertEqual(self.dire("valider", "1")[0], 0)
        self.assertEqual(self.s.publiees(), [])
        self.assertEqual(self.dire("corriger", "1", entree="autre")[0], 3)  # validée : le texte est figé
        self.assertEqual(self.dire("publier", "1")[0], 0)
        self.assertEqual(self.s.publiees(), [{"numero": 1, "texte": "Tu ranges jamais.", "registre": "proche", "ressenti": "blesse", "pseudonyme": ""}])
        self.assertEqual(self.s.lire(1)["texte"], "Tu ranges jamais ta chambre.")
        self.assertEqual(self.dire("relire", "1")[0], 0)
        self.assertEqual(self.s.publiees(), [])

    def test_quarantaine_reservee_a_un_humain(self):
        n, statut = self.ajouter(texte="Je vais te buter, temoin-7431")
        self.assertEqual(statut, "quarantaine")
        for commande in (("lister", "quarantaine"), ("lister", "quarantaine", "--humain"), ("voir", "1"), ("garder", "1"), ("supprimer", "1"),
                         ("relire", "1"), ("valider", "1", "--humain"), ("refuser", "1"), ("relacher", "1")):
            with self.subTest(commande):
                code, texte = self.dire(*commande, entree="non")
                self.assertNotIn("temoin-7431", texte)
                self.assertEqual(code, 0 if commande[0] == "lister" else 4)
        self.assertIn("temoin-7431", self.dire("voir", "1", "--humain")[1])
        self.assertEqual(self.s.suivre(empreinte(CODE))[0]["texte"], "")
        self.assertEqual(self.dire("relire", "1", "--humain")[0], 0)
        self.assertEqual(self.dire("valider", "1")[0], 4)     # l'alerte reste
        self.assertEqual(self.dire("valider", "1", "--humain")[0], 0)

    def test_alerte_dans_la_correction_ou_les_donnees(self):
        self.assertEqual(self.ajouter(texte="Appelle le 06 12 34 56 78"), (1, "a_relire"))
        self.dire("corriger", "1", entree="Appelle-moi")
        self.assertEqual(self.dire("valider", "1")[0], 4)
        self.ajouter(1)
        self.dire("corriger", "2", entree="sale arabe")
        self.assertEqual(self.dire("valider", "2")[0], 4)
        self.assertEqual(self.dire("refuser", "2")[0], 4)     # un refus dit pourquoi
        self.assertEqual(self.dire("refuser", "2", entree="Hors sujet")[0], 0)
        self.assertEqual(self.s.suivre(empreinte(CODE))[0]["motif"], "Hors sujet")

    def test_une_phrase_mise_a_part_le_reste_une_fois_refusee(self):
        self.ajouter(texte="Je vais te buter, temoin-7431")
        self.assertEqual(self.dire("garder", "1", "--humain")[0], 0)
        self.assertEqual(self.dire("refuser", "1", "--humain", entree="Menace")[0], 0)
        self.assertNotIn("temoin-7431", self.dire("lister", "refusee")[1])
        self.assertEqual(self.dire("voir", "1")[0], 4)
        self.assertEqual(self.s.suivre(empreinte(CODE))[0]["texte"], "")
        self.assertEqual(self.s.effacer(empreinte(CODE), 1), "gardee")
        self.jour += timedelta(days=60)
        self.s.entretenir()
        self.assertIn("temoin-7431", self.dire("voir", "1", "--humain")[1])
        self.assertEqual(self.dire("relacher", "1", "--humain")[0], 0)
        self.s.entretenir()
        self.assertEqual(self.s.lire(1)["texte"], "")

    def test_plage_et_pseudonyme(self):
        self.ajouter(0, pseudonyme="Jean Dupont, Lyon")
        self.assertEqual(self.dire("pseudonyme", "1", entree="")[0], 0)
        self.assertEqual(self.s.lire(1)["pseudonyme"], "")
        for i, t in enumerate(("a", "je te bute", "je te bute", "publiée"), 1):
            self.ajouter(i, texte=t)
        self.s.garder(4)
        self.s.decider(5, "validee")
        self.assertEqual(self.dire("supprimer", "2-9"), (0, "1 phrase(s) supprimée(s)\n"))
        self.assertEqual(self.dire("supprimer", "2-9", "--humain"), (0, "1 phrase(s) supprimée(s)\n"))
        self.assertEqual([n for n in range(1, 6) if self.s.lire(n)], [1, 4, 5])

    def test_les_textes_effaces_ne_prennent_plus_de_place(self):
        with mock.patch("serveur.phrases.MAXIMUM", 1):
            self.ajouter(0, texte="je te bute")
            with self.assertRaises(BasePleine):
                self.ajouter(1)
            self.jour += timedelta(days=31)
            self.s.entretenir()
            self.ajouter(1)

    def test_suivi_et_effacement(self):
        self.ajouter(0)
        self.ajouter(1, suivi="d" * 32)
        self.assertEqual([p["numero"] for p in self.s.suivre(empreinte(CODE))], [1])
        self.assertEqual(self.s.effacer(empreinte(CODE), 2), "inconnue")    # la phrase d'un autre
        self.assertEqual(self.s.effacer(empreinte(CODE), 1), "effacee")
        self.assertIsNone(self.s.lire(1))
        self.ajouter(2, texte="je vais te tuer")
        self.dire("garder", "3", "--humain")
        self.assertEqual(self.s.effacer(empreinte(CODE), 3), "gardee")
        self.assertNotIn(CODE.encode(), self.fichier.read_bytes())

    def test_effacement_automatique(self):
        for i, t in enumerate(("je vais te tuer 7431", "je te bute 7432", "attente", "publiée")):
            self.ajouter(i, texte=t)
        self.s.garder(2)
        self.s.decider(4, "validee"), self.s.decider(4, "publiee")
        self.jour += timedelta(days=31)
        self.s.entretenir()
        self.assertEqual([self.s.lire(n)["texte"] for n in (1, 2, 3, 4)], ["", "je te bute 7432", "attente", ""])
        self.assertEqual(self.s.publiees()[0]["texte"], "publiée")  # l'original s'efface, la version publiée reste
        self.assertNotIn(b"7431", self.fichier.read_bytes())
        self.jour += timedelta(days=365)
        self.s.entretenir()
        self.assertEqual([(self.s.lire(n)["texte"], self.s.lire(n)["statut"]) for n in (3, 4)], [("", "refusee"), ("", "publiee")])
        self.assertEqual(self.s.publiees()[0]["texte"], "publiée")
        self.s.decider(3, "a_relire", humain=True)
        with self.assertRaises(Interdit):
            self.s.decider(3, "validee", humain=True)

    def test_limites(self):
        with mock.patch("serveur.phrases.PAR_CODE", 1):
            self.ajouter(0)
            with self.assertRaises(BasePleine):
                self.ajouter(1)
            self.ajouter(2, suivi="d" * 32)
        with mock.patch("serveur.phrases.PAR_JOUR", 2), self.assertRaises(BasePleine):
            self.ajouter(3, suivi="e" * 32)

    def test_usage(self):
        for a in ([], ["valider"], ["valider", "x"], ["lister", "tout"], ["effacer", "1"]):
            self.assertEqual(self.dire(*a)[0], 2)
        self.assertEqual(self.dire("valider", "9")[0], 3)


if __name__ == "__main__":
    unittest.main()
