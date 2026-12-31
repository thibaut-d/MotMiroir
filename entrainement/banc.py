"""Banc commun aux modèles de la page : qualité et vitesse de chaque mode, sur les mêmes phrases.

Usage, avec archives-locales/langue/venv, Node et app/langue/ installé (outils/preparer_langue.py) :
  python -m entrainement.banc regler    seuils du modèle de langue seul, sur des jeux déjà ouverts ; écrit app/langue/reglage.js
  python -m entrainement.banc vitesse   refait seulement les temps, à lancer sur une machine calme
  python -m entrainement.banc mesurer   écrit entrainement/banc.json, et app/banc.js que la page Préférences affiche
À refaire dès que app/modele-donnees.js, app/modele.js ou un fichier de app/langue/ change : tests/test_banc.py le vérifie.

Ces jeux ont servi à régler les modèles ou ont déjà été ouverts. Ils servent à comparer et à voir un recul, pas à prouver un progrès :
adopter une nouvelle version demande toujours un contrôle neuf (docs/evaluation.md).
"""
import json
import random
import subprocess
import sys
from datetime import date
from pathlib import Path

from entrainement import mesure_reference as mr
from entrainement.citations import sans_citations
from entrainement.controle_courts import gardees, lignes
from entrainement.controle_injures import LIVRE, compter
from entrainement.controle_sens import NEUF, TOUT, avec_seuils, jeux, mesurer, milieu
from entrainement.indices import BASES, compter_modes
from entrainement.inference import analyser, charger_modele, probabilites
from entrainement.langue import Langue
from outils.preparer_langue import EMPREINTES, LANGUE, empreinte, problemes
from outils.preparer_site import lire_js

RACINE = Path(__file__).resolve().parent.parent
REGLAGE, SORTIE, PAGE = LANGUE / "reglage.js", RACINE / "entrainement/banc.json", RACINE / "app/banc.js"
CACHE = RACINE / "archives-locales/langue" / f"notes-{EMPREINTES['langue.onnx'][:12]}.json"
SOURCES = ("modele-donnees.js", "modele.js", "langue/decoupe.js", "langue/reglage.js")
EGALITE, VITESSE, ESSAIS = 300, 60, 5  # phrases tirées au hasard, toujours les mêmes ; essais par phrase pour la vitesse


def sources():
    """Empreintes de ce qui décide des réponses : un banc fait avec d'autres fichiers est périmé. Fins de ligne ignorées."""
    import hashlib
    s = {n: hashlib.sha256((RACINE / "app" / n).read_bytes().replace(b"\r\n", b"\n")).hexdigest() for n in SOURCES}
    return {**s, "langue/langue.onnx": EMPREINTES["langue.onnx"]}


def langue():
    manque = problemes()
    if manque:
        raise SystemExit("\n".join(manque))
    l = Langue(LANGUE)
    if CACHE.exists():
        l.notes = json.loads(CACHE.read_text(encoding="utf-8"))
    return l


def garder(l):
    CACHE.write_text(json.dumps(l.notes, ensure_ascii=False), encoding="utf-8")


def seule(sac, l, reglage):
    m = avec_seuils({**sac, "langue": l, "langue_seule": True}, {"couleur": reglage["seuil"], "couleur_non_precise": reglage["seuil_non_precise"]})
    return {**m, "tetes": {n: t if n == "rouge" else {**t, "seuil": reglage["raisons"]} for n, t in m["tetes"].items()}}


def modes(l):
    """Modèle Python de chaque mode de app/modes.js, sous le même nom."""
    sac, r = charger_modele(LIVRE), lire_js(REGLAGE)
    melange = {"couleur": r["melange"]["seuil"], "couleur_non_precise": r["melange"]["seuil_non_precise"]}
    return {"deux-vitesses": avec_seuils({**sac, "langue": l, "part_du_sac": r["melange"]["part"]}, melange),
            "rapide": sac, "langue": seule(sac, l, r["seule"])}


