"""Pilote d'augmentation par LLM : tirage des sources, contrôles, bilan.

Usage :
  python -m outils.augmentation_llm preparer BASE.jsonl DOSSIER
  python -m outils.augmentation_llm controler BASE.jsonl DOSSIER
  python -m outils.augmentation_llm bilan BASE.jsonl DOSSIER
Second pilote (paires vraiment minimales, phrases annotées isolément) :
  python -m outils.augmentation_llm preparer2 BASE.jsonl DOSSIER
  python -m outils.augmentation_llm verifier2 DOSSIER/sources-paires.json DOSSIER/redaction-paires.json
  python -m outils.augmentation_llm assembler2 BASE.jsonl DOSSIER POSITIFS.jsonl
Production des positifs, puis paires écrites à partir d'une phrase anodine :
  python -m outils.augmentation_llm preparer3 BASE.jsonl DOSSIER
  python -m outils.augmentation_llm controler3 BASE.jsonl DOSSIER
  python -m outils.augmentation_llm echantillon BASE.jsonl DOSSIER
  python -m outils.augmentation_llm emplacements BASE.jsonl DOSSIER
  python -m outils.augmentation_llm verifier3 DOSSIER/emplacements.json DOSSIER/redaction.json
  python -m outils.augmentation_llm assembler3 BASE.jsonl DOSSIER
Production des paires, en trois lots :
  python -m outils.augmentation_llm preparer4 BASE.jsonl DOSSIER
  python -m outils.augmentation_llm verifier3 DOSSIER/emplacements-1.json DOSSIER/redaction-1.json
  python -m outils.augmentation_llm assembler4 BASE.jsonl DOSSIER
  python -m outils.augmentation_llm retenir BASE.jsonl DOSSIER

Aucune phrase du test gelé n'est tirée ; ses textes ne servent qu'à écarter
les variantes trop proches, sans lire ses étiquettes.
"""
import json
import random
import re
import sys
from collections import Counter
from difflib import SequenceMatcher
from functools import lru_cache
from pathlib import Path

from entrainement.pretraitement import mots, nettoyer, traits_v2 as traits
from outils.fusion_annotations import _codes, fusionner

GRAINE = 2028
PAR_PHRASE = 3
PHENOMENES = {
    "B5": "l'auteur présente comme une émotion un mot qui décrit en fait ce que l'autre lui a fait",
    "C5": "l'auteur nie avoir le choix : il se dit forcé ou sans aucune marge",
    "E1": "l'auteur minimise ou nie ce que l'autre vit ou ressent",
    "B3": "l'auteur généralise le comportement de l'autre à partir de quelques faits",
    "A1": "l'auteur juge la personne elle-même et non ce qu'elle a fait",
    "C1": "l'auteur reproche quelque chose à l'autre",
    "D3": "l'auteur exige au lieu de demander",
    "D1": "l'auteur menace l'autre d'une conséquence s'il ne fait pas ce qu'il veut",
}
POSITIFS = ("B5", "C5", "E1")
PIEGES = {"B3": r"toujours|jamais|encore", "A1": r"tu es|vous êtes|t'es",
          "C1": r"encore|toujours", "B5": r"sens|impression", "D3": None}
RETIRER = {"B3": 10, "A1": 7, "C1": 5, "B5": 5, "D3": 8}
AJOUTER = {r"toujours": 5, r"encore": 5, r"tu es|vous êtes|t'es": 3, r"jamais": 2}
DOUBLON, VOISIN_TEST = 0.8, 0.6


def lire(chemin):
    return [json.loads(l) for l in Path(chemin).read_text(encoding="utf-8").splitlines() if l.strip()]


def ecrire(chemin, objet):
    Path(chemin).write_text(json.dumps(objet, ensure_ascii=False, indent=1) + "\n",
                            encoding="utf-8", newline="\n")


def _piege(motif, texte):
    m = re.search(rf"\b(?:{motif})\b", nettoyer(texte), re.I) if motif else None
    return m.group(0) if m else ""


def _anodine(p):
    """Aucun critère, même incertain, chez aucun annotateur, et pas de propos rapporté."""
    return not any(a["criteres"] or a["incertain"] or a["propos_rapporte"]
                   for a in p["annotations"].values())


