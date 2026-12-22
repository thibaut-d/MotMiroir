import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace as NS

import anthropic
import httpx2 as httpx
import openai

from serveur.compteur import Compteur
from serveur.consigne import SCHEMA, contenu, systeme
from serveur.fournisseurs import Indisponible, Simule, Sol, Sonnet, donner_avis

DEMANDE = {"registre": "proche", "phrases": [{"n": 1, "texte": "phrase-temoin-7431", "signale": ["B3"]}]}
BON = {"phrases": [{"n": 1, "verdict": "confirme", "criteres": ["B3"], "remarque": "Oui."}],
       "conseil": "Un conseil.", "alerte": "aucune"}
REQUETE = httpx.Request("POST", "https://exemple.test")


class Faux:
    """Client qui retient ses arguments et rend une réponse, ou lève une erreur."""
    def __init__(self, resultat):
        self.resultat, self.appels = resultat, []
        self.messages = self.responses = self

    def create(self, **args):
        self.appels.append(args)
        if isinstance(self.resultat, Exception):
            raise self.resultat
        return self.resultat


def message(texte=json.dumps(BON), fin="end_turn", entree=3000, sortie=500):
    return NS(stop_reason=fin, content=[NS(type="thinking", thinking=""), NS(type="text", text=texte)],
              usage=NS(input_tokens=entree, output_tokens=sortie, cache_creation_input_tokens=0,
                       cache_read_input_tokens=0))


def reponse(texte=json.dumps(BON), statut="completed", entree=3000, sortie=500):
    return NS(status=statut, output_text=texte,
              usage=NS(input_tokens=entree, output_tokens=sortie,
                       input_tokens_details=NS(cached_tokens=0, cache_write_tokens=0)))


