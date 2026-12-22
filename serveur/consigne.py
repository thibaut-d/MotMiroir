"""Consigne, schéma et contrôles de l'avis : la seule source pour le service, la page et le prompt à copier.

Usage : python -m serveur.consigne   (écrit app/consigne.js)
"""
import json
from pathlib import Path

ICI = Path(__file__).resolve().parent
GRILLE = json.loads((ICI / "grille.json").read_text(encoding="utf-8"))
CODES = sorted(GRILLE["criteres"])
FAMILLES = sorted(GRILLE["familles"])
REGISTRES = ("non_precise", "proche", "professionnel", "formel")
VERDICTS = ("confirme", "fausse_alerte", "manque", "rien")
ALERTES = ("aucune", "detresse", "menace")
CARACTERES_MAX, PHRASES_MAX = 1500, 20
REMARQUE_MAX, CONSEIL_MAX = 300, 700
SIGNALES = {*CODES, *FAMILLES, "rouge"}


class DemandeInvalide(ValueError):
    pass


class ReponseInvalide(ValueError):
    pass


def _objet(proprietes):
    return {"type": "object", "properties": proprietes, "required": list(proprietes), "additionalProperties": False}


SCHEMA = _objet({
    "phrases": {"type": "array", "items": _objet({
        "n": {"type": "integer"},
        "verdict": {"type": "string", "enum": list(VERDICTS)},
        "criteres": {"type": "array", "items": {"type": "string", "enum": CODES}},
        "remarque": {"type": "string"},
    })},
    "conseil": {"type": "string"},
    "alerte": {"type": "string", "enum": list(ALERTES)},
})


def systeme():
    grille = "\n".join(f"- {c} {GRILLE['criteres'][c]['libelle']} : {GRILLE['criteres'][c]['definition']}" for c in CODES)
    return (ICI / "consigne.md").read_text(encoding="utf-8").strip() + "\n" + grille


def compact(objet):
    """Même texte que JSON.stringify."""
    return json.dumps(objet, ensure_ascii=False, separators=(",", ":"))


def contenu(demande):
    return compact(demande)


def _exiger(condition, erreur, message):
    if not condition:
        raise erreur(message)


def lire_demande(corps):
    def exiger(condition, message):
        _exiger(condition, DemandeInvalide, message)

    try:
        d = json.loads(corps.decode("utf-8"))
    except (ValueError, RecursionError):
        raise DemandeInvalide("JSON illisible") from None
    exiger(isinstance(d, dict) and set(d) == {"registre", "phrases"}, "champs inattendus")
    exiger(d["registre"] in REGISTRES if isinstance(d["registre"], str) else False, "registre inconnu")
    phrases = d["phrases"]
    exiger(isinstance(phrases, list) and 1 <= len(phrases) <= PHRASES_MAX, "nombre de phrases")
    propres = []
    for i, p in enumerate(phrases, 1):
        exiger(isinstance(p, dict) and set(p) == {"n", "texte", "signale"}, "phrase mal formée")
        exiger(type(p["n"]) is int and p["n"] == i, "numérotation")
        exiger(isinstance(p["texte"], str) and p["texte"].strip(), "phrase vide")
        try:
            p["texte"].encode("utf-8")
        except UnicodeEncodeError:
            raise DemandeInvalide("caractère invalide") from None
        s = p["signale"]
        exiger(isinstance(s, list) and all(isinstance(x, str) and x in SIGNALES for x in s)
               and len(set(s)) == len(s), "signalement inconnu")
        propres.append({"n": i, "texte": p["texte"], "signale": s})
    exiger(sum(len(p["texte"]) for p in propres) <= CARACTERES_MAX, "message trop long")
    return {"registre": d["registre"], "phrases": propres}


def _couper(texte, limite):
    texte = texte.strip()
    return texte if len(texte) <= limite else texte[:limite - 1] + "…"


def _accorder(verdict, signalee):
    if signalee:
        return {"rien": "fausse_alerte", "manque": "confirme"}.get(verdict, verdict)
    return {"confirme": "manque", "fausse_alerte": "rien"}.get(verdict, verdict)


def controler(reponse, demande):
    """Vérifie une réponse de LLM. La même fonction existe dans app/avis.js ; tests/avis-cas.json les compare."""
    def exiger(condition, message):
        _exiger(condition, ReponseInvalide, message)

    exiger(isinstance(reponse, dict), "objet attendu")
    phrases, conseil, alerte = (reponse.get(k) for k in ("phrases", "conseil", "alerte"))
    exiger(isinstance(phrases, list) and all(isinstance(p, dict) for p in phrases), "phrases")
    exiger(isinstance(conseil, str) and conseil.strip(), "conseil")
    exiger(isinstance(alerte, str) and alerte in ALERTES, "alerte")
    signales = {p["n"]: bool(p["signale"]) for p in demande["phrases"]}
    vues = {}
    for p in phrases:
        n, verdict, criteres, remarque = (p.get(k) for k in ("n", "verdict", "criteres", "remarque"))
        exiger(type(n) is int and n in signales and n not in vues, "numéro")
        exiger(isinstance(verdict, str) and verdict in VERDICTS, "verdict")
        exiger(isinstance(criteres, list), "critères")
        exiger(isinstance(remarque, str), "remarque")
        verdict = _accorder(verdict, signales[n])
        garde = [] if verdict in ("rien", "fausse_alerte") else \
            [c for c in dict.fromkeys(c for c in criteres if isinstance(c, str)) if c in CODES]
        vues[n] = {"n": n, "verdict": verdict, "criteres": garde, "remarque": _couper(remarque, REMARQUE_MAX)}
    exiger(len(vues) == len(signales), "phrase oubliée")
    return {"phrases": [vues[n] for n in sorted(vues)], "conseil": _couper(conseil, CONSEIL_MAX), "alerte": alerte}


def fichier_js():
    donnees = {"systeme": systeme(), "schema": SCHEMA, "caracteres_max": CARACTERES_MAX, "phrases_max": PHRASES_MAX}
    return ("// Généré par serveur/consigne.py : ne pas modifier.\nwindow.MOTMIROIR_CONSIGNE = "
            + json.dumps(donnees, ensure_ascii=False, indent=1) + ";\n")


if __name__ == "__main__":
    (ICI.parent / "app" / "consigne.js").write_text(fichier_js(), encoding="utf-8", newline="\n")