def _contexte(m, i):
    return {"message": m["id"], "index": i, "registre": m["registre"], "relation": m["relation"],
            "situation": m["situation"], "message_complet": [p["texte"] for p in m["phrases"]],
            "phrase": m["phrases"][i]["texte"]}


def preparer(base):
    libres = [m for m in base if m["split"] != "test"]
    phrases = [(m, i, p["consensus"]["criteres"]) for m in libres for i, p in enumerate(m["phrases"])]
    positifs = [{"id": f"{m['id']}-{i}-{c}", **_contexte(m, i), "a_garder": PHENOMENES[c]}
                for c in POSITIFS for m, i, crit in phrases if c in crit]
    rng = random.Random(GRAINE)
    rng.shuffle(phrases)
    paires, vus = [], set()

    def prendre(n, garder, champs):
        k = 0
        for m, i, crit in phrases:
            if k == n:
                return
            if m["id"] not in vus and garder(m["phrases"][i], crit):
                vus.add(m["id"])
                paires.append({"id": 10001 + len(paires), **_contexte(m, i),
                               **champs(m["phrases"][i]["texte"])})
                k += 1
        raise ValueError("pas assez de phrases sources")

    for c, n in RETIRER.items():
        prendre(n, lambda p, crit, c=c: c in crit and (not PIEGES[c] or _piege(PIEGES[c], p["texte"])),
                lambda t, c=c: {"sens": "retirer", "code": c, "phenomene": PHENOMENES[c],
                                "mot_piege": _piege(PIEGES[c], t)})
    for motif, n in AJOUTER.items():
        c = "A1" if "es" in motif.split("|")[0].split() else "B3"
        prendre(n, lambda p, crit, motif=motif: _anodine(p) and _piege(motif, p["texte"]),
                lambda t, motif=motif, c=c: {"sens": "ajouter", "code": c, "phenomene": PHENOMENES[c],
                                             "mot_piege": _piege(motif, t)})
    return positifs, paires


@lru_cache(maxsize=None)
def _t(texte):
    return {x for x in traits(texte, "") if x[0] in "mb"}


def _sim(a, b):
    a, b = _t(a), _t(b)
    return len(a & b) / len(a | b) if a | b else 1.0


def _contient(indice, texte):
    a, b = mots(indice), mots(texte)
    return bool(a) and any(b[i:i + len(a)] == a for i in range(len(b) - len(a) + 1))


def controler(base, positifs, sorties):
    """Une ligne par variante, avec la liste des motifs de rejet."""
    test = [p["texte"] for m in base if m["split"] == "test" for p in m["phrases"]]
    par_message = {m["id"]: m for m in base}
    recues = {s["id"]: s["variantes"] for s in sorties}
    if set(recues) != {s["id"] for s in positifs}:
        raise ValueError("identifiants manquants ou inconnus")
    lignes, gardes = [], []
    for s in positifs:
        for v in recues[s["id"]]:
            texte, motifs = v["texte"], []
            if not _contient(v["indice"], texte):
                motifs.append("indice absent")
            if _sim(texte, s["phrase"]) >= DOUBLON or any(_sim(texte, g) >= DOUBLON for g in gardes):
                motifs.append("quasi-doublon")
            if any(_sim(texte, t) >= VOISIN_TEST for t in test):
                motifs.append("voisine du test")
            if not 3 <= len(mots(texte)) <= 45:
                motifs.append("longueur")
            if not motifs:
                gardes.append(texte)
            lignes.append({"id": s["id"], "message": s["message"], "index": s["index"],
                           "type": "positif", "source": s["phrase"], "texte": texte,
                           "indice": v["indice"], "registre": s["registre"],
                           "consensus": par_message[s["message"]]["phrases"][s["index"]]["consensus"],
                           "rejets": motifs})
    return lignes


def composer(paires, sorties):
    """Messages à annoter : la phrase modifiée remise à sa place."""
    recues = {s["id"]: s["texte"] for s in sorties}
    if set(recues) != {p["id"] for p in paires}:
        raise ValueError("identifiants manquants ou inconnus")
    return [{"id": p["id"], "registre": p["registre"], "relation": p["relation"],
             "situation": p["situation"],
             "phrases": [recues[p["id"]] if i == p["index"] else t
                         for i, t in enumerate(p["message_complet"])]} for p in paires]


