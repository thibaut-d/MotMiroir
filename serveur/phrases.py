"""Phrases et messages proposés par les visiteurs : tri, modération, publication, suivi par code secret.

Le texte reçu n'est jamais modifié ; la version publiée est gardée à côté. Aucune adresse n'est
enregistrée, et le code de suivi n'est gardé que sous forme d'empreinte.
"""
import hashlib
import json
import re
from datetime import timedelta

from serveur.propositions import BasePleine, Base, _date, _exiger, _texte
from serveur.tri import grave, trier

CHAMPS = {"cle", "suivi", "texte", "registre", "situation", "ressenti", "pseudonyme", "site"}
REGISTRES = ("proche", "professionnel", "formel", "non_precise")
RESSENTIS = ("blesse", "passe", "incertain")
TEXTE_MAX, SITUATION_MAX, MOTIF_MAX = 1500, 300, 300
MAXIMUM, PAR_JOUR, PAR_CODE = 5_000, 300, 200
OUBLI, CONSERVATION = timedelta(days=30), timedelta(days=365)
STATUTS = ("a_relire", "quarantaine", "validee", "publiee", "refusee")
# (depuis, vers) : vrai si seul un humain peut le décider.
PASSAGES = {
    ("a_relire", "validee"): False, ("a_relire", "refusee"): False, ("a_relire", "quarantaine"): False,
    ("quarantaine", "a_relire"): True, ("quarantaine", "refusee"): True,
    ("validee", "publiee"): False, ("validee", "a_relire"): False, ("validee", "quarantaine"): False,
    ("publiee", "a_relire"): False, ("publiee", "quarantaine"): False, ("refusee", "a_relire"): True,
}

TABLE = """
CREATE TABLE IF NOT EXISTS phrases_proposees (
  id INTEGER PRIMARY KEY AUTOINCREMENT, cle TEXT NOT NULL UNIQUE, suivi TEXT NOT NULL,
  texte TEXT NOT NULL, registre TEXT NOT NULL, situation TEXT NOT NULL, ressenti TEXT NOT NULL, pseudonyme TEXT NOT NULL,
  alertes TEXT NOT NULL, corrige TEXT NOT NULL DEFAULT '',
  statut TEXT NOT NULL CHECK (statut IN ('a_relire', 'quarantaine', 'validee', 'publiee', 'refusee')),
  motif TEXT NOT NULL DEFAULT '', gardee INTEGER NOT NULL DEFAULT 0, isolee INTEGER NOT NULL DEFAULT 0, recue_le TEXT NOT NULL, change_le TEXT NOT NULL)
"""


class Interdit(Exception):
    """Décision réservée à un humain, ou passage impossible."""


def _lire(corps, champs):
    try:
        d = json.loads(corps.decode("utf-8"))
    except (ValueError, RecursionError):
        _exiger(False, "JSON illisible")
    _exiger(isinstance(d, dict) and set(d) == champs, "champs")
    return d


def empreinte(code):
    """Le code est tiré par le navigateur : 32 chiffres hexadécimaux, trop longs pour être devinés."""
    _exiger(isinstance(code, str) and re.fullmatch(r"[0-9a-f]{32}", code), "code")
    return hashlib.sha256(code.encode()).hexdigest()


def lire_phrase(corps):
    d = _lire(corps, CHAMPS)
    _exiger(d["site"] == "", "leurre")
    _exiger(isinstance(d["cle"], str) and re.fullmatch(r"[0-9a-f]{32}", d["cle"]), "clé")
    _exiger(isinstance(d["registre"], str) and d["registre"] in REGISTRES, "registre")
    _exiger(isinstance(d["ressenti"], str) and d["ressenti"] in RESSENTIS, "ressenti")
    p = {"cle": d["cle"], "suivi": empreinte(d["suivi"]), "texte": _texte(d["texte"], TEXTE_MAX, True),
         "registre": d["registre"], "situation": _texte(d["situation"], SITUATION_MAX, False), "ressenti": d["ressenti"],
         "pseudonyme": _texte(d["pseudonyme"], 40, False)}
    _exiger(p["texte"], "texte vide")
    return p


