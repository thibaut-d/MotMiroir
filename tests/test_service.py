import contextlib
import http.client
import io
import json
import os
import smtplib
import socket
import tempfile
import threading
import time
import unittest
from unittest import mock
from pathlib import Path
from urllib.parse import urlencode

from serveur.compteur import Compteur
from serveur.fournisseurs import Simule, clients
from serveur.phrases import Phrases
from serveur.propositions import Propositions, charger_phrases
from serveur.service import creer_serveur, lire_reglages, ouvrir_propositions

ORIGINE = "https://motmiroir.example.test"
TEMOIN = "phrase-temoin-7431"


def demande(texte=TEMOIN):
    return json.dumps({"registre": "proche", "phrases": [{"n": 1, "texte": texte, "signale": []}]},
                      ensure_ascii=False).encode()  # comme JSON.stringify


class Lent(Simule):
    def __init__(self):
        super().__init__()
        self.en_cours = self.maximum = 0
        self.verrou, self.huit = threading.Lock(), threading.Event()

    def appeler(self, d):
        with self.verrou:
            self.en_cours += 1
            self.maximum = max(self.maximum, self.en_cours)
            if self.en_cours == 8:
                self.huit.set()
        self.huit.wait(5)  # huit ensemble, même sur une machine chargée
        time.sleep(0.2)  # laisse à un neuvième le temps d'entrer
        with self.verrou:
            self.en_cours -= 1
        return super().appeler(d)


class Plante(Simule):
    def appeler(self, d):
        raise RuntimeError(d["phrases"][0]["texte"])