def regler():
    """Couleur : à mi-chemin entre « autant de fausses alertes » et « autant de problèmes repérés » que le sac de mots.
    Raisons : un seul seuil, qui en affiche autant que lui sur la base de référence."""
    l, sac, r = langue(), charger_modele(LIVRE), lire_js(REGLAGE)
    nu, s = {**sac, "langue": l, "langue_seule": True}, {}
    for mode, cle in (("donne", "seuil"), ("non_precise", "seuil_non_precise")):
        phrases = jeux(mode)
        p = [[probabilites(m, sans_citations(t), x, TOUT)["rouge"] for t, x, _ in phrases] for m in (nu, sac)]
        s[cle] = milieu(*p, [y for *_, y in phrases], sac["tetes"]["rouge"][cle])[0]
    garder(l)
    base = mr.lire(BASES["reference"])
    vise, bas, haut = compter_modes(sac, base, TOUT)["raisons"][1], 0.02, 0.9
    for _ in range(9):
        s["raisons"] = round((bas + haut) / 2, 3)
        n = compter_modes(seule(sac, l, s), base, TOUT)["raisons"][1]
        print(s, "raisons affichées", n, "visées", vise, flush=True)
        bas, haut = (s["raisons"], haut) if n > vise else (bas, s["raisons"])
    r["seule"] = {"seule": True, **s}
    tete = REGLAGE.read_text(encoding="utf-8").split("\n", 1)[0]
    REGLAGE.write_text(f"{tete}\nwindow.MOTMIROIR_LANGUE = {json.dumps(r)};\n", encoding="utf-8", newline="\n")


def node(nombre, essais):
    """Code servi, dans Node avec le même moteur WebAssembly : phrases tirées et réponses, temps et tailles."""
    phrases = [(p["texte"], x) for base in BASES.values() for p in mr.lire(base) for x in (p["registre"], "non_precise")]
    phrases = random.Random(1).sample(phrases, nombre)
    s = subprocess.run(["node", str(RACINE / "outils/banc.mjs"), str(RACINE / "app"), str(essais)], input=json.dumps(phrases),
                       capture_output=True, text=True, encoding="utf-8")
    if s.returncode:
        raise SystemExit(s.stderr[-3000:])
    return phrases, json.loads(s.stdout.splitlines()[-1])


def vitesse():
    r = node(VITESSE, ESSAIS)[1]
    return {"date": date.today().isoformat(), "essais": ESSAIS, **{k: v for k, v in r.items() if k != "reponses"}}


def egalite(tous):
    phrases, r = node(EGALITE, 1)
    for nom, m in tous.items():
        attendu = [[a["teinte"], a["criteres"]] for a in (analyser(m, *p) for p in phrases)]
        ecarts = [(p, a, b) for p, a, b in zip(phrases, attendu, r["reponses"][nom]) if a != b]
        if ecarts:
            raise SystemExit(f"{nom} : {len(ecarts)} réponses différentes entre Python et JavaScript, dont {ecarts[0]}")


def ecrire(r):
    SORTIE.write_text(json.dumps(r, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    PAGE.write_text(page(r), encoding="utf-8", newline="\n")
    print(json.dumps(r["vitesse"], ensure_ascii=False))


def refaire_vitesse():
    r = json.loads(SORTIE.read_text(encoding="utf-8"))
    if r["sources"] != sources():
        raise SystemExit("Un modèle a changé : lancer « mesurer ».")
    ecrire({**r, "vitesse": vitesse()})


def mesurer_tout():
    l = langue()
    tous, qualite = modes(l), {}
    for nom, m in tous.items():
        qualite[nom] = {**mesurer(m), "contrôle 9": compter(m, gardees(lignes(NEUF)))}
        print(nom, qualite[nom]["reference, non_precise"], {k: qualite[nom]["contrôle 9"][k]["colorees"] for k in ("innocent", "desagreable")}, flush=True)
    egalite(tous)
    garder(l)
    ecrire({"date": date.today().isoformat(), "sources": sources(), "vitesse": vitesse(), "qualite": qualite})


def page(r):
    """Les quelques chiffres que la page Préférences affiche."""
    n = {}
    for nom, q in r["qualite"].items():
        c, ref = q["contrôle 9"], q["reference, non_precise"]
        n[nom] = {"innocentes": [c["innocent"]["colorees"], c["innocent"]["total"]], "desagreables": [c["desagreable"]["colorees"], c["desagreable"]["total"]],
                  "nommees": [ref["nommees"], ref["problemes"]], "reperees": [ref["reperees"], ref["problemes"]], "anodines": ref["anodines"],
                  **r["vitesse"]["modes"][nom]}
    return ("// Écrit par entrainement/banc.py : ne pas modifier à la main.\n"
            f"window.MOTMIROIR_BANC = {json.dumps({'date': r['date'], 'modes': n}, ensure_ascii=False)};\n")


if __name__ == "__main__":
    {"regler": regler, "mesurer": mesurer_tout, "vitesse": refaire_vitesse}[sys.argv[1]]()