def bilan_paires(base, paires, messages, annotations):
    par_message = {m["id"]: m for m in base}
    test = [p["texte"] for m in base if m["split"] == "test" for p in m["phrases"]]
    complets = [{**m, "theme": "", "cible": ""} for m in messages]
    fusion = {m["id"]: m for m in fusionner(complets, annotations)}
    lignes, memes, autres = [], 0, 0
    for p in paires:
        f, origine = fusion[p["id"]]["phrases"], par_message[p["message"]]["phrases"]
        for i, x in enumerate(f):
            if i != p["index"]:
                autres += 1
                memes += set(x["consensus"]["criteres"]) == set(origine[i]["consensus"]["criteres"])
        x = f[p["index"]]
        crit = {n: set(a["criteres"]) for n, a in x["annotations"].items()}
        present = p["code"] in x["consensus"]["criteres"]
        absent = all(p["code"] not in c for c in crit.values())
        motifs = [] if x["accord"] else ["désaccord"]
        if _sim(x["texte"], p["phrase"]) == 1:
            motifs.append("inchangée")
        if any(_sim(x["texte"], t) >= VOISIN_TEST for t in test):
            motifs.append("voisine du test")
        lignes.append({"id": p["id"], "message": p["message"], "index": p["index"], "type": "paire",
                       "sens": p["sens"], "code": p["code"], "mot_piege": p["mot_piege"],
                       "source": p["phrase"], "source_criteres": origine[p["index"]]["consensus"]["criteres"],
                       "texte": x["texte"], "registre": p["registre"], "annotations": x["annotations"],
                       "consensus": x["consensus"],
                       "piege_garde": bool(p["mot_piege"]) and _contient(p["mot_piege"], x["texte"]),
                       "criteres_accordes": len({frozenset(c) for c in crit.values()}) == 1,
                       "effet_obtenu": absent if p["sens"] == "retirer" else present,
                       "sans_critere": not any(crit.values()), "rejets": motifs})
    return lignes, memes, autres


# --- Second pilote ---

MOTS_GARDES = 0.6
ISOLEE = "Phrase isolée, sans autre contexte."
RETIRER2 = {"B3": 12, "A1": 8, "D3": 6, "B5": 4}
AJOUTER2 = ((r"toujours", "B3", 6), (r"encore", "B3", 4), (r"jamais", "B3", 2),
            (r"tu es|vous êtes|t'es", "A1", 4), (None, "D3", 4))


def preparer2(base):
    """Phrases courtes à un seul problème (B3 peut s'accompagner de C1)."""
    phrases = [(m, i, p) for m in base if m["split"] != "test" for i, p in enumerate(m["phrases"])
               if 4 <= len(mots(p["texte"])) <= 20]
    random.Random(GRAINE + 1).shuffle(phrases)
    paires, vus = [], set()

    def prendre(n, sens, code, motif, garder):
        k = 0
        for m, i, p in phrases:
            if k == n:
                return
            piege = _piege(motif, p["texte"])
            if m["id"] in vus or (motif and not piege) or not garder(p):
                continue
            vus.add(m["id"])
            paires.append({"id": 20001 + len(paires), "message": m["id"], "index": i,
                           "registre": m["registre"], "relation": m["relation"],
                           "phrase": p["texte"], "sens": sens, "code": code,
                           "phenomene": PHENOMENES[code], "mot_piege": piege})
            k += 1
        if k < n:
            raise ValueError(f"pas assez de sources : {sens} {code}")

    for motif, code, n in AJOUTER2:
        prendre(n, "ajouter", code, motif,
                lambda p, motif=motif: _anodine(p) and (motif or "P4" in p["consensus"]["atouts"]))
    for code, n in RETIRER2.items():
        permis = {code, "C1"} if code == "B3" else {code}
        prendre(n, "retirer", code, PIEGES[code],
                lambda p, code=code, permis=permis: code in p["consensus"]["criteres"]
                and set(p["consensus"]["criteres"]) <= permis)
    return paires


