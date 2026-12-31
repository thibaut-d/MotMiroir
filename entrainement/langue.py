"""Petit modèle de langue ajouté au sac de mots : fichier ONNX à 4 bits, lecture et mélange des notes.

Usage : python -m entrainement.langue exporter POIDS.pt CONFIG_ET_JETONS SORTIE   (environnement archives-locales/langue/venv ; SORTIE : dossier)
        python -m entrainement.langue navigateur LANGUE.onnx SORTIE.onnx   (mêmes poids, calcul rapide dans le navigateur)
Règle : docs/superpowers/specs/2026-12-30-sens-des-mots-design.md

La note de la couleur est celle du modèle de langue plus la moitié de celle du sac de mots, avant la courbe en S.
Depuis le 31 décembre 2026, les raisons sont mélangées de la même façon (« raisons_melangees »). Le modèle en service vient de
entrainement/langue_francaise.py ; les commandes ci-dessus refont l'ancien, multilingual-e5-small.
"""
import json
import sys
from pathlib import Path

import numpy as np

PART_DU_SAC = 0.5
BLOC, POSITIONS, LONGUEUR = 32, 130, 96


def entree(texte, registre):
    return texte if registre == "non_precise" else f"{registre} : {texte}"


class Langue:
    """Notes du modèle de langue pour chaque question, avant la courbe en S ; gardées en mémoire."""

    def __init__(self, dossier, fichier="langue.onnx"):
        import onnxruntime
        from tokenizers import Tokenizer
        d = Path(dossier)
        options = onnxruntime.SessionOptions()
        options.intra_op_num_threads = 4
        self.session = onnxruntime.InferenceSession(str(d / fichier), options, providers=["CPUExecutionProvider"])
        self.jeton = Tokenizer.from_file(str(d / "jetons.json"))
        self.jeton.enable_truncation(LONGUEUR)
        self.tetes = json.loads((d / "tetes.json").read_text(encoding="utf-8"))
        self.notes = {}

    def lire(self, textes):
        """Un texte à la fois, comme dans le navigateur."""
        for t in textes:
            if t not in self.notes:
                ids = np.array([self.jeton.encode(t).ids], dtype=np.int64)
                self.notes[t] = dict(zip(self.tetes, self.session.run(None, {"ids": ids})[0][0].tolist()))

    def __call__(self, texte, registre):
        t = entree(texte, registre)
        self.lire([t])
        return self.notes[t]


def _blocs(w):
    """(entiers de -8 à 7, pas) par blocs de 32 : même arrondi que essais/langue_reduire.py."""
    n, d = w.shape
    x = np.pad(w, ((0, 0), (0, -d % BLOC))).reshape(n, -1, BLOC)
    extreme = np.take_along_axis(x, np.abs(x).argmax(2)[..., None], 2)
    pas = extreme / -8
    pas[pas == 0] = 1
    return np.clip(np.round(x / pas), -8, 7).astype(np.int8), pas[..., 0].astype(np.float32)


def _serrer(q):
    """Deux nombres de 4 bits par octet, le premier dans la moitié basse."""
    q = q.reshape(*q.shape[:-1], -1, 2).astype(np.uint8) & 15
    return q[..., 0] | q[..., 1] << 4


