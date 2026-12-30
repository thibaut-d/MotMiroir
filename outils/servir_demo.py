"""Sert la page et le service simulé sur http://localhost:8766, sans clé ni dépense.

Usage : python -m outils.servir_demo [DOSSIER]   (les formulaires de contact ne partent nulle part)
"""
import sys
import tempfile
from http.server import SimpleHTTPRequestHandler
from pathlib import Path

from serveur.compteur import Compteur
from serveur.fournisseurs import Simule
from serveur.phrases import Phrases
from serveur.propositions import Propositions
from serveur.service import ENTETE_IP, Requete, creer_serveur

APP = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 and __name__ == "__main__" else Path(__file__).resolve().parent.parent / "app"
# La même politique que deploy/motmiroir.caddy.
CSP = ("default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self' data:; connect-src 'self'; "
       "form-action 'self'; base-uri 'none'; frame-ancestors 'none'")

if (APP / "langue" / "langue.onnx").exists():  # copie d'essai : exécuter le moteur demande cette permission
    CSP = CSP.replace("script-src 'self'", "script-src 'self' 'wasm-unsafe-eval'")


class Locale(Requete, SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(APP), **kwargs)

    def parse_request(self):
        ok = super().parse_request()
        if ok:
            del self.headers[ENTETE_IP]
            self.headers[ENTETE_IP] = "127.0.0.1"  # le rôle de Caddy en ligne
        return ok

    def end_headers(self):
        self.send_header("Content-Security-Policy", CSP)
        super().end_headers()

    def do_GET(self):
        if self.path.startswith("/api/"):
            return Requete.do_GET(self)
        SimpleHTTPRequestHandler.do_GET(self)


def main():
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
        compteur = Compteur(Path(d) / "demo.sqlite", b"local", {"simule": 0}, 3)
        print("http://localhost:8766", flush=True)
        creer_serveur(8766, compteur, [Simule()], lambda mail: None, "http://localhost:8766", "de@example.test",
                      "a@example.test", hote="127.0.0.1", requete=Locale,
                      propositions=Propositions(Path(d) / "propositions.sqlite"),
                      phrases_proposees=Phrases(Path(d) / "propositions.sqlite")).serve_forever()


if __name__ == "__main__":
    main()