def verifier_paire(source, texte, piege):
    a, b = mots(source), mots(texte)
    communs = sum(x.size for x in SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks())
    motifs = []
    if a == b:
        motifs.append("inchangée")
    elif len(b) > len(a) and b[:len(a)] == a:
        motifs.append("simple ajout en fin de phrase")
    if not b or min(communs / len(a), communs / len(b)) < MOTS_GARDES:
        motifs.append(f"trop de mots changés ({communs} gardés sur {len(a)} et {len(b)})")
    if piege and not _contient(piege, texte):
        motifs.append("mot piège perdu")
    return motifs


def verifier2(paires, sorties):
    recues = {s["id"]: s["texte"] for s in sorties}
    if set(recues) != {p["id"] for p in paires}:
        raise ValueError("identifiants manquants ou inconnus")
    return {p["id"]: verifier_paire(p["phrase"], recues[p["id"]], p["mot_piege"]) for p in paires}


def assembler2(paires, sorties, positifs, relations):
    """50 paires et 30 positifs mélangés, une phrase par message, et la clé à part."""
    rng = random.Random(GRAINE + 2)
    recues = {s["id"]: s["texte"] for s in sorties}
    items = [{**p, "type": "paire", "texte": recues[p["id"]]} for p in paires]
    for code in POSITIFS:
        groupes = {}
        for x in positifs:
            if x["id"].endswith(code) and not x["rejets"] and len(mots(x["source"])) >= 8:
                groupes.setdefault(x["id"], []).append(x)
        choix, listes = [], list(groupes.values())
        rng.shuffle(listes)
        for l in listes:
            rng.shuffle(l)
        while len(choix) < 10:
            for l in listes:
                if l and len(choix) < 10:
                    choix.append(l.pop())
        items += [{**x, "code": code} for x in choix]
    rng.shuffle(items)
    cle = [{**x, "source_id": x["id"], "id": 30001 + k} for k, x in enumerate(items)]
    messages = [{"id": x["id"], "registre": x["registre"],
                 "relation": relations[x["message"]],
                 "situation": ISOLEE, "phrases": [x["texte"]]} for x in cle]
    return messages, cle


# --- Production des positifs et paires à partir de l'anodin ---

RARES = {
    "C5": PHENOMENES["C5"], "B5": PHENOMENES["B5"], "E1": PHENOMENES["E1"],
    "E3": "l'auteur ne répond pas à ce que l'autre a dit ou demandé et passe à autre chose",
    "A5": "l'auteur compare la personne à quelqu'un d'autre, à son désavantage",
    "F3": "l'auteur annonce une précaution ou un adoucissement que la suite dément",
    "B4": "l'auteur prédit que les choses vont forcément mal finir ou que l'autre va échouer",
    "C2": "l'auteur rend l'autre responsable de ce qu'il ressent lui-même",
    "D5": "l'auteur donne un conseil que personne ne lui a demandé",
    "H2": "l'auteur emploie un mot grossier",
    "C3": "l'auteur cherche à faire naître la culpabilité, par exemple en rappelant ses sacrifices",
    "A2": "l'auteur insulte la personne",
    "C4": "l'auteur répond à un reproche en renvoyant un reproche",
    "D4": "l'auteur fait la leçon ou dit à l'autre ce qu'il doit faire par principe",
    "E2": "l'auteur pose une question qui est en réalité une accusation",
    "G1": "l'auteur a besoin de quelque chose mais ne le demande pas clairement",
    "H1": "l'intensité passe par la graphie : capitales, ponctuation répétée ou lettres étirées",
    "F4": "l'auteur s'appuie sur l'avis de tiers ou prend des tiers à témoin",
}
MOTS_MIN_SOURCE = 8
# Critères dont l'étiquette héritée tient mal sur une phrase isolée (contrôle du 21 décembre) :
# leurs variantes restent dans le fichier, écartées de l'entraînement.
ECARTES = {"C4", "E2", "E3"}
DEJA_VERIFIES = {"B5", "C5", "E1"}
PAR_CRITERE = 6
LOTS = 5
EMPLACEMENTS = (("B3", "toujours", 4), ("B3", "encore", 4), ("B3", "jamais", 3), ("A1", "tu es", 5),
                ("A1", "vous êtes", 2), ("B5", "je me sens", 3), ("D3", "", 4))
FORMULES = re.compile(r"comme (?:d'habitude|toujours|(?:à )?chaque fois|chaque \w+)", re.I)