def lire_suivi(corps):
    return empreinte(_lire(corps, {"suivi"})["suivi"])


def lire_effacement(corps):
    d = _lire(corps, {"suivi", "numero"})
    _exiger(type(d["numero"]) is int and 0 < d["numero"] < 2**53, "numéro")
    return empreinte(d["suivi"]), d["numero"]


class Phrases(Base):
    TABLE = TABLE

    def ajouter(self, p):
        """(numéro, statut). La même clé, renvoyée après une panne, ne crée pas de doublon."""
        alertes = trier(p["texte"], p["situation"], p["pseudonyme"])
        statut, date = "quarantaine" if grave(alertes) else "a_relire", _date(self.maintenant())
        with self._transaction() as b:
            deja = b.execute("SELECT id, statut FROM phrases_proposees WHERE cle=?", (p["cle"],)).fetchone()
            if deja:
                return deja["id"], deja["statut"]
            hier = _date(self.maintenant() - timedelta(days=1))
            for requete, valeurs, limite in (
                    ("statut IN ('a_relire', 'quarantaine')", (), MAXIMUM), ("recue_le>?", (hier,), PAR_JOUR),
                    ("suivi=?", (p["suivi"],), PAR_CODE)):
                if b.execute(f"SELECT COUNT(*) FROM phrases_proposees WHERE {requete}", valeurs).fetchone()[0] >= limite:
                    raise BasePleine
            return b.execute(
                "INSERT INTO phrases_proposees (cle, suivi, texte, registre, situation, ressenti, pseudonyme, alertes, statut, "
                "isolee, recue_le, change_le) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (p["cle"], p["suivi"], p["texte"], p["registre"], p["situation"], p["ressenti"], p["pseudonyme"],
                 json.dumps(alertes), statut, statut == "quarantaine", date, date)).lastrowid, statut

    def _choisir(self, condition, valeurs, fin=""):
        with self._transaction() as b:
            lignes = b.execute(f"SELECT * FROM phrases_proposees WHERE {condition} ORDER BY id {fin}", valeurs).fetchall()
        return [{**dict(x), "alertes": json.loads(x["alertes"])} for x in lignes]

    def lister(self, statut):
        return self._choisir("statut=?", (statut,))

    def lire(self, numero):
        return next(iter(self._choisir("id=?", (numero,))), None)

    def corriger(self, numero, corrige):
        """Prépare la version à publier. Une phrase déjà validée ne change plus sans repasser en relecture."""
        corrige = _texte(corrige, TEXTE_MAX, True)
        _exiger(corrige, "texte vide")
        with self._transaction() as b:
            return b.execute("UPDATE phrases_proposees SET corrige=? WHERE id=? AND statut='a_relire'", (corrige, numero)).rowcount == 1

    def decider(self, numero, statut, motif="", humain=False):
        """Change le statut ; faux si le numéro est inconnu, Interdit si le passage n'est pas permis."""
        motif = _texte(motif, MOTIF_MAX, False)
        with self._transaction() as b:
            p = b.execute("SELECT * FROM phrases_proposees WHERE id=?", (numero,)).fetchone()
            if not p:
                return False
            if (p["statut"], statut) not in PASSAGES:
                raise Interdit(f"passage impossible : {p['statut']} vers {statut}")
            texte = p["corrige"] or p["texte"]
            if statut == "refusee" and not motif:
                raise Interdit("un refus demande un motif, que l'auteur pourra lire")
            if statut == "validee" and not texte:
                raise Interdit("le texte a été effacé")
            alertes = {*json.loads(p["alertes"]), *trier(texte, p["pseudonyme"])}
            if not humain and (PASSAGES[p["statut"], statut] or (statut in ("validee", "publiee") and alertes)):
                raise Interdit("décision réservée à un humain")
            b.execute("UPDATE phrases_proposees SET statut=?, motif=?, corrige=?, isolee=?, change_le=? WHERE id=?",
                      (statut, motif, texte if statut == "validee" else p["corrige"],
                       # Une phrase mise à part le reste une fois refusée ; seul un humain la rend visible, en la remettant à relire.
                       statut == "quarantaine" or (statut == "refusee" and p["isolee"]), _date(self.maintenant()), numero))
            return True

    def nommer(self, numero, pseudonyme):
        """Change ou retire le pseudonyme avant validation."""
        with self._transaction() as b:
            return b.execute("UPDATE phrases_proposees SET pseudonyme=? WHERE id=? AND statut='a_relire'",
                             (_texte(pseudonyme, 40, False), numero)).rowcount == 1

    def garder(self, numero, gardee=True):
        """Suspend l'effacement d'une phrase mise à part, par exemple le temps d'un signalement, ou le rétablit."""
        with self._transaction() as b:
            return b.execute("UPDATE phrases_proposees SET gardee=? WHERE id=? AND isolee=1 AND texte<>''", (gardee, numero)).rowcount == 1

    def supprimer_plage(self, premier, dernier, humain=False):
        """Vide une plage en attente après un envoi massif ; les phrases gardées restent."""
        with self._transaction() as b:
            return b.execute("DELETE FROM phrases_proposees WHERE id BETWEEN ? AND ? AND gardee=0 AND "
                             f"statut IN ('a_relire'{', ' + repr('quarantaine') if humain else ''})", (premier, dernier)).rowcount

    def supprimer(self, numero):
        with self._transaction() as b:
            return b.execute("DELETE FROM phrases_proposees WHERE id=?", (numero,)).rowcount == 1

    def effacer(self, suivi, numero):
        """À la demande de l'auteur : « effacee », « gardee » ou « inconnue »."""
        with self._transaction() as b:
            p = b.execute("SELECT gardee FROM phrases_proposees WHERE id=? AND suivi=?", (numero, suivi)).fetchone()
            if not p:
                return "inconnue"
            if p["gardee"]:
                return "gardee"
            b.execute("DELETE FROM phrases_proposees WHERE id=?", (numero,))
            return "effacee"

    def suivre(self, suivi):
        """Ce que voit l'auteur. Le texte d'une phrase mise à part n'est pas renvoyé."""
        return [{"numero": p["id"], "statut": p["statut"], "texte": "" if p["isolee"] else p["texte"],
                 "corrige": p["corrige"] if p["statut"] in ("validee", "publiee") else "", "motif": p["motif"],
                 "recue_le": p["recue_le"][:10]} for p in reversed(self._choisir("suivi=?", (suivi,)))]

    def publiees(self, maximum=100):
        """Seule la version validée sort, sans clé, sans code et sans texte d'origine."""
        return [{"numero": p["id"], "texte": p["corrige"], "registre": p["registre"], "ressenti": p["ressenti"],
                 "pseudonyme": p["pseudonyme"]} for p in self._choisir("statut='publiee'", (), f"DESC LIMIT {int(maximum)}")]

    def entretenir(self):
        """Efface les textes mis à part ou refusés après 30 jours, les autres textes non publiés après un an.
        D'une phrase publiée, il ne reste que la version publiée : l'original s'efface 30 jours après.
        La copie quotidienne du fichier est faite par Propositions, qui partage la même base."""
        maintenant = self.maintenant()
        with self._transaction() as b:
            for statuts, limite in (("'quarantaine', 'refusee'", maintenant - OUBLI), ("'a_relire', 'validee'", maintenant - CONSERVATION)):
                b.execute("UPDATE phrases_proposees SET texte='', corrige='', situation='', pseudonyme='', motif='', "
                          "statut='refusee' "
                          f"WHERE statut IN ({statuts}) AND gardee=0 AND change_le<? AND (texte<>'' OR corrige<>'')", (_date(limite),))
            b.execute("UPDATE phrases_proposees SET texte='', situation='' WHERE statut='publiee' AND change_le<? AND texte<>''",
                      (_date(maintenant - OUBLI),))