class Service(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.addCleanup(d.cleanup)
        self.dossier = Path(d.name)
        self.recus = []
        self.demarrer([Simule()])

    def demarrer(self, fournisseurs, quota=3, envoyer=None):
        if hasattr(self, "serveur"):
            self.arreter()
        self.compteur = Compteur(self.dossier / "b.sqlite", b"s", {"simule": 0}, quota)
        self.serveur = creer_serveur(0, self.compteur, fournisseurs, envoyer or self.recus.append, ORIGINE,
                                     "de@example.test", "a@example.test", hote="127.0.0.1",
                                     propositions=Propositions(self.dossier / "propositions.sqlite"),
                                     phrases_proposees=Phrases(self.dossier / "propositions.sqlite"))
        threading.Thread(target=self.serveur.serve_forever, daemon=True).start()

    def arreter(self):
        self.serveur.shutdown()
        self.serveur.server_close()

    def tearDown(self):
        self.arreter()

    def appel(self, methode, chemin, corps=None, ip="192.0.2.1", origine=ORIGINE, genre="application/json", **plus):
        c = http.client.HTTPConnection("127.0.0.1", self.serveur.server_port, timeout=20)
        try:
            entetes = {k: v for k, v in {"Origin": origine, "X-MotMiroir-IP": ip, "Content-Type": genre, **plus}.items()
                       if v is not None}
            c.request(methode, chemin, corps, entetes)
            r = c.getresponse()
            texte = r.read().decode()
            self.entetes = r.headers
            return r.status, json.loads(texte) if r.headers.get_content_type() == "application/json" else texte
        finally:
            c.close()

    def avis(self, corps=None, **plus):
        return self.appel("POST", "/api/avis", demande() if corps is None else corps, **plus)

    def test_avis(self):
        code, r = self.avis()
        self.assertEqual(code, 200)
        self.assertEqual((r["source"], r["phrases"][0]["verdict"]), ("simule", "rien"))
        self.assertEqual(self.entetes["Cache-Control"], "no-store")
        self.assertEqual(self.appel("GET", "/api/etat")[1], {"restants": 2, "budget": True, "simule": True})

    def test_refus(self):
        self.assertEqual(self.avis("{")[0], 400)
        self.assertEqual(self.avis(ip=None)[0], 400)
        self.assertEqual(self.avis(ip="n'importe quoi")[0], 400)
        self.assertEqual(self.avis(ip=None, **{"X-Forwarded-For": "192.0.2.1"})[0], 400)
        self.assertEqual(self.avis(origine="https://ailleurs.test")[0], 403)
        self.assertEqual(self.avis(origine=None)[0], 403)
        self.assertEqual(self.avis(genre="text/plain")[0], 415)
        self.assertEqual(self.avis("a" * 16_385)[0], 413)
        self.assertEqual(self.appel("GET", "/api/autre")[0], 404)
        self.assertEqual(self.appel("POST", "/api/etat", "{}")[0], 404)
        self.assertEqual(self.appel("GET", "/api/etat", ip=None)[0], 400)

    def refus_brut(self, chemin, corps, delai):
        """Envoie les en-têtes, puis le corps après `delai` secondes (jamais si None) ; rend la réponse entière."""
        with socket.create_connection(("127.0.0.1", self.serveur.server_port), timeout=6) as s:
            s.sendall((f"POST {chemin} HTTP/1.1\r\nHost: x\r\nX-MotMiroir-IP: 192.0.2.1\r\nOrigin: https://ailleurs.test\r\n"
                       f"Content-Type: application/json\r\nContent-Length: {len(corps)}\r\n\r\n").encode())
            if delai is not None:
                time.sleep(delai)
                s.sendall(corps)
                time.sleep(0.2)
            return b"".join(iter(lambda: s.recv(4096), b""))

    def test_refus_sans_couper_la_connexion(self):
        # Le corps arrive après le refus : la réponse doit tout de même parvenir au visiteur.
        for chemin in ("/api/avis", "/contact/envoyer"):
            with self.subTest(chemin):
                self.assertIn(b" 403 ", self.refus_brut(chemin, b"a" * 20_000, 0.2).split(b"\r\n")[0])

    def test_refus_sans_attendre_un_corps_absent(self):
        debut = time.monotonic()
        self.assertIn(b" 403 ", self.refus_brut("/api/avis", b"a" * 20_000, None))
        self.assertLess(time.monotonic() - debut, 3)

    def proposition(self, **plus):
        phrase = next(iter(charger_phrases()["phrases"]))
        return json.dumps({"cle": "a" * 32, "version": "v1", "phrase": phrase, "avis": "remarque", "criteres": {}, "atouts": {},
                           "remarque": TEMOIN, "pseudonyme": "", "site": "", **plus})

    def test_proposition(self):
        def envoyer(corps, **plus):
            return self.appel("POST", "/api/proposition", corps, **plus)
        with contextlib.redirect_stderr(io.StringIO()) as journal:
            self.assertEqual(envoyer(self.proposition()), (200, {"numero": 1}))
            self.assertEqual(envoyer(self.proposition()), (200, {"numero": 1}))  # renvoi
            self.assertEqual(envoyer(self.proposition(version="v0")), (409, {"raison": "version"}))
            self.assertEqual(envoyer(self.proposition(phrase="0-1")), (400, {"raison": "proposition"}))
            self.assertEqual(envoyer("a" * 8_193)[0], 413)
            self.assertEqual(envoyer(self.proposition(), origine="https://ailleurs.test")[0], 403)
            self.assertEqual(envoyer(self.proposition(remarque="é" * 1000, cle="b" * 32))[0], 200)
        self.assertEqual([p["remarque"][:3] for p in self.serveur.propositions.lister()], [TEMOIN[:3], "ééé"])
        self.assertNotIn(b"192.0.2.1", (self.dossier / "propositions.sqlite").read_bytes())
        self.assertNotIn(TEMOIN, journal.getvalue())

    def test_phrases(self):
        code = "c" * 32
        def poster(chemin, corps, **plus):
            return self.appel("POST", chemin, json.dumps(corps, ensure_ascii=False).encode(), **plus)  # comme un navigateur
        def phrase(**plus):
            return {"cle": "a" * 32, "suivi": code, "texte": TEMOIN, "registre": "proche", "situation": "", "ressenti": "blesse",
                    "pseudonyme": "", "site": "", **plus}
        with contextlib.redirect_stderr(io.StringIO()) as journal:
            self.assertEqual(poster("/api/phrase", phrase()), (200, {"numero": 1, "statut": "a_relire"}))
            self.assertEqual(poster("/api/phrase", phrase()), (200, {"numero": 1, "statut": "a_relire"}))
            self.assertEqual(poster("/api/phrase", phrase(cle="b" * 32, texte="je vais te tuer " + TEMOIN))[1]["statut"], "quarantaine")
            self.assertEqual(poster("/api/phrase", phrase(texte="")), (400, {"raison": "phrase"}))
            self.assertEqual(poster("/api/phrase", phrase(), origine="https://ailleurs.test")[0], 403)
            self.assertEqual(poster("/api/phrase", phrase(cle="d" * 32, texte="😀" * 1500))[0], 200)
            suivies = poster("/api/suivi", {"suivi": code})[1]["phrases"]
            self.assertEqual([(p["numero"], p["statut"]) for p in suivies], [(3, "a_relire"), (2, "quarantaine"), (1, "a_relire")])
            self.assertEqual(poster("/api/suivi", {"suivi": "d" * 32}), (200, {"phrases": []}))
            self.assertEqual(poster("/api/suivi", {"suivi": "x"})[0], 400)
            self.assertEqual(self.appel("GET", "/api/phrases"), (200, {"phrases": []}))
            self.assertEqual(poster("/api/suivi/effacer", {"suivi": "d" * 32, "numero": 1}), (404, {"raison": "inconnue"}))
            self.assertEqual(poster("/api/suivi/effacer", {"suivi": code, "numero": 1}), (200, {"numero": 1}))
            for _ in range(120):  # des envois illisibles n'épuisent pas la limite commune
                self.assertEqual(poster("/api/phrase", {})[0], 400)
            self.serveur.limite_jour.max_adresse = 1
            self.assertEqual(poster("/api/phrase", phrase(cle="e" * 32)), (429, {"raison": "jour"}))
            self.assertEqual(poster("/api/phrase", phrase(cle="e" * 32), ip="192.0.2.9")[0], 200)
            with mock.patch("serveur.phrases.PAR_JOUR", 1):
                self.assertEqual(poster("/api/phrase", phrase(cle="f" * 32), ip="192.0.2.8"), (503, {"raison": "pleine"}))
            self.serveur.phrases_proposees.chemin = self.dossier
            self.assertEqual(poster("/api/suivi", {"suivi": code}), (503, {"raison": "panne"}))
            self.assertEqual(self.appel("GET", "/api/phrases")[0], 503)
        self.assertNotIn(TEMOIN, journal.getvalue())
        self.assertNotIn(code, journal.getvalue())

    def test_proposition_en_panne(self):
        self.serveur.propositions.chemin = self.dossier  # un dossier n'est pas une base
        with contextlib.redirect_stderr(io.StringIO()) as journal:
            self.assertEqual(self.appel("POST", "/api/proposition", self.proposition()), (503, {"raison": "panne"}))
        self.assertNotIn(TEMOIN, journal.getvalue())

    def test_propositions_illisibles(self):
        abimee = self.dossier / "abimee.sqlite"
        abimee.write_bytes(b"pas une base" * 100)
        with contextlib.redirect_stderr(io.StringIO()) as journal:
            self.serveur.propositions = ouvrir_propositions(abimee)
            self.assertIsNone(self.serveur.propositions)
            self.assertEqual(self.appel("POST", "/api/proposition", self.proposition()), (503, {"raison": "panne"}))
        self.assertIn("propositions indisponibles", journal.getvalue())

    def test_demande_maximale_acceptee(self):
        self.assertEqual(self.avis(demande("😀" * 1500))[0], 200)

    def test_quota(self):
        for _ in range(3):
            self.assertEqual(self.avis()[0], 200)
        self.assertEqual(self.avis(), (429, {"raison": "quota"}))
        self.assertEqual(self.avis(ip="192.0.2.2")[0], 200)

    def test_cadence(self):
        self.demarrer([Simule()], quota=100)
        self.assertEqual([self.avis()[0] for _ in range(11)], [200] * 10 + [429])
        self.assertEqual(self.avis()[1], {"raison": "cadence"})

    def test_cadence_par_reseau_ipv6(self):
        self.demarrer([Simule()], quota=100)
        codes = [self.avis(ip=f"2001:db8:1:2::{i:x}")[0] for i in range(1, 12)]
        self.assertEqual(codes, [200] * 10 + [429])
        self.assertEqual([self.contact(ip=f"2001:db8:1:2::{i:x}")[0] for i in range(1, 5)], [200] * 3 + [429])
        self.assertEqual(self.contact(ip="2001:db8:1:3::1")[0], 200)

    def test_budget_et_panne(self):
        self.demarrer([])
        self.assertEqual(self.avis(), (503, {"raison": "budget"}))
        self.demarrer([Plante()])
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(self.avis(), (503, {"raison": "panne"}))

    def test_huit_appels_simultanes_au_plus(self):
        lent = Lent()
        self.demarrer([lent])
        codes = []
        fils = [threading.Thread(target=lambda i=i: codes.append(self.avis_direct(f"10.0.0.{i}"))) for i in range(20)]
        for f in fils:
            f.start()
        for f in fils:
            f.join()
        self.assertEqual(codes, [200] * 20)
        self.assertEqual(lent.maximum, 8)

    def avis_direct(self, ip):
        c = http.client.HTTPConnection("127.0.0.1", self.serveur.server_port, timeout=20)
        c.request("POST", "/api/avis", demande(),
                  {"Origin": ORIGINE, "X-MotMiroir-IP": ip, "Content-Type": "application/json"})
        r = c.getresponse()
        r.read()
        c.close()
        return r.status

    def test_aucune_trace_du_texte(self):
        journal = io.StringIO()
        with contextlib.redirect_stderr(journal), contextlib.redirect_stdout(journal):
            self.avis()
            self.demarrer([Plante()])
            self.avis()
            self.contact(message=TEMOIN)
            self.appel("GET", "/api/" + TEMOIN)
        self.assertNotIn("7431", journal.getvalue())
        self.assertNotIn("192.0.2.1", journal.getvalue())
        self.assertIn("RuntimeError", journal.getvalue())
        for f in self.dossier.iterdir():
            self.assertNotIn(b"7431", f.read_bytes())
            self.assertNotIn(b"192.0.2.1", f.read_bytes())

    def test_compte(self):
        self.assertEqual(self.appel("POST", "/api/compte", '{"evenement":"exemple"}')[0], 204)
        self.assertEqual(self.compteur.evenements(), {"exemple": 1})
        self.assertEqual(self.appel("POST", "/api/compte", '{"evenement":"avis"}')[0], 400)
        self.assertEqual(self.appel("POST", "/api/compte", '[]')[0], 400)

    def contact(self, ip="192.0.2.1", **champs):
        return self.appel("POST", "/contact/envoyer", urlencode({"message": "Bonjour", **champs}), ip=ip,
                          genre="application/x-www-form-urlencoded")

    def test_contact(self):
        code, page = self.contact(sujet="Essai")
        self.assertEqual(code, 200)
        self.assertIn("Votre message a été transmis", page)
        self.assertEqual(self.recus[0]["Subject"], "Le pèse-mots · Essai")
        self.assertEqual(self.contact(site="x")[0], 400)
        self.assertEqual(self.contact(message="")[0], 400)
        self.assertEqual(self.contact()[0], 429)
        self.assertEqual(self.contact(ip="192.0.2.2")[0], 200)
        self.assertEqual(len(self.recus), 2)

    def test_contact_relais_en_panne(self):
        def panne(_):
            raise smtplib.SMTPServerDisconnected
        self.demarrer([Simule()], envoyer=panne)
        self.assertEqual(self.contact()[0], 503)


class Reglages(unittest.TestCase):
    COMPLET = {"OPENAI_API_KEY": "b", "MOTMIROIR_SECRET": "c" * 32,
               "MOTMIROIR_ORIGINE": ORIGINE, "MOTMIROIR_BASE": "/x", "CONTACT_FROM": "a@b.test", "CONTACT_TO": "c@d.test",
               "CONTACT_SOCKET": "/run/s"}

    def test_valeurs_par_defaut(self):
        r = lire_reglages(self.COMPLET)
        self.assertEqual(r["budgets"], {"sonnet": 0, "sol": 10_000_000})
        self.assertEqual((r["quota"], r["simule"], r["destinataire"]), (3, False, "c@d.test"))

    def test_reglables(self):
        r = lire_reglages({**self.COMPLET, "MOTMIROIR_BUDGET_SONNET": "7.5", "MOTMIROIR_BUDGET_SOL": "2.5",
                           "MOTMIROIR_QUOTA": "5"})
        self.assertEqual(r["budgets"], {"sonnet": 7_500_000, "sol": 2_500_000})
        self.assertEqual(r["quota"], 5)

    def test_chaque_variable_est_exigee(self):
        for nom in self.COMPLET:
            with self.subTest(nom), self.assertRaisesRegex(SystemExit, nom):
                lire_reglages({**self.COMPLET, nom: ""})

    def test_claude_seulement_avec_sa_cle(self):
        for env, noms in (({"OPENAI_API_KEY": "b"}, ["sol"]),
                          ({"ANTHROPIC_API_KEY": "a", "OPENAI_API_KEY": "b"}, ["sonnet", "sol"])):
            with mock.patch.dict(os.environ, env):
                self.assertEqual([f.nom for f in clients(env)], noms)

    def test_simule_sans_cle(self):
        self.assertTrue(lire_reglages({"MOTMIROIR_SIMULE": "1"})["simule"])


if __name__ == "__main__":
    unittest.main()
