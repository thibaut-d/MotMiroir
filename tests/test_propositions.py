import json
import sqlite3
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest import mock

from serveur.propositions import (REMARQUE_MAX, SAUVEGARDES, BasePleine, PropositionInvalide, Propositions, charger_phrases,
                                  lire_proposition)
from serveur.relecture import main

BASE = {"version": "v1", "phrases": {"1-1": {"texte": "Tu es toujours en retard.", "criteres": {"B3": 2}, "atouts": {}}}}


def corps(**plus):
    d = {"cle": "a" * 32, "version": "v1", "phrase": "1-1", "avis": "accord", "criteres": {}, "atouts": {},
         "remarque": "", "pseudonyme": "", "site": "", **plus}
    return json.dumps({k: v for k, v in d.items() if v is not None}).encode()


def autre(**plus):
    return corps(**{"avis": "autre", "criteres": {"C1": 1}, **plus})


class Lecture(unittest.TestCase):
    def test_valides(self):
        p = lire_proposition(autre(atouts={"P1": 3}, remarque=" <b>Oui</b>\r\nmais ", pseudonyme="Zoé"), BASE)
        self.assertEqual(p["avant"], {"criteres": {"B3": 2}, "atouts": {}})
        self.assertEqual(p["apres"], {"criteres": {"C1": 1}, "atouts": {"P1": 3}})
        self.assertEqual((p["remarque"], p["texte"]), ("<b>Oui</b>\nmais", "Tu es toujours en retard."))
        self.assertEqual(lire_proposition(corps(), BASE)["apres"], p["avant"])
        self.assertEqual(lire_proposition(autre(criteres={}), BASE)["apres"], {"criteres": {}, "atouts": {}})

    def test_caracteres_invisibles(self):
        p = lire_proposition(corps(remarque="a\u2028b\u202ec 👩\u200d👧", pseudonyme="Z\u2029o\u202e"), BASE)
        self.assertEqual((p["remarque"], p["pseudonyme"]), ("a\nbc 👩\u200d👧", "Z o"))
        with self.assertRaises(PropositionInvalide):
            lire_proposition(corps(avis="remarque", remarque="\u200b\u202e"), BASE)

    def test_refus(self):
        for motif, c in {
            "JSON": b"{", "champs": corps(cle=None), "champs ": corps(ip="1"), "leurre": corps(site="x"),
            "version": corps(version="v0"), "phrase inconnue": corps(phrase="9-9"), "phrase inconnue ": corps(phrase=[]),
            "avis": corps(avis="oui"), "avis ": corps(avis=[]), "classement": autre(criteres={"Z9": 1}),
            "classement ": autre(criteres={"B3": 4}), "classement  ": autre(criteres={"B3": True}),
            "classement   ": autre(criteres=[]), "classement identique": autre(criteres={"B3": 2}),
            "classement inattendu": corps(criteres={"C1": 1}), "remarque vide": corps(avis="remarque", remarque="  "),
            "longueur": corps(remarque="a" * (REMARQUE_MAX + 1)), "longueur ": corps(pseudonyme="a" * 41),
            "caractère": corps(remarque="a\x00"), "caractère ": corps(pseudonyme="a\nb"),
            "caractère  ": corps(remarque="\ud800"), "clé": corps(cle="court"), "texte": corps(remarque=3),
        }.items():
            with self.subTest(motif), self.assertRaises(PropositionInvalide) as e:
                lire_proposition(c, BASE)
            self.assertIn(motif.strip(), str(e.exception))

    def test_test_gele_absent(self):
        base = Path(__file__).resolve().parent.parent / "donnees" / "v1" / "base.jsonl"
        messages = [json.loads(x) for x in base.read_text(encoding="utf-8").splitlines()]
        connues = {c.split("-")[0] for c in charger_phrases()["phrases"]}
        self.assertEqual(connues, {str(m["id"]) for m in messages if m["split"] != "test"})


