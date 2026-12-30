"""Petit modèle de langue, étape 4 : vocabulaire français et poids arrondis, simulés, puis notes des jeux déjà ouverts.

Usage : PYTHONPATH=. python entrainement/essais/langue_reduire.py DOSSIER MODELE NOM COUCHES MOTS BITS BITS_VOCABULAIRE   (NOM : langue-…, sans extension)
"""
import json
import pickle
import re
import sys
import unicodedata
from collections import Counter
from pathlib import Path

import numpy as np
import torch

from entrainement.essais.langue_apprendre import Lecteur, gpu, noter
from transformers import AutoTokenizer

S, source, nom = Path(sys.argv[1]), sys.argv[2], sys.argv[3]
couches, combien, bits, bits_voc = map(int, sys.argv[4:8])
BLOC = 32


def arrondir(w, bits, bloc=BLOC):
    """Arrondi symétrique par blocs de la dernière dimension, comme MatMulNBits."""
    if bits >= 16:
        return w
    n, d = w.shape
    x = torch.nn.functional.pad(w, (0, -d % bloc)).reshape(n, -1, bloc)
    haut = 2 ** (bits - 1)
    extreme = x.gather(2, x.abs().argmax(2, keepdim=True))
    pas = extreme / -haut
    pas = torch.where(pas == 0, torch.ones_like(pas), pas)
    return (torch.clamp(torch.round(x / pas), -haut, haut - 1) * pas).reshape(n, -1)[:, :d]


def vocabulaire(jeton, combien):
    """Morceaux les plus utiles : ceux de nos phrases, puis des mots français les plus courants, et tous les caractères seuls."""
    textes = [json.loads(l)["texte"] for l in open(S / "langue.jsonl", encoding="utf-8")]
    n = Counter(i for l in jeton(textes, add_special_tokens=False)["input_ids"] for i in l)
    n.update({i: k * 0.3 for i, k in Counter(i for l in jeton([t.lower() for t in textes], add_special_tokens=False)["input_ids"] for i in l).items()})
    mots = []
    with open("archives-locales/vecteurs/cc.fr.300.200k.vec", encoding="utf-8", errors="replace") as f:
        next(f)
        for ligne in f:
            m = ligne.split(" ", 1)[0]
            if re.fullmatch(r"[^\W\d_]+(?:['’-][^\W\d_]+)*", m):
                mots.append(m)
            if len(mots) == 60000:
                break
    for rang, l in enumerate(jeton(mots, add_special_tokens=False)["input_ids"]):
        for i in l:
            n[i] += 3000 / (rang + 100)
    pieces = jeton.convert_ids_to_tokens(list(range(len(jeton))))
    latin = lambda c: ord(c) < 0x250 or unicodedata.category(c)[0] in "PS"
    seuls = {i for i, p in enumerate(pieces) if len(p.lstrip("▁")) <= 1 and all(map(latin, p.lstrip("▁")))}
    gardes = set(jeton.all_special_ids) | {i for i in seuls if i in n or all(ord(c) < 0x250 for c in pieces[i].lstrip("▁"))}
    for i, _ in n.most_common():
        if len(gardes) >= combien:
            break
        gardes.add(i)
    return sorted(gardes), sum(k for i, k in n.items() if i in gardes) / sum(n.values()), len(n)


def main():
    from tokenizers import Tokenizer
    jeton = AutoTokenizer.from_pretrained(source)
    modele = Lecteur(source, couches, len(json.loads((S / "tetes.json").read_text(encoding="utf-8"))))
    modele.load_state_dict({k: v.float() for k, v in torch.load(S / f"{nom}.pt").items()})
    gardes, part, vus = vocabulaire(jeton, combien)
    # Découpage refait avec le seul vocabulaire gardé : un mot rare se coupe en morceaux plus petits.
    j = json.loads((Path(source) / "tokenizer.json").read_text(encoding="utf-8"))
    assert j["model"]["type"] == "Unigram"
    voc = j["model"]["vocab"]
    j["model"]["vocab"] = [voc[i] for i in gardes]
    rang = {i: r for r, i in enumerate(gardes)}
    j["model"]["unk_id"] = rang[j["model"]["unk_id"]]
    j["added_tokens"] = [{**a, "id": rang[a["id"]]} for a in j["added_tokens"] if a["id"] in rang]
    for t in j["post_processor"].get("special_tokens", {}).values():
        t["ids"] = [rang[i] for i in t["ids"]]
    (S / f"{nom}-{combien}.tokenizer.json").write_text(json.dumps(j, ensure_ascii=False), encoding="utf-8")
    d = S / f"{nom}-v{combien}"
    d.mkdir(exist_ok=True)
    (d / "gardes.json").write_text(json.dumps(gardes), encoding="utf-8")
    (d / "jetons.json").write_text(json.dumps(j, ensure_ascii=False), encoding="utf-8")
    (d / "tetes.json").write_text((S / "tetes.json").read_text(encoding="utf-8"), encoding="utf-8")
    from transformers import PreTrainedTokenizerFast
    petit = PreTrainedTokenizerFast(tokenizer_object=Tokenizer.from_file(str(S / f"{nom}-{combien}.tokenizer.json")), pad_token="<pad>", unk_token="<unk>", bos_token="<s>", eos_token="</s>", cls_token="<s>", sep_token="</s>")
    e = modele.corps.embeddings
    table = torch.nn.Embedding(len(gardes), e.word_embeddings.embedding_dim, padding_idx=petit.pad_token_id)
    table.weight.data = arrondir(e.word_embeddings.weight.data[gardes], bits_voc)
    e.word_embeddings = table
    poids = 0
    for m in modele.corps.encoder.modules():
        if isinstance(m, torch.nn.Linear):
            m.weight.data = arrondir(m.weight.data, bits); poids += m.weight.numel()
    modele.to(gpu)
    octets = poids * (bits / 8 + 1 / BLOC) + len(gardes) * 384 * (bits_voc / 8 + 1 / BLOC)
    jeux = pickle.load(open(S / "jeux.pkl", "rb"))
    np.savez(S / f"{nom}-v{combien}-b{bits}-{bits_voc}.npz", **{k: noter(modele, petit, [t for t, _ in v]) for k, v in jeux.items()})
    print(f"{nom} : {len(gardes)} morceaux ({part:.4f} des usages, {vus} vus), {bits}/{bits_voc} bits, environ {octets / 1e6:.1f} Mo", flush=True)


if __name__ == "__main__":
    main()
