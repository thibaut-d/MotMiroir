"""Propositions des visiteurs sur la base d'apprentissage, dans leur propre base SQLite.

Aucune adresse n'est enregistrée. Une proposition reste privée jusqu'à la décision du porteur,
et une décision ne se change pas : l'historique doit rester lisible.
"""
import json
import sqlite3
import unicodedata
from contextlib import closing, contextmanager
from datetime import datetime, timedelta, timezone
from pathlib import Path

from serveur.consigne import CODES

PHRASES = Path(__file__).resolve().parent / "phrases.json"
ATOUTS = tuple(f"P{n}" for n in range(1, 8))
AVIS = ("accord", "autre", "remarque")
STATUTS = ("en_attente", "acceptee", "refusee")
CHAMPS = {"cle", "version", "phrase", "avis", "criteres", "atouts", "remarque", "pseudonyme", "site"}
REMARQUE_MAX, PSEUDONYME_MAX, MAXIMUM, PAR_JOUR = 1000, 40, 10_000, 1_000
# Caractères qui retournent le sens de lecture : invisibles, ils feraient lire autre chose que le texte reçu.
SENS = dict.fromkeys([0x061C, 0x200E, 0x200F, *range(0x202A, 0x202F), *range(0x2066, 0x206A)])
CONSERVATION = timedelta(days=365)
SAUVEGARDES = 7

TABLE = """
CREATE TABLE IF NOT EXISTS propositions (
  id INTEGER PRIMARY KEY AUTOINCREMENT, cle TEXT NOT NULL UNIQUE,
  version TEXT NOT NULL, phrase TEXT NOT NULL, texte TEXT NOT NULL, avant TEXT NOT NULL,
  avis TEXT NOT NULL CHECK (avis IN ('accord', 'autre', 'remarque')),
  apres TEXT NOT NULL, remarque TEXT NOT NULL, pseudonyme TEXT NOT NULL, recue_le TEXT NOT NULL,
  statut TEXT NOT NULL DEFAULT 'en_attente' CHECK (statut IN ('en_attente', 'acceptee', 'refusee')),
  motif TEXT NOT NULL DEFAULT '', decidee_le TEXT)
"""


class PropositionInvalide(ValueError):
    pass


class BasePleine(Exception):
    pass


def charger_phrases(chemin=PHRASES):
    return json.loads(Path(chemin).read_text(encoding="utf-8"))


def _exiger(condition, message):
    if not condition:
        raise PropositionInvalide(message)


def _texte(valeur, maximum, lignes):
    _exiger(isinstance(valeur, str), "texte")
    saut = "\n" if lignes else " "
    valeur = valeur.replace("\r\n", "\n").translate({**SENS, 0x2028: saut, 0x2029: saut}).strip()
    if not lignes:
        valeur = valeur.replace("\t", " ")
    _exiger(len(valeur) <= maximum, "longueur")
    permis = "\n\t" if lignes else ""
    _exiger(not any((ord(c) < 32 and c not in permis) or 127 <= ord(c) <= 159 or 0xD800 <= ord(c) <= 0xDFFF
                    for c in valeur), "caractère")
    # Des caractères invisibles seuls ne font pas un texte.
    return valeur if any(unicodedata.category(c)[0] in "LNPS" for c in valeur) else ""


def _notes(valeur, codes):
    _exiger(isinstance(valeur, dict) and all(c in codes and type(g) is int and 1 <= g <= 3
                                             for c, g in valeur.items()), "classement")
    return dict(sorted(valeur.items()))


def lire_proposition(corps, base):
    """Proposition validée, avec la phrase et l'annotation du moment, ou PropositionInvalide."""
    try:
        d = json.loads(corps.decode("utf-8"))
    except (ValueError, RecursionError):
        raise PropositionInvalide("JSON illisible") from None
    _exiger(isinstance(d, dict) and set(d) == CHAMPS, "champs")
    _exiger(d["site"] == "", "leurre")
    cle = _texte(d["cle"], 64, False)
    _exiger(len(cle) >= 16 and cle.isascii() and cle.replace("-", "").isalnum(), "clé")
    _exiger(d["version"] == base["version"], "version")
    _exiger(isinstance(d["phrase"], str) and d["phrase"] in base["phrases"], "phrase inconnue")
    _exiger(isinstance(d["avis"], str) and d["avis"] in AVIS, "avis")
    connue = base["phrases"][d["phrase"]]
    avant = {"criteres": connue["criteres"], "atouts": connue["atouts"]}
    apres = {"criteres": _notes(d["criteres"], CODES), "atouts": _notes(d["atouts"], ATOUTS)}
    remarque = _texte(d["remarque"], REMARQUE_MAX, True)
    if d["avis"] == "autre":
        _exiger(apres != {c: dict(sorted(v.items())) for c, v in avant.items()}, "classement identique")
    else:
        _exiger(apres == {"criteres": {}, "atouts": {}}, "classement inattendu")
        apres = avant
    _exiger(d["avis"] != "remarque" or remarque, "remarque vide")
    return {"cle": cle, "version": d["version"], "phrase": d["phrase"], "texte": connue["texte"], "avant": avant,
            "avis": d["avis"], "apres": apres, "remarque": remarque,
            "pseudonyme": _texte(d["pseudonyme"], PSEUDONYME_MAX, False)}