class Fournisseurs(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.addCleanup(d.cleanup)
        self.chemin = Path(d.name) / "b.sqlite"
        self.c = self.compteur()

    def compteur(self, sonnet=5_000_000, sol=5_000_000):
        return Compteur(self.chemin, b"s", {"sonnet": sonnet, "sol": sol, "simule": 0}, 3)

    def avis(self, sonnet, sol, compteur=None):
        self.faux_sonnet, self.faux_sol = Faux(sonnet), Faux(sol)
        self.journal = io.StringIO()
        with contextlib.redirect_stderr(self.journal), contextlib.redirect_stdout(self.journal):
            return donner_avis(DEMANDE, "1.2.3.4", compteur or self.c,
                               [Sonnet(self.faux_sonnet), Sol(self.faux_sol)])

    def restants(self):
        return self.c.etat("1.2.3.4", {"sonnet": 0})["restants"]

    def test_arguments_sonnet(self):
        r = self.avis(message(), reponse())
        a, = self.faux_sonnet.appels
        self.assertEqual(self.faux_sol.appels, [])
        self.assertEqual(a["model"], "claude-sonnet-5-5")
        self.assertEqual(a["system"], systeme())
        self.assertEqual(a["messages"], [{"role": "user", "content": contenu(DEMANDE)}])
        self.assertEqual(a["output_config"], {"effort": "low", "format": {"type": "json_schema", "schema": SCHEMA}})
        self.assertEqual(a["max_tokens"], 4000)
        self.assertFalse({"temperature", "top_p", "thinking"} & set(a))
        self.assertEqual(r, {**BON, "modele": "Claude Sonnet 5.5", "source": "direct"})
        self.assertEqual(self.c.depense("sonnet"), 3000 * 2 + 500 * 10)
        self.assertEqual(self.c.evenements(), {"avis": 1})

    def test_arguments_sol(self):
        r = self.avis(anthropic.APIConnectionError(request=REQUETE), reponse())
        a, = self.faux_sol.appels
        self.assertEqual(a["model"], "gpt-6.1-sol")
        self.assertEqual((a["instructions"], a["input"]), (systeme(), contenu(DEMANDE)))
        self.assertEqual(a["reasoning"], {"effort": "low"})
        self.assertEqual(a["text"]["format"], {"type": "json_schema", "name": "avis", "schema": SCHEMA, "strict": True})
        self.assertIs(a["store"], False)
        self.assertEqual(a["max_output_tokens"], 4000)
        self.assertNotIn("temperature", a)
        self.assertEqual(r["modele"], "GPT-6.1 Sol")

    def test_sol_prend_le_relais(self):
        surcharge = anthropic.InternalServerError("x", response=httpx.Response(529, request=REQUETE), body=None)
        hors_schema = message(json.dumps({**BON, "phrases": []}))
        for cas in (surcharge, message(fin="refusal"), message(fin="max_tokens"), message("{pas du json"), hors_schema,
                    RuntimeError("imprévu")):
            with self.subTest(str(cas)[:40]):
                self.chemin = self.chemin.with_name(f"{id(cas)}.sqlite")
                self.c = self.compteur()
                self.assertEqual(self.avis(cas, reponse())["modele"], "GPT-6.1 Sol")
                self.assertEqual(self.restants(), 2)

    def test_part_de_sonnet_epuisee(self):
        self.c = self.compteur(sonnet=100)
        self.assertEqual(self.avis(message(), reponse())["modele"], "GPT-6.1 Sol")
        self.assertEqual(self.faux_sonnet.appels, [])

    def test_budgets_epuises(self):
        with self.assertRaises(Indisponible) as e:
            self.avis(message(), reponse(), self.compteur(100, 100))
        self.assertEqual(e.exception.raison, "budget")
        self.assertEqual(self.restants(), 3)

    def test_quota(self):
        for _ in range(3):
            self.avis(message(), reponse())
        with self.assertRaises(Indisponible) as e:
            self.avis(message(), reponse())
        self.assertEqual(e.exception.raison, "quota")
        self.assertEqual(self.faux_sonnet.appels, [])

    def test_panne_des_deux_rend_le_quota(self):
        with self.assertRaises(Indisponible) as e:
            self.avis(message(fin="refusal"), reponse(statut="incomplete"))
        self.assertEqual(e.exception.raison, "panne")
        self.assertEqual(self.restants(), 3)

    def test_echecs_factures_plafonnes(self):
        # Rendre la place sans limite laisserait un seul visiteur vider le budget de tous.
        for _ in range(3):
            with self.assertRaises(Indisponible) as e:
                self.avis(message(fin="max_tokens"), reponse(statut="incomplete"))
            self.assertEqual(e.exception.raison, "panne")
        self.assertEqual(self.restants(), 0)
        with self.assertRaises(Indisponible) as e:
            self.avis(message(), reponse())
        self.assertEqual(e.exception.raison, "quota")
        self.assertEqual(self.faux_sonnet.appels, [])

    def test_echecs_gratuits_non_comptes(self):
        refus = anthropic.RateLimitError("x", response=httpx.Response(429, request=REQUETE), body=None)
        refus_sol = openai.RateLimitError("x", response=httpx.Response(429, request=REQUETE), body=None)
        for _ in range(5):
            with self.assertRaises(Indisponible):
                self.avis(refus, refus_sol)
        self.assertEqual(self.restants(), 3)

    def test_erreur_du_serveur_garde_la_reservation(self):
        # 504 : la réponse a pu être produite, donc facturée. 529 : le modèle n'a pas tourné.
        for code, attendu in ((504, Sonnet(None).cout_max(DEMANDE)), (500, Sonnet(None).cout_max(DEMANDE)), (529, 0)):
            with self.subTest(code):
                self.chemin = self.chemin.with_name(f"e{code}.sqlite")
                self.c = self.compteur()
                self.avis(anthropic.InternalServerError("x", response=httpx.Response(code, request=REQUETE), body=None), reponse())
                self.assertEqual(self.c.depense("sonnet"), attendu)

    def test_reponse_coupee_comptee_au_cout_reel(self):
        self.avis(message(fin="max_tokens", sortie=4000), reponse())
        self.assertEqual(self.c.depense("sonnet"), 3000 * 2 + 4000 * 10)

    def test_delai_depasse_garde_la_reservation(self):
        self.avis(anthropic.APITimeoutError(request=REQUETE), reponse())
        self.assertEqual(self.c.depense("sonnet"), Sonnet(None).cout_max(DEMANDE))

    def test_erreur_http_coute_zero(self):
        self.avis(anthropic.RateLimitError("x", response=httpx.Response(429, request=REQUETE), body=None), reponse())
        self.assertEqual(self.c.depense("sonnet"), 0)
        with self.assertRaises(Indisponible):
            self.avis(message(fin="refusal"),
                      openai.RateLimitError("x", response=httpx.Response(429, request=REQUETE), body=None))

    def test_cout_max_couvre_le_cout_reel(self):
        longue = {"registre": "non_precise", "phrases": [{"n": 1, "texte": "😀" * 1500, "signale": []}]}
        octets = len((systeme() + contenu(longue) + json.dumps(SCHEMA)).encode())
        self.assertGreater(Sonnet(None).cout_max(longue), octets * 2 + 40_000)
        self.assertGreater(Sol(None).cout_max(longue), octets * 2.5 + 40_000)
        self.assertLess(Sol(None).cout_max(longue), 200_000)

    def test_cache_de_sol_compte(self):
        r = reponse(entree=3000, sortie=0)
        r.usage.input_tokens_details = NS(cached_tokens=1000, cache_write_tokens=1000)
        self.avis(message(fin="refusal"), r)
        self.assertEqual(self.c.depense("sol"), 1000 * 2 + 100 + 2500)

    def test_journal_sans_texte(self):
        self.avis(RuntimeError("phrase-temoin-7431"), reponse())
        self.assertNotIn("7431", self.journal.getvalue())
        self.assertIn("RuntimeError", self.journal.getvalue())

    def test_simule(self):
        r = donner_avis(DEMANDE, "1.2.3.4", self.c, [Simule()])
        self.assertEqual(r["source"], "simule")
        self.assertIn("simulé", r["conseil"])


if __name__ == "__main__":
    unittest.main()
