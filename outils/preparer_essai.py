"""Fabrique dist-essai/ : la page avec le vrai petit modèle, un avis simulé, sans réseau ni contact.

Usage : python -m outils.preparer_essai
"""
import shutil
from pathlib import Path

from outils.preparer_site import APP, ECARTES, RACINE

BANDEAU = ('<p class="bandeau">Version d\'essai privée. Le petit modèle est le vrai. Pour les cinq exemples, l\'avis du '
           "LLM est une vraie réponse enregistrée ; pour vos propres messages, il est simulé. Le contact est désactivé et "
           "rien de ce que vous écrivez n'est envoyé.</p>")
REMPLACEMENTS = [
    ("Version de développement\u00a0: les réponses du LLM sont simulées.",
     "Sauf pour les exemples non modifiés, les réponses du LLM sont simulées."),
    ("en second recours</title>\n", "en second recours</title>\n" + '<meta name="claude:search" content="Version d\'essai de MotMiroir, un outil pour relire '
     "un message délicat en français. On écrit un message, un petit modèle colore les phrases qui peuvent mal passer et "
     'donne un conseil ; l\'avis du LLM est enregistré pour les exemples, simulé sinon. Page de texte sobre, avec exemples et explication de la démarche.">\n'),
    ('<script src="grille.js" defer></script>', '<script src="essai.js"></script>\n<script src="grille.js" defer></script>'),
    ("  </header>", "    " + BANDEAU + "\n  </header>"),
    ("Votre message part chez Anthropic, ou chez OpenAI en secours. Nous ne le gardons pas.",
     "En ligne, votre message partira chez Anthropic, ou chez OpenAI en secours. Dans cet essai, rien ne part."),
    ('<a href="contact.html">Contact et questions sur vos données</a>',
     "Contact et questions sur vos données : page désactivée dans cet essai."),
]


def preparer(dist=RACINE / "dist-essai"):
    html = (APP / "index.html").read_text(encoding="utf-8")
    for avant, apres in REMPLACEMENTS:
        if html.count(avant) != 1:
            raise SystemExit(f"index.html a changé, texte introuvable ou répété : {avant!r}")
        html = html.replace(avant, apres)
    shutil.rmtree(dist, ignore_errors=True)
    shutil.copytree(APP, dist, ignore=shutil.ignore_patterns(*ECARTES, "contact.html"))
    shutil.copy(Path(__file__).with_name("essai.js"), dist)
    (dist / "index.html").write_text(html, encoding="utf-8", newline="\n")
    return dist


if __name__ == "__main__":
    print(f"Prêt : {preparer()}")