class Stockage(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.addCleanup(d.cleanup)
        self.dossier, self.jour = Path(d.name), datetime(2026, 12, 23, tzinfo=timezone.utc)
        self.s = Propositions(self.dossier / "propositions.sqlite", lambda: self.jour)

    def ajouter(self, n=0, **plus):
        return self.s.ajouter(lire_proposition(autre(cle=f"{n:032d}", **plus), BASE))

    def test_renvoi_sans_doublon(self):
        self.assertEqual(self.ajouter(), self.ajouter())
        self.assertEqual(len(self.s.lister()), 1)

    def test_simultanes(self):
        with ThreadPoolExecutor(8) as t:
            numeros = list(t.map(self.ajouter, range(24)))
        self.assertEqual(len(set(numeros)), 24)
        with ThreadPoolExecutor(8) as t:
            faits = list(t.map(lambda s: self.s.decider(numeros[0], s), ["acceptee", "refusee"] * 4))
        self.assertEqual(faits.count(True), 1)

    def test_decision_definitive_et_export(self):
        n = self.ajouter(remarque="Pourquoi pas.", pseudonyme="Zoé")
        self.assertEqual(self.s.exporter(), [])
        self.assertTrue(self.s.decider(n, "acceptee", "juste"))
        self.assertFalse(self.s.decider(n, "refusee"))
        self.assertFalse(self.s.decider(99, "refusee"))
        (e,) = self.s.exporter()
        self.assertEqual((e["phrase"], e["avant"]["criteres"], e["apres"]["criteres"]), ("1-1", {"B3": 2}, {"C1": 1}))
        self.assertFalse({"cle", "motif", "statut"} & set(e))

    def test_entretien(self):
        garde, efface = self.ajouter(1, remarque="gardée"), self.ajouter(2, remarque="temoin-7431", pseudonyme="Zoé")
        self.s.decider(garde, "acceptee")
        for _ in range(SAUVEGARDES + 3):
            self.s.entretenir()
            self.s.entretenir()
            self.jour += timedelta(days=1)
        self.assertEqual(len(list(self.dossier.glob("propositions-*.sqlite"))), SAUVEGARDES)
        self.assertEqual(self.s.lister()[0]["remarque"], "temoin-7431")
        self.jour += timedelta(days=365)
        self.s.entretenir()
        (p,) = self.s.lister()
        self.assertEqual((p["id"], p["remarque"], p["pseudonyme"]), (efface, "", ""))
        self.assertEqual(self.s.exporter()[0]["remarque"], "gardée")
        self.assertNotIn(b"temoin-7431", (self.dossier / "propositions.sqlite").read_bytes())
        copie = sorted(self.dossier.glob("propositions-*.sqlite"))[-1]
        with closing(sqlite3.connect(copie)) as b:
            self.assertEqual(b.execute("SELECT COUNT(*) FROM propositions").fetchone()[0], 2)

    def test_envoi_massif(self):
        with mock.patch("serveur.propositions.PAR_JOUR", 3):
            for n in range(3):
                self.ajouter(n)
            self.assertRaises(BasePleine, self.ajouter, 3)
            self.assertEqual(self.ajouter(0), 1)  # un renvoi passe toujours
            self.jour += timedelta(days=1, seconds=1)
            self.ajouter(3)
        self.s.decider(2, "acceptee")
        env = {"MOTMIROIR_BASE": str(self.dossier / "motmiroir.sqlite")}
        self.assertEqual(main(["supprimer", "1-3"], env), (0, "2 supprimée(s)\n"))
        self.assertEqual([p["id"] for p in self.s.lister()], [4])
        self.assertEqual(len(self.s.exporter()), 1)

    def test_commandes(self):
        env = {"MOTMIROIR_BASE": str(self.dossier / "motmiroir.sqlite")}
        n = self.ajouter(remarque="ligne 1\nligne 2")
        code, texte = main(["lister"], env)
        self.assertEqual(code, 0)
        for attendu in ("1 en attente", "Tu es toujours en retard.", "actuel : B3 2", "proposé : C1 1", "ligne 1 / ligne 2"):
            self.assertIn(attendu, texte)
        self.assertEqual(main(["accepter", str(n)], env)[0], 0)
        self.assertEqual(main(["refuser", str(n), "trop", "tard"], env)[0], 3)
        self.assertEqual(json.loads(main(["exporter"], env)[1])["phrase"], "1-1")
        self.assertEqual(main(["supprimer", str(n)], env)[0], 0)
        for mauvais in ([], ["accepter"], ["accepter", "-1"], ["accepter", "9" * 30], ["effacer", "1"]):
            self.assertEqual(main(mauvais, env)[0], 2)


if __name__ == "__main__":
    unittest.main()
