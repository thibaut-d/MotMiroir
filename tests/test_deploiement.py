import copy
import gzip
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from outils.preparer_site import APP, demande_de, lire_js, preparer, verifier
from outils.servir_demo import CSP
from serveur.compteur import Compteur
from serveur.releve import budgets, releve

DEPLOY = Path(__file__).resolve().parent.parent / "deploy"
MESURES = {"cout_moyen": 0.01, "date": "2026-12-22", "appels": 10}


def complets():
    exemples = copy.deepcopy(lire_js(APP / "exemples.js"))
    for e in exemples:
        d = demande_de(e["texte"], e["registre"])
        e["avis"] = {"date": "2026-12-22", "modele": "Claude Sonnet 5.5", "demande": d, "reponse": {
            "phrases": [{"n": p["n"], "verdict": "confirme" if p["signale"] else "rien", "criteres": [], "remarque": ""}
                        for p in d["phrases"]], "conseil": "Un conseil.", "alerte": "aucune"}}
    return exemples


class Verifications(unittest.TestCase):
    def test_tout_est_pret(self):
        self.assertEqual(verifier(complets(), MESURES), [])

    def refuse(self, motif, exemples, mesures=MESURES):
        problemes = verifier(exemples, mesures)
        self.assertEqual(len(problemes), 1, problemes)
        self.assertIn(motif, problemes[0])

    def test_refus(self):
        e = complets()
        e[2]["avis"] = None
        self.refuse("voisin : pas d'avis enregistré", e)
        e = complets()
        e[0]["texte"] += " Merci."
        self.refuse("collegue : l'avis porte sur un autre texte", e)
        e = complets()
        e[1]["avis"]["reponse"]["phrases"].pop()
        self.refuse("couple : avis invalide", e)
        e = complets()
        e[1]["avis"]["modele"] = "réponse simulée"
        self.refuse("couple : avis simulé", e)
        self.refuse("coût moyen non mesuré", complets(), {**MESURES, "cout_moyen": None})

    def test_dossier_produit(self):
        with tempfile.TemporaryDirectory() as d:
            app, dist = Path(d) / "app", Path(d) / "dist"
            shutil.copytree(APP, app)
            sans = [{**e, "avis": None} for e in complets()]
            (app / "exemples.js").write_text(f"window.MOTMIROIR_EXEMPLES = {json.dumps(sans)};\n", encoding="utf-8")
            with self.assertRaises(SystemExit):
                preparer(app, dist)
            self.assertFalse(dist.exists())
            for nom, variable, valeur in (("exemples.js", "MOTMIROIR_EXEMPLES", complets()),
                                          ("mesures.js", "MOTMIROIR_MESURES", MESURES)):
                (app / nom).write_text(f"window.{variable} = {json.dumps(valeur)};\n", encoding="utf-8")
            preparer(app, dist)
            noms = {f.name for f in dist.iterdir()}
            self.assertLessEqual({"index.html", "methode.html", "contact.html", "modele-donnees.js", "second-avis.js"}, noms)
            for f in ("modele-donnees.js", "index.html"):
                self.assertEqual(gzip.decompress((dist / f"{f}.gz").read_bytes()), (dist / f).read_bytes())
            poids = sum((dist / f"{f}.gz").stat().st_size for f in ("modele-donnees.js", "lexiques.js"))
            self.assertEqual(round(poids / 1e6, 1), 1.5)  # le chiffre donné sur la page
            self.assertFalse({"parite.html", "parite-attendu.js"} & noms)


class SiteReel(unittest.TestCase):
    def test_exemples_et_mesures_du_depot(self):
        self.assertEqual(verifier(lire_js(APP / "exemples.js"), lire_js(APP / "mesures.js")), [])


class Installation(unittest.TestCase):
    def test_conteneur_durci(self):
        c = (DEPLOY / "compose.yml").read_text(encoding="utf-8")
        for attendu in ("read_only: true", "cap_drop: [ALL]", "no-new-privileges:true", "user: '65534:65534'"):
            self.assertIn(attendu, c)
        self.assertNotIn("ports:", c)

    def test_fichiers_secrets_ignores(self):
        for f in ("deploy/motmiroir.env", "deploy/.env", ".env"):
            self.assertEqual(subprocess.run(["git", "check-ignore", "-q", f], cwd=DEPLOY.parent).returncode, 0, f)

    def test_exemple_sans_valeur(self):
        for ligne in (DEPLOY / "motmiroir.env.example").read_text(encoding="utf-8").splitlines():
            self.assertRegex(ligne, r"^(#.*|[A-Z_]+=)$")

    def test_caddy(self):
        c = (DEPLOY / "motmiroir.caddy").read_text(encoding="utf-8")
        self.assertIn(CSP, c)
        self.assertEqual(len(re.findall(r"header_up X-MotMiroir-IP \{http\.request\.remote\.host\}", c)),
                         c.count("reverse_proxy"))
        self.assertIn("handle_errors", c)  # sinon les adresses des visiteurs iraient dans le journal des erreurs
        self.assertIn("precompressed gzip", c)
        self.assertIn("max_size 16384", c)
        self.assertIn("max_size 49152", c)

    def test_releve_leger(self):
        code = "import sys, serveur.releve; print({'anthropic', 'openai'} & set(sys.modules))"
        r = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, cwd=DEPLOY.parent)
        self.assertEqual(r.stdout.strip(), "set()", r.stderr)  # même conteneur que le service, 256 Mo en tout
        self.assertEqual(budgets({"MOTMIROIR_BUDGET_SOL": "2.5"}), {"sonnet": 0, "sol": 2_500_000})

    def test_variable_du_volume_retrouvee(self):
        self.assertIn("deploy/.env", (DEPLOY / "README.md").read_text(encoding="utf-8"))
        self.assertNotIn("export VOLUME", (DEPLOY / "README.md").read_text(encoding="utf-8"))

    def test_releve(self):
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
            c = Compteur(Path(d) / "b.sqlite", b"s", {"sonnet": 5_000_000, "sol": 5_000_000}, 3)
            c.reserver("192.0.2.1", "sonnet", 1_230_000)
            c.compter("avis")
            self.assertEqual(releve(c), "sonnet : 1.23 $ sur 5.00 $\nsol : 0.00 $ sur 5.00 $\navis : 1")
            c.budgets["sonnet"] = 0
            self.assertIn("sonnet : 1.23 $", releve(c))  # une dépense passée reste visible
            c = Compteur(Path(d) / "c.sqlite", b"s", {"sonnet": 0, "sol": 5_000_000}, 3)
            self.assertEqual(releve(c), "sol : 0.00 $ sur 5.00 $")


if __name__ == "__main__":
    unittest.main()