def _date(moment):
    return moment.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


class Base:
    """Une table du fichier SQLite, une transaction par opération."""
    TABLE = ""

    def __init__(self, chemin, maintenant=lambda: datetime.now(timezone.utc)):
        self.chemin, self.maintenant = Path(chemin), maintenant
        with self._transaction() as b:
            b.execute(self.TABLE)

    @contextmanager
    def _transaction(self):
        with closing(sqlite3.connect(self.chemin, timeout=10, isolation_level=None)) as b:
            b.row_factory = sqlite3.Row
            b.execute("PRAGMA secure_delete=ON")
            b.execute("BEGIN IMMEDIATE")
            try:
                yield b
            except BaseException:
                b.execute("ROLLBACK")
                raise
            b.execute("COMMIT")


class Propositions(Base):
    TABLE = TABLE

    def ajouter(self, p):
        """Numéro de la proposition. La même clé, renvoyée après une panne, ne crée pas de doublon."""
        with self._transaction() as b:
            deja = b.execute("SELECT id FROM propositions WHERE cle=?", (p["cle"],)).fetchone()
            if deja:
                return deja["id"]
            if b.execute("SELECT COUNT(*) FROM propositions WHERE statut='en_attente'").fetchone()[0] >= MAXIMUM:
                raise BasePleine
            hier = _date(self.maintenant() - timedelta(days=1))
            if b.execute("SELECT COUNT(*) FROM propositions WHERE recue_le>?", (hier,)).fetchone()[0] >= PAR_JOUR:
                raise BasePleine
            return b.execute(
                "INSERT INTO propositions (cle, version, phrase, texte, avant, avis, apres, remarque, pseudonyme, recue_le) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (p["cle"], p["version"], p["phrase"], p["texte"], json.dumps(p["avant"]), p["avis"],
                 json.dumps(p["apres"]), p["remarque"], p["pseudonyme"], _date(self.maintenant()))).lastrowid

    def lister(self, statut="en_attente"):
        with self._transaction() as b:
            lignes = [dict(x) for x in b.execute("SELECT * FROM propositions WHERE statut=? ORDER BY id", (statut,))]
        return [{**x, "avant": json.loads(x["avant"]), "apres": json.loads(x["apres"])} for x in lignes]

    def decider(self, numero, statut, motif=""):
        """Faux si le numéro est inconnu ou déjà décidé."""
        if statut not in STATUTS[1:]:
            raise ValueError(statut)
        with self._transaction() as b:
            return b.execute("UPDATE propositions SET statut=?, motif=?, decidee_le=? WHERE id=? AND statut='en_attente'",
                             (statut, motif, _date(self.maintenant()), numero)).rowcount == 1

    def supprimer(self, numero):
        """Pour un spam ou une demande d'effacement ; les copies quotidiennes l'oublient en sept jours."""
        with self._transaction() as b:
            return b.execute("DELETE FROM propositions WHERE id=?", (numero,)).rowcount == 1

    def supprimer_attente(self, debut, fin):
        """Vide une plage de propositions en attente, après un envoi massif ; les décisions restent."""
        with self._transaction() as b:
            return b.execute("DELETE FROM propositions WHERE id BETWEEN ? AND ? AND statut='en_attente'", (debut, fin)).rowcount

    def exporter(self):
        """Ce qui devient public : les propositions acceptées, sans clé ni motif."""
        noms = ("id", "version", "phrase", "avis", "avant", "apres", "remarque", "pseudonyme", "recue_le", "decidee_le")
        return [{n: p[n] for n in noms} for p in self.lister("acceptee")]

    def entretenir(self):
        """Efface les textes libres anciens, puis copie la base une fois par jour."""
        maintenant = self.maintenant()
        with self._transaction() as b:
            b.execute("UPDATE propositions SET remarque='', pseudonyme='', motif='' WHERE statut<>'acceptee' AND recue_le<? "
                      "AND (remarque<>'' OR pseudonyme<>'' OR motif<>'')", (_date(maintenant - CONSERVATION),))
        nom, dossier = self.chemin.stem, self.chemin.parent
        copie = dossier / f"{nom}-{maintenant.astimezone(timezone.utc):%Y-%m-%d}.sqlite"
        if not copie.exists():
            essai = copie.with_suffix(".tmp")  # une copie interrompue ne doit pas passer pour la bonne
            essai.unlink(missing_ok=True)
            with closing(sqlite3.connect(self.chemin, timeout=10)) as source, closing(sqlite3.connect(essai)) as but:
                source.backup(but)
            essai.replace(copie)
        for ancienne in sorted(dossier.glob(f"{nom}-????-??-??.sqlite"))[:-SAUVEGARDES]:
            ancienne.unlink()
