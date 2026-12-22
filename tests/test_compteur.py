import sqlite3
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

from serveur.compteur import BudgetEpuise, Compteur, QuotaAtteint

SECRET = b"secret-de-test"


class CompteurTest(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.addCleanup(d.cleanup)
        self.chemin = Path(d.name) / "base.sqlite"
        self.heure = datetime(2026, 12, 22, 12, tzinfo=timezone.utc)

    def compteur(self, sonnet=5_000_000, sol=5_000_000, quota=3):
        return Compteur(self.chemin, SECRET, {"sonnet": sonnet, "sol": sol}, quota, maintenant=lambda: self.heure)

    def test_cinquante_simultanes_ne_depassent_pas(self):
        c = self.compteur(sonnet=1_000_000)

        def essai(i):
            try:
                c.reserver(f"10.0.0.{i}", "sonnet", 60_000)
                return 1
            except BudgetEpuise:
                return 0
        with ThreadPoolExecutor(50) as fils:
            self.assertEqual(sum(fils.map(essai, range(50))), 16)
        self.assertEqual(c.depense("sonnet"), 960_000)

    def test_quota_simultane_d_une_adresse(self):
        c = self.compteur()

        def essai(_):
            try:
                c.reserver("10.0.0.1", "sonnet", 10)
                return 1
            except QuotaAtteint:
                return 0
        with ThreadPoolExecutor(20) as fils:
            self.assertEqual(sum(fils.map(essai, range(20))), 3)

    def test_quatrieme_avis_refuse(self):
        c = self.compteur()
        for reste in (2, 1, 0):
            c.regler(c.reserver("1.2.3.4", "sonnet", 100), "sonnet", 40)
            self.assertEqual(c.etat("1.2.3.4", {"sonnet": 100, "sol": 100}), {"restants": reste, "budget": True})
        with self.assertRaises(QuotaAtteint):
            c.reserver("1.2.3.4", "sonnet", 100)
        c.reserver("1.2.3.5", "sonnet", 100)

    def test_regler_remplace_la_reservation(self):
        c = self.compteur()
        a = c.reserver("1.2.3.4", "sonnet", 100)
        self.assertEqual(c.depense("sonnet"), 100)
        c.regler(a, "sonnet", 40)
        self.assertEqual(c.depense("sonnet"), 40)

    def test_second_fournisseur_sans_nouvelle_place(self):
        c = self.compteur()
        a = c.reserver("1.2.3.4", "sonnet", 100)
        self.assertEqual(c.reserver("1.2.3.4", "sol", 100, avis=a), a)
        self.assertEqual(c.etat("1.2.3.4", {"sonnet": 1})["restants"], 2)
        self.assertEqual((c.depense("sonnet"), c.depense("sol")), (100, 100))

    def test_budget_refuse_sans_prendre_de_place(self):
        c = self.compteur(sonnet=50)
        with self.assertRaises(BudgetEpuise):
            c.reserver("1.2.3.4", "sonnet", 100)
        self.assertEqual(c.etat("1.2.3.4", {"sonnet": 100, "sol": 100}), {"restants": 3, "budget": True})
        self.assertFalse(self.compteur(sonnet=50, sol=50).etat("1.2.3.4", {"sonnet": 100, "sol": 100})["budget"])

    def test_echec_rend_la_place_mais_garde_le_cout(self):
        c = self.compteur()
        c.echouer(c.reserver("1.2.3.4", "sonnet", 100))
        self.assertEqual(c.etat("1.2.3.4", {"sonnet": 1})["restants"], 3)
        self.assertEqual(c.depense("sonnet"), 100)

    def test_reservation_gardee_apres_redemarrage(self):
        self.compteur().reserver("1.2.3.4", "sonnet", 100)
        c = self.compteur()
        c.purger()
        self.assertEqual(c.depense("sonnet"), 100)
        self.assertEqual(c.etat("1.2.3.4", {"sonnet": 1})["restants"], 2)

    def test_changement_de_mois_utc(self):
        self.heure = datetime(2026, 12, 31, 23, 59, tzinfo=timezone.utc)
        c = self.compteur(quota=1)
        a = c.reserver("1.2.3.4", "sonnet", 100)
        self.heure = datetime(2027, 1, 1, 0, 0, tzinfo=timezone.utc)
        self.assertEqual(c.etat("1.2.3.4", {"sonnet": 1})["restants"], 1)
        self.assertEqual(c.depense("sonnet"), 0)
        c.regler(a, "sonnet", 40)  # l'appel parti en décembre reste compté en décembre
        self.assertEqual((c.depense("sonnet"), c.depense("sonnet", "2026-12")), (0, 40))

    def test_ip_jamais_en_clair(self):
        c = self.compteur()
        c.reserver("203.0.113.77", "sonnet", 100)
        octets = b"".join(p.read_bytes() for p in self.chemin.parent.iterdir())
        self.assertNotIn(b"203.0.113", octets)

    def test_ipv6_meme_64(self):
        c = self.compteur(quota=1)
        c.reserver("2001:db8:1:2::1", "sonnet", 1)
        with self.assertRaises(QuotaAtteint):
            c.reserver("2001:db8:1:2:ffff::9", "sonnet", 1)
        c.reserver("2001:db8:1:3::1", "sonnet", 1)
        c.reserver("198.51.100.4", "sonnet", 1)
        with self.assertRaises(QuotaAtteint):
            c.reserver("::ffff:198.51.100.4", "sonnet", 1)

    def test_purge_efface_les_empreintes_du_mois_passe(self):
        c = self.compteur()
        c.regler(c.reserver("1.2.3.4", "sonnet", 100), "sonnet", 40)
        self.heure = datetime(2027, 1, 2, tzinfo=timezone.utc)
        c.reserver("1.2.3.4", "sonnet", 100)
        c.purger()
        with sqlite3.connect(self.chemin) as b:
            mois = [m for m, in b.execute("SELECT mois FROM avis WHERE empreinte IS NOT NULL")]
        b.close()
        self.assertEqual(mois, ["2027-01"])
        self.assertEqual(c.depense("sonnet", "2026-12"), 40)

    def test_evenements(self):
        c = self.compteur()
        c.compter("exemple")
        c.compter("exemple")
        self.assertEqual(c.evenements(), {"exemple": 2})
        with self.assertRaises(ValueError):
            c.compter("autre")


if __name__ == "__main__":
    unittest.main()
