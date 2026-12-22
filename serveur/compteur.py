"""Budget mensuel, quota par adresse et compteurs anonymes, dans SQLite.

Montants en micro-dollars entiers. Une réservation compte comme dépensée jusqu'à
son règlement : un appel interrompu ou un redémarrage ne rend jamais d'argent.
"""
import hashlib
import hmac
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from ipaddress import ip_address, ip_network

EVENEMENTS = {"exemple", "avis_enregistre", "avis", "prompt_copie"}

TABLES = """
CREATE TABLE IF NOT EXISTS avis (id INTEGER PRIMARY KEY, mois TEXT NOT NULL, empreinte TEXT, compte INTEGER NOT NULL);
CREATE INDEX IF NOT EXISTS avis_quota ON avis (mois, empreinte);
CREATE TABLE IF NOT EXISTS appels (avis INTEGER NOT NULL, mois TEXT NOT NULL, fournisseur TEXT NOT NULL,
  cout INTEGER NOT NULL, PRIMARY KEY (avis, fournisseur));
CREATE INDEX IF NOT EXISTS appels_budget ON appels (mois, fournisseur);
CREATE TABLE IF NOT EXISTS evenements (mois TEXT NOT NULL, nom TEXT NOT NULL, nombre INTEGER NOT NULL,
  PRIMARY KEY (mois, nom));
"""


# Un avis raté mais facturé est rendu au visiteur ; au-delà, un seul visiteur viderait le budget de tous.
ECHECS_FACTURES_MAX = 3


def budgets(env):
    """Part mensuelle de chaque fournisseur, en micro-dollars. Claude n'en a une que si on la lui donne."""
    return {nom: round(float(env.get(f"MOTMIROIR_BUDGET_{nom.upper()}") or defaut) * 1_000_000)
            for nom, defaut in (("sonnet", 0), ("sol", 10))}


def reseau(ip):
    """Adresse à compter : une IPv4, ou le /64 d'une IPv6, dont un abonné dispose en général en entier."""
    a = ip_address(ip)
    a = getattr(a, "ipv4_mapped", None) or a
    return str(a if a.version == 4 else ip_network((a, 64), strict=False).network_address)


class QuotaAtteint(Exception):
    pass


class BudgetEpuise(Exception):
    pass


class Compteur:
    def __init__(self, chemin, secret, budgets, quota, maintenant=lambda: datetime.now(timezone.utc)):
        self.chemin, self.secret, self.budgets, self.quota = str(chemin), secret, budgets, quota
        self.maintenant = maintenant
        b = sqlite3.connect(self.chemin)
        try:
            b.execute("PRAGMA journal_mode=WAL")
            b.executescript(TABLES)
        finally:
            b.close()

    @contextmanager
    def _transaction(self):
        b = sqlite3.connect(self.chemin, timeout=10, isolation_level=None)
        try:
            b.execute("PRAGMA secure_delete=ON")
            b.execute("BEGIN IMMEDIATE")
            try:
                yield b
            except BaseException:
                b.execute("ROLLBACK")
                raise
            b.execute("COMMIT")
        finally:
            b.close()

    def _mois(self):
        return self.maintenant().astimezone(timezone.utc).strftime("%Y-%m")

    def _empreinte(self, ip, mois):
        return hmac.new(self.secret, f"{mois}|{reseau(ip)}".encode(), hashlib.sha256).hexdigest()

    def _restants(self, b, ip, mois):
        qui = (mois, self._empreinte(ip, mois))
        rates = b.execute("SELECT COUNT(*) FROM avis WHERE mois=? AND empreinte=? AND compte=0 AND "
                          "EXISTS (SELECT 1 FROM appels WHERE appels.avis=avis.id AND cout>0)", qui).fetchone()[0]
        if rates >= ECHECS_FACTURES_MAX:
            return 0
        utilises = b.execute("SELECT COUNT(*) FROM avis WHERE mois=? AND empreinte=? AND compte=1", qui).fetchone()[0]
        return max(0, self.quota - utilises)

    @staticmethod
    def _depense(b, fournisseur, mois):
        return b.execute("SELECT COALESCE(SUM(cout), 0) FROM appels WHERE mois=? AND fournisseur=?",
                         (mois, fournisseur)).fetchone()[0]

    def reserver(self, ip, fournisseur, cout_max, avis=None):
        mois = self._mois()
        with self._transaction() as b:
            if avis is None and self._restants(b, ip, mois) == 0:
                raise QuotaAtteint
            if self._depense(b, fournisseur, mois) + cout_max > self.budgets[fournisseur]:
                raise BudgetEpuise
            if avis is None:
                avis = b.execute("INSERT INTO avis (mois, empreinte, compte) VALUES (?, ?, 1)",
                                 (mois, self._empreinte(ip, mois))).lastrowid
            b.execute("INSERT INTO appels VALUES (?, ?, ?, ?)", (avis, mois, fournisseur, cout_max))
            return avis

    def regler(self, avis, fournisseur, cout_reel):
        with self._transaction() as b:
            b.execute("UPDATE appels SET cout=? WHERE avis=? AND fournisseur=?", (cout_reel, avis, fournisseur))

    def echouer(self, avis):
        with self._transaction() as b:
            b.execute("UPDATE avis SET compte=0 WHERE id=?", (avis,))

    def depense(self, fournisseur, mois=None):
        with self._transaction() as b:
            return self._depense(b, fournisseur, mois or self._mois())

    def etat(self, ip, cout_max):
        mois = self._mois()
        with self._transaction() as b:
            return {
                "restants": self._restants(b, ip, mois),
                "budget": any(self._depense(b, f, mois) + c <= self.budgets[f] for f, c in cout_max.items()),
            }

    def compter(self, evenement):
        if evenement not in EVENEMENTS:
            raise ValueError(evenement)
        with self._transaction() as b:
            b.execute("INSERT INTO evenements VALUES (?, ?, 1) ON CONFLICT (mois, nom) DO UPDATE SET nombre=nombre+1",
                      (self._mois(), evenement))

    def evenements(self, mois=None):
        with self._transaction() as b:
            return dict(b.execute("SELECT nom, nombre FROM evenements WHERE mois=?", (mois or self._mois(),)))

    def purger(self):
        """Efface les empreintes des mois passés ; les totaux restent."""
        with self._transaction() as b:
            b.execute("UPDATE avis SET empreinte=NULL WHERE mois<>? AND empreinte IS NOT NULL", (self._mois(),))
        b = sqlite3.connect(self.chemin, timeout=10)
        try:
            b.execute("PRAGMA wal_checkpoint(TRUNCATE)")  # sinon elles resteraient dans le journal
        finally:
            b.close()