def preparer3(base):
    """Une entrée par phrase qui porte au moins un critère rare."""
    entrees = []
    for m in base:
        if m["split"] == "test":
            continue
        for i, p in enumerate(m["phrases"]):
            codes = [c for c in p["consensus"]["criteres"] if c in RARES]
            if codes and len(mots(p["texte"])) >= MOTS_MIN_SOURCE:
                entrees.append({"id": f"{m['id']}-{i}", **_contexte(m, i),
                                "a_garder": [RARES[c] for c in codes], "codes": codes})
    random.Random(GRAINE + 3).shuffle(entrees)
    return entrees


def ecarter(lignes):
    """Ajoute à chaque variante les critères qui la font écarter de l'entraînement."""
    return [{**l, "ecartee_pour": sorted(ECARTES & set(l["consensus"]["criteres"]))} for l in lignes]


def echantillon(lignes, relations):
    """Des variantes de chaque critère non vérifié, de sources différentes, mélangées."""
    rng = random.Random(GRAINE + 5)
    libres = [l for l in lignes if not l["rejets"] and not l["ecartee_pour"]]
    rng.shuffle(libres)
    items, sources = [], set()
    effectifs = Counter(c for l in libres for c in l["consensus"]["criteres"])
    for code in sorted(set(RARES) - ECARTES - DEJA_VERIFIES, key=lambda c: (effectifs[c], c)):
        k = 0
        for l in libres:
            if k < PAR_CRITERE and code in l["consensus"]["criteres"] and l["id"] not in sources:
                sources.add(l["id"])
                items.append({**l, "code": code})
                k += 1
        if k < PAR_CRITERE:
            raise ValueError(f"pas assez de sources pour {code}")
    rng.shuffle(items)
    cle = [{**x, "source_id": x["id"], "id": 60001 + k} for k, x in enumerate(items)]
    messages = [{"id": x["id"], "registre": x["registre"], "relation": relations[x["message"]],
                 "situation": ISOLEE, "phrases": [x["texte"]]} for x in cle]
    return messages, cle


def emplacements(tirage=EMPLACEMENTS, premier=40001):
    registres = ("proche", "professionnel", "formel")
    sortie = []
    for code, piege, n in tirage:
        for k in range(n):
            permis = {"tu es": registres[:2], "vous êtes": registres[1:]}.get(piege, registres)
            sortie.append({"id": premier + len(sortie), "registre": permis[k % len(permis)], "code": code,
                           "mot_piege": piege, "phenomene": PHENOMENES[code]})
    return sortie


def verifier3(places, sorties):
    recues = {s["id"]: s for s in sorties}
    if set(recues) != {p["id"] for p in places}:
        raise ValueError("identifiants manquants ou inconnus")
    rejets = {}
    formules = [p["id"] for p in places if FORMULES.search(recues[p["id"]]["probleme"])]
    for p in places:
        s = recues[p["id"]]
        motifs = verifier_paire(s["anodine"], s["probleme"], p["mot_piege"])
        if p["mot_piege"] and not _contient(p["mot_piege"], s["anodine"]):
            motifs.append("mot piège absent de la phrase anodine")
        if p["id"] in formules[2:]:
            motifs.append("formule du type « comme d'habitude » trop fréquente")
        rejets[p["id"]] = motifs
    return rejets


PAIRES4 = (("B3", "toujours", 25), ("B3", "encore", 25), ("B3", "jamais", 20), ("A1", "tu es", 25),
           ("A1", "vous êtes", 15), ("B5", "je me sens", 15), ("D3", "", 25), ("C1", "tu as", 10),
           ("C1", "vous avez", 10), ("D1", "si", 10))
LOTS_PAIRES = 3


