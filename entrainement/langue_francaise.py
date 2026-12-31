"""CamemBERT figé et tête apprise : fichiers ONNX pour le navigateur.

Usage : python -m entrainement.langue_francaise exporter MODELE TETE.pt COUCHES SORTIE.onnx FORME   (environnement archives-locales/langue/venv)
COUCHES : celles que lit la tête, par exemple 4,8,12. FORME : « serre » (4 bits, calculés à chaque phrase : peu de mémoire)
ou « deplie » (4 bits dépliés au chargement : plus rapide, mais quatre octets par poids en mémoire).
Règle : docs/superpowers/specs/2026-12-31-modele-plus-gros-design.md
"""
import json
import sys
from pathlib import Path

import numpy as np

from entrainement.langue import BLOC, LONGUEUR, _blocs, _serrer


def exporter(source, tete, couches, sortie, forme):
    import onnx
    import torch
    from onnx import TensorProto as T, helper as h, numpy_helper as nh
    from safetensors.torch import load_file
    config = json.loads((Path(source) / "config.json").read_text(encoding="utf-8"))
    P = {k.removeprefix("roberta."): v.float().numpy() for k, v in load_file(str(Path(source) / "model.safetensors")).items()}
    Q = {k: v.float().numpy() for k, v in torch.load(tete, map_location="cpu").items()}
    lues = [int(c) for c in couches.split(",")]
    dim, nt = config["hidden_size"], config["num_attention_heads"]
    noeuds, constantes, compteur = [], {}, iter(range(10**6))

    def const(nom, v):
        constantes.setdefault(nom, nh.from_array(np.asarray(v), nom))
        return nom

    def op(genre, *entrees, domaine="", **attributs):
        r = f"v{next(compteur)}"
        noeuds.append(h.make_node(genre, list(entrees), [r], domain=domaine, **attributs))
        return r

    def lineaire(x, nom):
        w = P[nom + ".weight"]
        q, pas = _blocs(w)
        n, k = w.shape
        if forme == "serre":
            y = op("MatMulNBits", x, const(nom + ".b", _serrer((q + 8).astype(np.uint8))), const(nom + ".p", pas.reshape(-1)),
                   domaine="com.microsoft", K=k, N=n, bits=4, block_size=BLOC, accuracy_level=4)
        else:
            r = op("Mul", op("Cast", const(nom + ".b", q.reshape(n, -1, BLOC)), to=T.FLOAT), const(nom + ".p", pas.reshape(n, -1, 1)))
            y = op("MatMul", x, op("Transpose", op("Reshape", r, const(f"forme.{n}.{k}", np.array([n, k]))), perm=[1, 0]))
        return op("Add", y, const(nom + ".c", P[nom + ".bias"]))

    def plein(x, nom):  # la tête, petite, en 16 bits
        w = op("Cast", const(nom + ".w", Q[nom + ".weight"].T.astype(np.float16)), to=T.FLOAT)
        return op("Add", op("MatMul", x, w), const(nom + ".c", Q[nom + ".bias"]))

    def norme(x, nom, D, eps):
        return op("LayerNormalization", x, const(nom + ".nw", D[nom + ".weight"]), const(nom + ".nc", D[nom + ".bias"]), axis=-1, epsilon=float(eps))

    gelu = lambda x: op("Gelu", x, domaine="com.microsoft")
    eps, debut = config["layer_norm_eps"], config["pad_token_id"] + 1  # RoBERTa compte ses positions après celle du vide
    q, pas = _blocs(P["embeddings.word_embeddings.weight"])
    constantes["mots.b"] = h.make_tensor("mots.b", T.INT4, (q.shape[0], dim), _serrer(q).tobytes(), raw=True)
    mots = op("GatherBlockQuantized", "mots.b", "ids", const("mots.p", pas), domaine="com.microsoft", bits=4, block_size=BLOC, gather_axis=0, quantize_axis=1)
    qp, pp = _blocs(P["embeddings.position_embeddings.weight"])  # arrondies aussi, comme pendant l'apprentissage de la tête
    positions = (qp * pp[..., None]).reshape(len(qp), -1).astype(np.float32)[debut:debut + LONGUEUR] + P["embeddings.token_type_embeddings.weight"][0]
    zero = const("zero", np.array([0]))
    x = norme(op("Add", mots, op("Slice", const("positions", positions), zero, op("Shape", "ids", start=1, end=2), zero)), "embeddings.LayerNorm", P, eps)
    decoupe, retour = const("decoupe", np.array([0, 0, nt, dim // nt])), const("retour", np.array([0, 0, dim]))
    racine, etats = const("racine", np.float32(np.sqrt(dim // nt))), {0: x}
    for i in range(max(lues)):
        c = f"encoder.layer.{i}."
        a, b, v = (op("Transpose", op("Reshape", lineaire(x, c + "attention.self." + n), decoupe), perm=p)
                   for n, p in (("query", [0, 2, 1, 3]), ("key", [0, 2, 3, 1]), ("value", [0, 2, 1, 3])))
        s = op("Softmax", op("Div", op("MatMul", a, b), racine), axis=-1)
        y = op("Reshape", op("Transpose", op("MatMul", s, v), perm=[0, 2, 1, 3]), retour)
        x = norme(op("Add", x, lineaire(y, c + "attention.output.dense")), c + "attention.output.LayerNorm", P, eps)
        x = norme(op("Add", x, lineaire(gelu(lineaire(x, c + "intermediate.dense")), c + "output.dense")), c + "output.LayerNorm", P, eps)
        etats[i + 1] = x
    y = gelu(plein(op("Concat", *(norme(etats[c], f"normes.{i}", Q, 1e-5) for i, c in enumerate(lues)), axis=-1), "entree"))
    a = op("Transpose", op("Softmax", plein(y, "regard"), axis=1), perm=[0, 2, 1])
    r = op("Flatten", op("MatMul", a, y), axis=1)
    r = plein(gelu(plein(r, "fin.1")), "fin.4")
    noeuds.append(h.make_node("Identity", [r], ["notes"]))
    graphe = h.make_graph(noeuds, "langue", [h.make_tensor_value_info("ids", T.INT64, [1, "n"])],
                          [h.make_tensor_value_info("notes", T.FLOAT, [1, len(Q["fin.4.bias"])])], list(constantes.values()))
    onnx.save(h.make_model(graphe, opset_imports=[h.make_opsetid("", 17), h.make_opsetid("com.microsoft", 1)], ir_version=10), sortie)
    print(sortie, Path(sortie).stat().st_size)


if __name__ == "__main__":
    {"exporter": exporter}[sys.argv[1]](*sys.argv[2:])
