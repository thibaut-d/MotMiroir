"""Appels au LLM : GPT-6.1 Sol. Si une clé Anthropic est fournie, Claude Sonnet passe d'abord et Sol le secourt."""
import json
import math
import sys

import anthropic
import openai

from serveur.compteur import BudgetEpuise, QuotaAtteint
from serveur.consigne import CARACTERES_MAX, SCHEMA, ReponseInvalide, compact, contenu, controler, systeme

SORTIE_MAX = 4000  # jetons, réflexion comprise
DELAI = 40  # secondes
# Demande la plus longue acceptée, pour savoir s'il reste assez de budget pour un avis.
DEMANDE_MAX = {"registre": "non_precise", "phrases": [{"n": 1, "texte": "😀" * CARACTERES_MAX, "signale": []}]}


class Echec(Exception):
    """Appel sans réponse utilisable. `cout` vaut None quand on ne sait pas s'il a été facturé."""
    def __init__(self, cout, cause):
        super().__init__(cause)
        self.cout, self.cause = cout, cause


class Indisponible(Exception):
    def __init__(self, raison):
        super().__init__(raison)
        self.raison = raison


def _cout_http(code):
    """Une erreur 4xx, ou un refus pour surcharge, n'a rien produit. Les autres 5xx ont pu être facturées."""
    return 0 if code < 500 or code in (503, 529) else None


class _Fournisseur:
    source = "direct"
    prix_entree_max = prix_sortie = 0.0  # micro-dollars par jeton

    def __init__(self, client):
        self.client = client

    def cout_max(self, demande):
        # Un jeton fait au moins un octet ; 1 000 de plus pour l'enrobage ajouté par le fournisseur.
        entree = len((systeme() + contenu(demande) + compact(SCHEMA)).encode()) + 1000
        return math.ceil(entree * self.prix_entree_max + SORTIE_MAX * self.prix_sortie)

    def _lire(self, texte, cout):
        try:
            return json.loads(texte), cout
        except (ValueError, RecursionError):
            raise Echec(cout, "JSON illisible") from None


class Sonnet(_Fournisseur):
    nom, modele, libelle = "sonnet", "claude-sonnet-5-5", "Claude Sonnet 5.5"
    prix_entree_max, prix_sortie = 2.0, 10.0

    def appeler(self, demande):
        try:
            r = self.client.messages.create(
                model=self.modele, max_tokens=SORTIE_MAX, system=systeme(),
                messages=[{"role": "user", "content": contenu(demande)}],
                output_config={"effort": "low", "format": {"type": "json_schema", "schema": SCHEMA}})
        except anthropic.APIStatusError as e:
            raise Echec(_cout_http(e.status_code), f"HTTP {e.status_code}") from None
        except anthropic.APIConnectionError as e:
            raise Echec(None, type(e).__name__) from None
        cout = math.ceil(r.usage.input_tokens * 2.0 + r.usage.output_tokens * self.prix_sortie)
        if r.stop_reason != "end_turn":
            raise Echec(cout, f"fin {r.stop_reason}")
        return self._lire("".join(b.text for b in r.content if b.type == "text"), cout)


class Sol(_Fournisseur):
    nom, modele, libelle = "sol", "gpt-6.1-sol", "GPT-6.1 Sol"
    prix_entree_max, prix_sortie = 2.5, 10.0  # 2,50 $ : écriture du cache, automatique chez OpenAI

    def appeler(self, demande):
        try:
            r = self.client.responses.create(
                model=self.modele, max_output_tokens=SORTIE_MAX, instructions=systeme(), input=contenu(demande),
                reasoning={"effort": "low"}, store=False,  # « low » : le plus rapide que Sol accepte
                text={"format": {"type": "json_schema", "name": "avis", "schema": SCHEMA, "strict": True}})
        except openai.APIStatusError as e:
            raise Echec(_cout_http(e.status_code), f"HTTP {e.status_code}") from None
        except openai.APIConnectionError as e:
            raise Echec(None, type(e).__name__) from None
        if r.usage is None:
            raise Echec(None, f"fin {r.status}")
        d = r.usage.input_tokens_details
        plein = r.usage.input_tokens - d.cached_tokens - d.cache_write_tokens
        cout = math.ceil(plein * 2.0 + d.cached_tokens * 0.1 + d.cache_write_tokens * 2.5
                         + r.usage.output_tokens * self.prix_sortie)
        if r.status != "completed" or not r.output_text:
            raise Echec(cout, f"fin {r.status}")
        return self._lire(r.output_text, cout)


class Simule(_Fournisseur):
    """Réponse fabriquée, sans clé ni réseau : développement et tests seulement."""
    nom, modele, libelle, source = "simule", "simule", "réponse simulée", "simule"

    def __init__(self, client=None):
        super().__init__(client)

    def cout_max(self, demande):
        return 0

    def appeler(self, demande):
        phrases = [{"n": p["n"], "verdict": "confirme" if p["signale"] else "rien",
                    "criteres": [s for s in p["signale"] if len(s) == 2],
                    "remarque": "Remarque simulée." if p["signale"] else ""} for p in demande["phrases"]]
        return {"phrases": phrases, "conseil": "Conseil simulé : aucun LLM n'a été appelé.", "alerte": "aucune"}, 0


def clients(env, delai=DELAI):
    """Les fournisseurs dont la clé est présente ; les bibliothèques la lisent dans l'environnement."""
    liste = []
    if env.get("ANTHROPIC_API_KEY"):
        liste.append(Sonnet(anthropic.Anthropic(max_retries=0, timeout=delai)))
    if env.get("OPENAI_API_KEY"):
        liste.append(Sol(openai.OpenAI(max_retries=0, timeout=delai)))
    return liste


def donner_avis(demande, ip, compteur, fournisseurs):
    avis, raison = None, "budget"
    for f in fournisseurs:
        try:
            avis = compteur.reserver(ip, f.nom, f.cout_max(demande), avis)
        except QuotaAtteint:
            raise Indisponible("quota") from None
        except BudgetEpuise:
            continue
        raison = "panne"
        try:
            brut, cout = f.appeler(demande)
            compteur.regler(avis, f.nom, cout)
            propre = controler(brut, demande)
        except Echec as e:
            if e.cout is not None:
                compteur.regler(avis, f.nom, e.cout)
            cause = e.cause
        except ReponseInvalide as e:
            cause = f"réponse invalide ({e})"
        except Exception as e:  # le message de l'erreur peut contenir le texte : on ne garde que son type
            cause = type(e).__name__
        else:
            compteur.compter("avis")
            return {**propre, "modele": f.libelle, "source": f.source}
        print(f"avis : échec de {f.nom}, {cause}", file=sys.stderr, flush=True)
    if avis is not None:
        compteur.echouer(avis)
    raise Indisponible(raison)