def retenir(base, cle, annotations):
    """Paires conformes au guide des deux côtés, avec les étiquettes de l'annotateur."""
    notes = {a["id"]: a["phrases"] for a in annotations}
    connues = [p["texte"] for m in base for p in m["phrases"]]
    paires = {}
    for x in cle:
        if len(notes[x["id"]]) != 1 or notes[x["id"]][0]["phrase"] != x["texte"]:
            raise ValueError(f"annotation {x['id']} : texte différent")
        paires.setdefault(x["paire"], {})[x["moitie"]] = (x, notes[x["id"]][0])
    lignes = []
    for numero, moities in sorted(paires.items()):
        codes = {h: _codes(n["criteres"]) for h, (_, n) in moities.items()}
        rejets = []
        if codes["anodine"]:
            rejets.append("critère dans la phrase anodine")
        if moities["probleme"][0]["code"] not in codes["probleme"]:
            rejets.append("critère visé absent")
        if any("naturel" in n["commentaire"].lower() for _, n in moities.values()):
            rejets.append("peu naturelle")
        if any(_sim(x["texte"], t) >= VOISIN_TEST for x, _ in moities.values() for t in connues):
            rejets.append("voisine de la base")
        for h, (x, n) in sorted(moities.items()):
            lignes.append({"paire": numero, "moitie": h, "code": x["code"], "mot_piege": x["mot_piege"],
                           "registre": x["registre"], "texte": x["texte"],
                           "consensus": {"criteres": codes[h], "atouts": _codes(n["atouts"])},
                           "incertain": n["incertain"], "rejets": rejets})
    return lignes


def assembler3(places, sorties):
    """Les deux moitiés de chaque paire, mélangées, et la clé à part."""
    par_id = {p["id"]: p for p in places}
    items = [{**par_id[s["id"]], "paire": s["id"], "moitie": h, "texte": s[h]}
             for s in sorties for h in ("anodine", "probleme")]
    random.Random(GRAINE + 4).shuffle(items)
    cle = [{**x, "id": 50001 + k} for k, x in enumerate(items)]
    messages = [{"id": x["id"], "registre": x["registre"], "relation": "inconnu", "situation": ISOLEE,
                 "phrases": [x["texte"]]} for x in cle]
    return messages, cle


def _jsonl(chemin, lignes):
    with open(chemin, "w", encoding="utf-8", newline="\n") as f:
        for l in lignes:
            f.write(json.dumps(l, ensure_ascii=False) + "\n")


