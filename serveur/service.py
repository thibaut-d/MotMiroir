"""Service de la démo, derrière Caddy : avis du LLM, quota, contact et propositions sur la base.

Aucun texte de visiteur ni aucune adresse IP n'est journalisé. L'adresse vient de l'en-tête
X-MotMiroir-IP, que Caddy pose lui-même ; le service ne publie aucun port.
"""
import json
import os
import smtplib
import sqlite3
import sys
from collections import defaultdict, deque
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import BoundedSemaphore, Lock, Thread
from time import monotonic, sleep

from serveur.compteur import Compteur, budgets, reseau
from serveur.consigne import DemandeInvalide, lire_demande
from serveur.contact import MessageInvalide, lire_message, ouvrir_envoi, page
from serveur.fournisseurs import DEMANDE_MAX, Indisponible, Simule, clients, donner_avis
from serveur.phrases import Phrases, lire_effacement, lire_phrase, lire_suivi
from serveur.propositions import BasePleine, PropositionInvalide, Propositions, charger_phrases, lire_proposition
from serveur.relecture import chemin as chemin_propositions

ENTETE_IP = "X-MotMiroir-IP"
FENETRE = 600  # secondes
SIMULTANES = 8
RESTE_MAX, RESTE_DUREE = 65_536, 1  # octets et secondes accordés au corps d'une demande refusée
EVENEMENTS_PAGE = {"exemple", "avis_enregistre", "prompt_copie"}


class Limite:
    """Nombre de demandes par adresse et au total, sur dix minutes sauf mention contraire, en mémoire."""

    def __init__(self, par_adresse, globale, fenetre=FENETRE):
        self.max_adresse, self.max_globale, self.fenetre = par_adresse, globale, fenetre
        self.par_adresse, self.globale, self.verrou = defaultdict(deque), deque(), Lock()

    def accepte(self, adresse):
        with self.verrou:
            maintenant = monotonic()
            for file in (*self.par_adresse.values(), self.globale):
                while file and file[0] <= maintenant - self.fenetre:
                    file.popleft()
            self.par_adresse = defaultdict(deque, ((a, f) for a, f in self.par_adresse.items() if f))
            if len(self.globale) >= self.max_globale or len(self.par_adresse.get(adresse, ())) >= self.max_adresse:
                return False
            self.globale.append(maintenant)
            self.par_adresse[adresse].append(maintenant)
            return True


class Refus(Exception):
    def __init__(self, code, raison):
        super().__init__(raison)
        self.code, self.raison = code, raison


