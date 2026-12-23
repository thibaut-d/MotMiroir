"""Formulaire de contact, sur le principe de celui de Seedwy : rien n'est conservé ni journalisé."""
import smtplib
import socket
from email.errors import MessageError
from email.headerregistry import Address
from email.message import EmailMessage
from email.utils import formatdate, make_msgid
from html import escape
from urllib.parse import parse_qs

SUJET_MAX, MESSAGE_MAX, ADRESSE_MAX = 120, 4000, 254


class MessageInvalide(ValueError):
    pass


def _exiger(condition, message):
    if not condition:
        raise MessageInvalide(message)


def lire_message(corps, expediteur, destinataire):
    try:
        champs = parse_qs(corps.decode("utf-8"), keep_blank_values=True, max_num_fields=4, errors="strict")
    except ValueError:
        raise MessageInvalide("champs") from None
    _exiger(set(champs) <= {"sujet", "message", "email", "site"} and all(len(v) == 1 for v in champs.values()), "champs")
    champs = {k: v[0].replace("\r\n", "\n").strip() for k, v in champs.items()}
    if "sujet" in champs:  # « Une question ? » collé depuis un traitement de texte
        champs["sujet"] = champs["sujet"].replace("\u00a0", " ").replace("\u202f", " ")
    _exiger(not champs.get("site"), "leurre")
    sujet, texte = champs.get("sujet") or "Contact général", champs.get("message", "")
    _exiger(len(sujet) <= SUJET_MAX and sujet.isprintable(), "sujet")
    _exiger(1 <= len(texte) <= MESSAGE_MAX, "message")
    mail = EmailMessage()
    mail["From"] = Address(display_name="Le pèse-mots", addr_spec=expediteur)
    mail["To"] = Address(addr_spec=destinataire)
    mail["Subject"] = f"Le pèse-mots · {sujet}"
    mail["Date"] = formatdate()
    mail["Message-ID"] = make_msgid(domain=expediteur.rpartition("@")[2])
    reponse = champs.get("email")
    if reponse:
        _exiger(len(reponse) <= ADRESSE_MAX and reponse.isprintable(), "adresse")
        try:
            adresse = Address(addr_spec=reponse)
        except (ValueError, IndexError, MessageError):
            raise MessageInvalide("adresse") from None
        _exiger(adresse.username and adresse.domain, "adresse")
        mail["Reply-To"] = adresse
    try:
        mail.set_content(texte)
    except UnicodeError:
        raise MessageInvalide("message") from None
    return mail


def page(titre, texte):
    return (
        '<!doctype html><html lang="fr"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width, initial-scale=1">'
        f'<title>{escape(titre)} – Le pèse-mots</title><link rel="icon" href="/icone.svg" type="image/svg+xml"><link rel="stylesheet" href="/style.css"></head>'
        f'<body><main><h1>{escape(titre)}</h1><p>{escape(texte)}</p>'
        '<p><a href="/contact.html">Retour au formulaire</a></p></main></body></html>'
    ).encode()


class _SMTPLocal(smtplib.SMTP):
    """Soumission au relais Postfix par la socket partagée sur un volume Docker."""

    def _get_socket(self, host, port, timeout):
        canal = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        try:
            canal.settimeout(timeout)
            canal.connect(host)
            return canal
        except OSError:
            canal.close()
            raise


def ouvrir_envoi(chemin_socket, destinataire_reel, domaine):
    def envoyer(mail):
        smtp = _SMTPLocal(chemin_socket, local_hostname=domaine, timeout=8)
        try:
            smtp.send_message(mail, to_addrs=[destinataire_reel])
        finally:
            smtp.close()
    return envoyer