def exporter(poids, source, sortie):
    import onnx
    import torch
    from onnx import TensorProto as T, helper as h, numpy_helper as nh
    P = {k: v.float().numpy() for k, v in torch.load(poids, map_location="cpu").items()}
    config = json.loads((Path(source) / "config.json").read_text(encoding="utf-8"))
    sortie = Path(sortie)
    dim, tetes_attention = config["hidden_size"], config["num_attention_heads"]
    couches = 1 + max(int(k.split(".")[3]) for k in P if k.startswith("corps.encoder.layer."))
    noeuds, constantes, compteur = [], [], iter(range(10**6))

    def const(nom, v):
        constantes.append(nh.from_array(np.asarray(v), nom))
        return nom

    def op(genre, *entrees, domaine="", **attributs):
        r = f"v{next(compteur)}"
        noeuds.append(h.make_node(genre, list(entrees), [r], domain=domaine, **attributs))
        return r

    def lineaire(x, nom):
        q, pas = _blocs(P[nom + ".weight"])
        n, k = P[nom + ".weight"].shape
        b = const(nom + ".b", _serrer((q + 8).astype(np.uint8)))
        y = op("MatMulNBits", x, b, const(nom + ".p", pas.reshape(-1)), domaine="com.microsoft", K=k, N=n, bits=4, block_size=BLOC, accuracy_level=4)
        return op("Add", y, const(nom + ".c", P[nom + ".bias"]))

    def norme(x, nom):
        return op("LayerNormalization", x, const(nom + ".w", P[nom + ".weight"]), const(nom + ".c", P[nom + ".bias"]), axis=-1, epsilon=float(config["layer_norm_eps"]))

    gardes = json.loads((sortie / "gardes.json").read_text(encoding="utf-8"))
    q, pas = _blocs(P["corps.embeddings.word_embeddings.weight"][gardes])
    constantes.append(h.make_tensor("mots.b", T.INT4, (len(gardes), dim), _serrer(q).tobytes(), raw=True))
    mots = op("GatherBlockQuantized", "mots.b", "ids", const("mots.p", pas), domaine="com.microsoft", bits=4, block_size=BLOC, gather_axis=0, quantize_axis=1)
    longueur = op("Shape", "ids", start=1, end=2)
    positions = P["corps.embeddings.position_embeddings.weight"][:POSITIONS] + P["corps.embeddings.token_type_embeddings.weight"][0]
    x = op("Add", mots, op("Slice", const("positions", positions), const("zero", np.array([0])), longueur, "zero"))
    x = norme(x, "corps.embeddings.LayerNorm")
    forme, retour = const("forme", np.array([0, 0, tetes_attention, dim // tetes_attention])), const("retour", np.array([0, 0, dim]))
    racine = const("racine", np.float32(np.sqrt(dim // tetes_attention)))
    for i in range(couches):
        c = f"corps.encoder.layer.{i}."
        a, b, v = (op("Transpose", op("Reshape", lineaire(x, c + "attention.self." + n), forme), perm=p) for n, p in (("query", [0, 2, 1, 3]), ("key", [0, 2, 3, 1]), ("value", [0, 2, 1, 3])))
        s = op("Softmax", op("Div", op("MatMul", a, b), racine), axis=-1)
        y = op("Reshape", op("Transpose", op("MatMul", s, v), perm=[0, 2, 1, 3]), retour)
        x = norme(op("Add", x, lineaire(y, c + "attention.output.dense")), c + "attention.output.LayerNorm")
        y = lineaire(op("Gelu", lineaire(x, c + "intermediate.dense"), domaine="com.microsoft"), c + "output.dense")
        x = norme(op("Add", x, y), c + "output.LayerNorm")
    m = op("ReduceMean", x, axes=[1], keepdims=0)
    noeuds.append(h.make_node("Gemm", [m, const("tete.w", P["tete.weight"]), const("tete.c", P["tete.bias"])], ["notes"], transB=1))
    graphe = h.make_graph(noeuds, "langue", [h.make_tensor_value_info("ids", T.INT64, [1, "n"])], [h.make_tensor_value_info("notes", T.FLOAT, [1, len(P["tete.bias"])])], constantes)
    modele = h.make_model(graphe, opset_imports=[h.make_opsetid("", 17), h.make_opsetid("com.microsoft", 1)], ir_version=10)
    onnx.save(modele, str(sortie / "langue.onnx"))
    print("couches", couches, "octets", (sortie / "langue.onnx").stat().st_size)


def navigateur(entree, sortie):
    """Mêmes poids à 4 bits, dépliés une fois au chargement au lieu d'à chaque phrase : environ trois fois plus rapide dans le navigateur.

    Le moteur ne sait pas déplier d'avance les blocs de 4 bits : un octet par poids, que la compression du site ramène à la même taille.
    """
    import onnx
    from onnx import TensorProto as T, helper as h, numpy_helper as nh
    modele = onnx.load(entree)
    constantes, noeuds = {i.name: i for i in modele.graph.initializer}, []
    for n in modele.graph.node:
        if n.op_type != "MatMulNBits":
            noeuds.append(n)
            continue
        a = {x.name: h.get_attribute_value(x) for x in n.attribute}
        N, K, (x, b, p) = a["N"], a["K"], n.input
        assert K % a["block_size"] == 0, "bloc incomplet"
        octets = nh.to_array(constantes.pop(b)).reshape(N, -1, 1)
        entiers = np.concatenate([octets & 15, octets >> 4], 2).astype(np.int8) - 8
        pas = nh.to_array(constantes.pop(p))
        constantes[b] = nh.from_array(entiers.reshape(N, -1, a["block_size"]), b)
        constantes[p] = nh.from_array(pas.reshape(N, -1, 1), p)
        constantes[f"forme.{N}.{K}"] = nh.from_array(np.array([N, K]), f"forme.{N}.{K}")
        noeuds += [h.make_node("Cast", [b], [b + ".r"], to=T.FLOAT), h.make_node("Mul", [b + ".r", p], [b + ".m"]),
                   h.make_node("Reshape", [b + ".m", f"forme.{N}.{K}"], [b + ".n"]), h.make_node("Transpose", [b + ".n"], [b + ".t"], perm=[1, 0]),
                   h.make_node("MatMul", [x, b + ".t"], list(n.output))]
    graphe = h.make_graph(noeuds, "langue", modele.graph.input, modele.graph.output, list(constantes.values()))
    onnx.save(h.make_model(graphe, opset_imports=modele.opset_import, ir_version=modele.ir_version), sortie)


if __name__ == "__main__":
    {"exporter": exporter, "navigateur": navigateur}[sys.argv[1]](*sys.argv[2:])