class Requete(BaseHTTPRequestHandler):
    timeout = 8
    corps_lu = False
    server_version, sys_version = "MotMiroir", ""

    def log_message(self, *_):
        pass

    def repondre(self, code, corps=b"", genre="application/json"):
        if not isinstance(corps, bytes):
            corps = json.dumps(corps, ensure_ascii=False).encode()
        self.send_response(code)
        if code != 204:
            self.send_header("Content-Type", f"{genre}; charset=utf-8")
            self.send_header("Content-Length", str(len(corps)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(corps)

    def adresse(self):
        try:
            return reseau(self.headers.get(ENTETE_IP, ""))
        except ValueError:
            raise Refus(400, "adresse") from None

    def lire(self, genre, taille_max):
        if self.headers.get("Origin") != self.server.origine:
            raise Refus(403, "origine")
        if self.headers.get_content_type() != genre:
            raise Refus(415, "format")
        try:
            longueur = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            raise Refus(400, "longueur") from None
        if longueur > taille_max:
            raise Refus(413, "longueur")
        if longueur <= 0:
            raise Refus(400, "longueur")
        self.corps_lu = True
        return self.rfile.read(longueur)

    def vider(self):
        """Après un refus : jette le corps non lu. Fermer avant ferait perdre la réponse au visiteur."""
        self.close_connection = True
        try:
            reste = 0 if self.corps_lu else min(int(self.headers.get("Content-Length", "0")), RESTE_MAX)
            fin = monotonic() + RESTE_DUREE
            while reste > 0 and (attente := fin - monotonic()) > 0:
                self.connection.settimeout(attente)
                morceau = self.rfile.read1(min(reste, 8_192))
                if not morceau:
                    break
                reste -= len(morceau)
        except (OSError, ValueError):
            pass  # visiteur parti ou trop lent : la réponse est déjà envoyée

    def do_GET(self):
        s = self.server
        try:
            if self.path == "/api/phrases":
                return self.phrases_publiees()
            if self.path != "/api/etat":
                raise Refus(404, "route")
            etat = s.compteur.etat(self.adresse(), {f.nom: f.cout_max(DEMANDE_MAX) for f in s.fournisseurs})
            self.repondre(200, {**etat, "simule": any(f.source == "simule" for f in s.fournisseurs)})
        except Refus as e:
            self.repondre(e.code, {"raison": e.raison})

    def do_POST(self):
        if self.path == "/contact/envoyer":
            return self.contact()
        try:
            if self.path == "/api/avis":
                self.avis()
            elif self.path == "/api/compte":
                self.compte()
            elif self.path == "/api/proposition":
                self.proposition()
            elif self.path == "/api/phrase":
                self.phrase()
            elif self.path == "/api/suivi":
                self.suivi()
            elif self.path == "/api/suivi/effacer":
                self.effacer()
            else:
                raise Refus(404, "route")
        except Refus as e:
            self.repondre(e.code, {"raison": e.raison})
            self.vider()

    def avis(self):
        s, ip = self.server, self.adresse()
        corps = self.lire("application/json", 16_384)
        try:
            demande = lire_demande(corps)
        except DemandeInvalide:
            raise Refus(400, "demande") from None
        if not s.limite_avis.accepte(ip):
            raise Refus(429, "cadence")
        if not s.places.acquire(timeout=15):
            raise Refus(503, "panne")
        try:
            resultat = donner_avis(demande, ip, s.compteur, s.fournisseurs)
        except Indisponible as e:
            raise Refus(429 if e.raison == "quota" else 503, e.raison) from None
        finally:
            s.places.release()
        self.repondre(200, resultat)

    def compte(self):
        ip = self.adresse()
        corps = self.lire("application/json", 200)
        try:
            evenement = json.loads(corps)["evenement"]
            connu = evenement in EVENEMENTS_PAGE
        except (ValueError, TypeError, KeyError, RecursionError):
            connu = False
        if not connu:
            raise Refus(400, "evenement")
        if self.server.limite_compte.accepte(ip):
            self.server.compteur.compter(evenement)
        self.repondre(204)

    def proposition(self):
        s, ip = self.server, self.adresse()
        corps = self.lire("application/json", 8_192)
        try:
            proposition = lire_proposition(corps, s.phrases)
        except PropositionInvalide as e:
            raise Refus(*((409, "version") if str(e) == "version" else (400, "proposition"))) from None
        if not s.limite_proposition.accepte(ip):
            raise Refus(429, "cadence")
        try:
            if s.propositions is None:
                raise sqlite3.Error
            numero = s.propositions.ajouter(proposition)
        except (BasePleine, sqlite3.Error) as e:
            print(f"proposition : {type(e).__name__}", file=sys.stderr, flush=True)
            raise Refus(503, "panne") from None
        self.repondre(200, {"numero": numero})

    def demander_phrases(self, action):
        """Appelle la base des phrases ; une panne devient une réponse 503, sans rien journaliser du contenu."""
        try:
            if self.server.phrases_proposees is None:
                raise sqlite3.Error
            return action(self.server.phrases_proposees)
        except (BasePleine, sqlite3.Error) as e:
            print(f"phrases : {type(e).__name__}", file=sys.stderr, flush=True)
            raise Refus(503, "pleine" if isinstance(e, BasePleine) else "panne") from None

    def lire_corps_phrase(self, lecteur, taille, *limites):
        """Lit avant de compter : des envois illisibles n'épuisent pas la limite commune."""
        ip = self.adresse()
        try:
            lu = lecteur(self.lire("application/json", taille))
        except PropositionInvalide:
            raise Refus(400, "phrase") from None
        for limite, raison in limites:
            if not limite.accepte(ip):
                raise Refus(429, raison)
        return lu

    def phrase(self):
        p = self.lire_corps_phrase(lire_phrase, 12_288, (self.server.limite_phrase, "cadence"), (self.server.limite_jour, "jour"))
        numero, statut = self.demander_phrases(lambda s: s.ajouter(p))
        self.repondre(200, {"numero": numero, "statut": statut})

    def suivi(self):
        code = self.lire_corps_phrase(lire_suivi, 200, (self.server.limite_suivi, "cadence"))
        self.repondre(200, {"phrases": self.demander_phrases(lambda s: s.suivre(code))})

    def effacer(self):
        code, numero = self.lire_corps_phrase(lire_effacement, 200, (self.server.limite_suivi, "cadence"))
        resultat = self.demander_phrases(lambda s: s.effacer(code, numero))
        if resultat != "effacee":
            raise Refus(*((409, "gardee") if resultat == "gardee" else (404, "inconnue")))
        self.repondre(200, {"numero": numero})

    def phrases_publiees(self):
        if not self.server.limite_suivi.accepte(self.adresse()):
            raise Refus(429, "cadence")
        self.repondre(200, {"phrases": self.demander_phrases(lambda s: s.publiees())})

    def contact(self):
        s = self.server

        def dire(code, titre, texte):
            self.repondre(code, page(titre, texte), "text/html")
        try:
            ip = self.adresse()
            corps = self.lire("application/x-www-form-urlencoded", 49_152)
            if not s.limite_contact.accepte(ip):
                raise Refus(429, "cadence")
            mail = lire_message(corps, s.expediteur, s.destinataire)
        except Refus as e:
            titre, texte = {
                413: ("Message trop long", "Le message doit rester sous 4 000 caractères."),
                429: ("Trop de tentatives", "Réessayez dans quelques minutes."),
            }.get(e.code, ("Envoi refusé", "Réessayez depuis le formulaire."))
            dire(e.code, titre, texte)
            return self.vider()
        except MessageInvalide:
            return dire(400, "Champs à vérifier", "Vérifiez le sujet, le message et l'adresse de réponse.")
        try:
            s.envoyer(mail)
        except (OSError, smtplib.SMTPException):
            return dire(503, "Le message n'a pas été envoyé", "Revenez au formulaire et réessayez plus tard.")
        dire(200, "Merci pour votre message", "Votre message a été transmis.")


class Serveur(ThreadingHTTPServer):
    daemon_threads = True

    def handle_error(self, request, client_address):
        # Le message d'une erreur peut contenir le texte d'un visiteur : on n'en garde que le type.
        print(f"requête interrompue : {type(sys.exc_info()[1]).__name__}", file=sys.stderr, flush=True)


def creer_serveur(port, compteur, fournisseurs, envoyer, origine, expediteur, destinataire, hote="0.0.0.0",
                  requete=Requete, propositions=None, phrases_proposees=None):
    s = Serveur((hote, port), requete)
    s.compteur, s.fournisseurs, s.envoyer, s.origine = compteur, fournisseurs, envoyer, origine
    s.expediteur, s.destinataire = expediteur, destinataire
    s.limite_avis, s.limite_compte, s.limite_contact = Limite(10, 300), Limite(60, 3000), Limite(3, 30)
    s.limite_proposition = Limite(30, 300)
    s.limite_phrase, s.limite_suivi = Limite(10, 100), Limite(60, 1200)
    s.limite_jour = Limite(20, 10_000, 86_400)  # une seule adresse ne prend pas toute la place du jour
    s.phrases_proposees = phrases_proposees
    s.propositions, s.phrases = propositions, charger_phrases()
    s.places = BoundedSemaphore(SIMULTANES)
    return s


def lire_reglages(env):
    simule = env.get("MOTMIROIR_SIMULE") == "1"
    if not simule:
        for nom in ("OPENAI_API_KEY", "MOTMIROIR_SECRET", "MOTMIROIR_ORIGINE", "MOTMIROIR_BASE",
                    "CONTACT_FROM", "CONTACT_TO", "CONTACT_SOCKET"):
            if not env.get(nom):
                raise SystemExit(f"Variable manquante : {nom}")
    return {
        "simule": simule,
        "budgets": budgets(env),
        "quota": int(env.get("MOTMIROIR_QUOTA") or 3),
        "secret": (env.get("MOTMIROIR_SECRET") or "simule").encode(),
        "origine": env.get("MOTMIROIR_ORIGINE") or "http://localhost:8766",
        "base": env.get("MOTMIROIR_BASE") or "motmiroir.sqlite",
        "expediteur": env.get("CONTACT_FROM") or "de@example.test",
        "destinataire": env.get("CONTACT_TO_VISIBLE") or env.get("CONTACT_TO") or "a@example.test",
        "destinataire_reel": env.get("CONTACT_TO"),
        "socket": env.get("CONTACT_SOCKET"),
    }


def entretenir(*taches):
    """Une tâche en panne n'empêche pas les autres."""
    for tache in taches:
        try:
            tache()
        except Exception as e:
            print(f"entretien : {type(e).__name__}", file=sys.stderr, flush=True)


def entretenir_sans_fin(*taches):
    while True:
        sleep(3600)
        entretenir(*taches)


def ouvrir_propositions(chemin, genre=Propositions):
    """Une base de propositions illisible ne doit pas priver le site de son second avis ni du contact."""
    try:
        return genre(chemin)
    except sqlite3.Error as e:
        print(f"propositions indisponibles : {type(e).__name__}", file=sys.stderr, flush=True)
        return None


def main():
    r = lire_reglages(os.environ)
    compteur = Compteur(r["base"], r["secret"], {**r["budgets"], "simule": 0}, r["quota"])
    fichier = chemin_propositions({"MOTMIROIR_BASE": r["base"]})
    phrases = ouvrir_propositions(fichier, Phrases)
    propositions = ouvrir_propositions(fichier)
    # Les phrases d'abord : la copie quotidienne, faite par les propositions, ne reprend pas ce qui vient d'être effacé.
    taches = (compteur.purger, *(s.entretenir for s in (phrases, propositions) if s))
    entretenir(*taches)
    Thread(target=entretenir_sans_fin, args=taches, daemon=True).start()
    if r["simule"]:
        fournisseurs, envoyer = [Simule()], lambda mail: None
    else:
        fournisseurs = clients(os.environ)
        envoyer = ouvrir_envoi(r["socket"], r["destinataire_reel"], r["expediteur"].rpartition("@")[2])
    creer_serveur(8080, compteur, fournisseurs, envoyer, r["origine"], r["expediteur"],
                  r["destinataire"], propositions=propositions, phrases_proposees=phrases).serve_forever()


if __name__ == "__main__":
    main()