def main(action, base, dossier, positifs=None):
    if action == "verifier2":
        rejets = verifier2(*(json.loads(Path(x).read_text(encoding="utf-8")) for x in (base, dossier)))
        for i, motifs in rejets.items():
            if motifs:
                print(i, " ; ".join(motifs))
        print(sum(not m for m in rejets.values()), "conformes sur", len(rejets))
        return
    if action == "verifier3":
        rejets = verifier3(*(json.loads(Path(x).read_text(encoding="utf-8")) for x in (base, dossier)))
        for i, motifs in rejets.items():
            if motifs:
                print(i, " ; ".join(motifs))
        print(sum(not m for m in rejets.values()), "conformes sur", len(rejets))
        return
    base, d = lire(base), Path(dossier)
    charger = lambda nom: json.loads((d / nom).read_text(encoding="utf-8"))
    if action == "preparer":
        positifs, paires = preparer(base)
        ecrire(d / "sources-positifs.json", positifs)
        ecrire(d / "sources-paires.json", paires)
        print(len(positifs), "sources de positifs ;", len(paires), "sources de paires")
    elif action == "preparer3":
        entrees = preparer3(base)
        ecrire(d / "sources.json", entrees)
        for k in range(LOTS):
            ecrire(d / f"sources-{k + 1}.json",
                   [{c: v for c, v in e.items() if c not in ("codes", "message", "index")}
                    for e in entrees[k::LOTS]])
        print(len(entrees), "sources", Counter(c for e in entrees for c in e["codes"]))
    elif action == "controler3":
        redaction = [x for k in range(LOTS) for x in charger(f"redaction-{k + 1}.json")]
        lignes = ecarter(controler(base, charger("sources.json"), redaction))
        _jsonl(d / "positifs.jsonl", lignes)
        print(len(lignes), "variantes ;", sum(not l["rejets"] and not l["ecartee_pour"] for l in lignes), "gardées ;",
              sum(bool(l["ecartee_pour"]) for l in lignes), "écartées ;",
              Counter(m for l in lignes for m in l["rejets"]))
        print("gardées par critère rare", Counter(c for l in lignes
                                                  if not l["rejets"] and not l["ecartee_pour"]
                                                  for c in l["consensus"]["criteres"] if c in RARES))
    elif action == "echantillon":
        messages, cle = echantillon(lire(d / "positifs.jsonl"), {m["id"]: m["relation"] for m in base})
        ecrire(d / "a-annoter.json", messages)
        ecrire(d / "cle.json", cle)
        print(len(messages), "phrases à annoter", Counter(x["code"] for x in cle))
    elif action == "emplacements":
        ecrire(d / "emplacements.json", emplacements())
    elif action == "preparer4":
        places = emplacements(PAIRES4, 41001)
        for k in range(LOTS_PAIRES):
            ecrire(d / f"emplacements-{k + 1}.json", places[k::LOTS_PAIRES])
        print(len(places), "emplacements")
    elif action == "assembler4":
        lots = range(1, LOTS_PAIRES + 1)
        messages, cle = assembler3([x for k in lots for x in charger(f"emplacements-{k}.json")],
                                   [x for k in lots for x in charger(f"redaction-{k}.json")])
        ecrire(d / "cle.json", cle)
        for k in range(LOTS_PAIRES):
            ecrire(d / f"a-annoter-{k + 1}.json", messages[k::LOTS_PAIRES])
        print(len(messages), "phrases à annoter")
    elif action == "retenir":
        cle, notes = charger("cle.json"), []
        for k in range(1, LOTS_PAIRES + 1):
            notes += charger(f"annotations-sonnet-{k}.json")
        # L'essai 3, produit et annoté de la même façon. Trié à part : ses phrases
        # portent les mêmes numéros.
        essai = d.parent / "pilote-3"
        lignes = (retenir(base, *(json.loads((essai / n).read_text(encoding="utf-8"))
                                  for n in ("cle.json", "annotations-sonnet.json")))
                  + retenir(base, cle, notes))
        _jsonl(d / "paires.jsonl", lignes)
        print(len(lignes) // 2, "paires ;", sum(not l["rejets"] for l in lignes) // 2, "retenues ;",
              Counter(m for l in lignes[::2] for m in l["rejets"]))
        print("retenues par critère", Counter(l["code"] for l in lignes[::2] if not l["rejets"]))
    elif action == "assembler3":
        messages, cle = assembler3(charger("emplacements.json"), charger("redaction.json"))
        ecrire(d / "a-annoter.json", messages)
        ecrire(d / "cle.json", cle)
        print(len(messages), "phrases à annoter")
    elif action == "preparer2":
        paires = preparer2(base)
        ecrire(d / "sources-paires.json", paires)
        print(len(paires), "sources de paires")
    elif action == "assembler2":
        messages, cle = assembler2(charger("sources-paires.json"), charger("redaction-paires.json"),
                                   lire(positifs), {m["id"]: m["relation"] for m in base})
        ecrire(d / "a-annoter.json", messages)
        ecrire(d / "cle.json", cle)
        print(len(messages), "phrases à annoter")
    elif action == "controler":
        lignes = controler(base, charger("sources-positifs.json"), charger("redaction-positifs.json"))
        _jsonl(d / "positifs.jsonl", lignes)
        ecrire(d / "a-annoter-paires.json",
               composer(charger("sources-paires.json"), charger("redaction-paires.json")))
        print(len(lignes), "variantes ;", sum(not l["rejets"] for l in lignes), "gardées")
        for l in lignes:
            if l["rejets"]:
                print(l["rejets"], "|", l["indice"], "|", l["texte"])
    elif action == "bilan":
        annotations = {n: charger(f"annotations-{n}-paires.json") for n in ("opus", "sonnet")}
        lignes, memes, autres = bilan_paires(base, charger("sources-paires.json"),
                                             charger("a-annoter-paires.json"), annotations)
        _jsonl(d / "paires.jsonl", lignes)
        for sens in ("retirer", "ajouter"):
            s = [l for l in lignes if l["sens"] == sens]
            print(sens, len(s), "; effet obtenu", sum(l["effet_obtenu"] for l in s),
                  "; plus aucun critère", sum(l["sans_critere"] for l in s),
                  "; critères accordés", sum(l["criteres_accordes"] for l in s),
                  "; mot piège gardé", sum(l["piege_garde"] for l in s), "/", sum(bool(l["mot_piege"]) for l in s),
                  "; gardées", sum(not l["rejets"] for l in s))
        print("contrôle, phrases non modifiées : mêmes critères que la base", memes, "/", autres)
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main(*sys.argv[1:])
