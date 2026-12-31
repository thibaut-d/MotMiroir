"""CamemBERT figé et tête apprise : fichiers ONNX pour le navigateur.

Usage : python -m entrainement.langue_francaise extremes MODELE PHRASES.jsonl   (une fois par modèle, avant la forme « octets »)
        python -m entrainement.langue_francaise exporter MODELE TETE.pt COUCHES SORTIE.onnx FORME   (environnement archives-locales/langue/venv)
COUCHES : celles que lit la tête, par exemple 4,8,12. FORME : « serre » (4 bits, calculés à chaque phrase : peu de mémoire)
« deplie » (4 bits dépliés au chargement : plus rapide, mais quatre octets par poids en mémoire)
ou « octets » (8 bits, calculés en entiers : un octet par poids en mémoire, fichier plus gros ;
« octets6 » n'en utilise que 6 : même mémoire, moins à télécharger).
Règle : docs/superpowers/specs/2026-12-31-modele-plus-gros-design.md
"""
import json
import sys
from pathlib import Path

import numpy as np

from entrainement.langue import BLOC, LONGUEUR, _blocs, _serrer


A_PART = 32


def extremes(source, phrases):
    """Plus grande valeur de chaque dimension à l'entrée de chaque calcul, sur 3 000 phrases d'apprentissage : écrit MODELE/extremes.npz."""
    import torch
    from transformers import AutoModel, AutoTokenizer
    jeton, r = AutoTokenizer.from_pretrained(source), {}
    corps = AutoModel.from_pretrained(source, add_pooling_layer=False, dtype=torch.float32).eval()
    gpu = "cuda" if torch.cuda.is_available() else "cpu"
    corps.to(gpu)

    def crochet(nom):
        def voir(_, e):
            m = e[0].detach().reshape(-1, e[0].shape[-1]).abs().amax(0)
            r[nom] = torch.maximum(r[nom], m) if nom in r else m
        return voir

    for nom, m in corps.named_modules():
        if isinstance(m, torch.nn.Linear) and not nom.endswith((".key", ".value")):
            m.register_forward_pre_hook(crochet(nom))
    textes = [json.loads(l)["texte"] for l in open(phrases, encoding="utf-8")]
    textes = textes[::max(1, len(textes) // 3000)]
    with torch.no_grad():
        for t in textes:  # une par une : le remplissage aurait ses propres valeurs extrêmes
            corps(**jeton(t, truncation=True, max_length=LONGUEUR, return_tensors="pt").to(gpu))
    np.savez(Path(source) / "extremes.npz", **{k: v.cpu().numpy() for k, v in r.items()})


def exporter(source, tete, couches, sortie, forme):
    import onnx
    import torch
    from onnx import TensorProto as T, helper as h, numpy_helper as nh
    from safetensors.torch import load_file
    config = json.loads((Path(source) / "config.json").read_text(encoding="utf-8"))
    P = {k.removeprefix("roberta."): v.float().numpy() for k, v in load_file(str(Path(source) / "model.safetensors")).items()}
    # Plusieurs têtes, séparées par des virgules : la note est leur moyenne, le gros calcul reste unique.
    Q = {f"{i}.{k}": v.float().numpy() for i, f in enumerate(tete.split(",")) for k, v in torch.load(f, map_location="cpu").items()}
    lues = [int(c) for c in couches.split(",")]
    extremes = np.load(Path(source) / "extremes.npz") if forme.startswith("octets") else {}
    dim, nt = config["hidden_size"], config["num_attention_heads"]
    noeuds, constantes, arrondis, compteur = [], {}, {}, iter(range(10**6))

    def const(nom, v):
        constantes.setdefault(nom, nh.from_array(np.asarray(v), nom))
        return nom

    def op(genre, *entrees, domaine="", **attributs):
        r = f"v{next(compteur)}"
        noeuds.append(h.make_node(genre, list(entrees), [r], domain=domaine, **attributs))
        return r

    def lineaire(x, nom):
        w = P[nom + ".weight"]
        n, k = w.shape
        if forme.startswith("octets"):
            haut = 2 ** (int(forme[6:] or 8) - 1) - 1
            if x not in arrondis:  # question, clé et valeur lisent la même entrée
                # Quelques dimensions, toujours les mêmes, ont des valeurs extrêmes : calculées à part, elles n'écrasent plus les autres.
                a_part = np.sort(np.argsort(-extremes[nom.replace(".key", ".query").replace(".value", ".query")])[:A_PART])
                reste = np.ones(k, np.float32); reste[a_part] = 0
                r = [f"v{next(compteur)}" for _ in range(3)]
                noeuds.append(h.make_node("DynamicQuantizeLinear", [op("Mul", x, const(nom + ".reste", reste))], r))
                arrondis[x] = r, a_part, op("Gather", x, const(nom + ".part", a_part), axis=2)
            (xq, xs, xz), a_part, xp = arrondis[x]
            v = w.copy(); v[:, a_part] = 0
            pas = np.maximum(np.abs(v).max(1), 1e-8) / haut
            y = op("Cast", op("MatMulInteger", xq, const(nom + ".b", np.round(v / pas[:, None]).astype(np.int8).T), xz), to=T.FLOAT)
            y = op("Add", op("Mul", y, op("Mul", xs, const(nom + ".p", pas.astype(np.float32)))), op("MatMul", xp, op("Cast", const(nom + ".e", w[:, a_part].T.astype(np.float16)), to=T.FLOAT)))
            return op("Add", y, const(nom + ".c", P[nom + ".bias"]))
        q, pas = _blocs(w)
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
    avis = []
    for t in range(len(tete.split(","))):
        y = gelu(plein(op("Concat", *(norme(etats[c], f"{t}.normes.{i}", Q, 1e-5) for i, c in enumerate(lues)), axis=-1), f"{t}.entree"))
        a = op("Transpose", op("Softmax", plein(y, f"{t}.regard"), axis=1), perm=[0, 2, 1])
        r = op("Flatten", op("MatMul", a, y), axis=1)
        avis.append(plein(gelu(plein(r, f"{t}.fin.1")), f"{t}.fin.4"))
    noeuds.append(h.make_node("Mean", avis, ["notes"]))
    graphe = h.make_graph(noeuds, "langue", [h.make_tensor_value_info("ids", T.INT64, [1, "n"])],
                          [h.make_tensor_value_info("notes", T.FLOAT, [1, len(Q["0.fin.4.bias"])])], list(constantes.values()))
    onnx.save(h.make_model(graphe, opset_imports=[h.make_opsetid("", 17), h.make_opsetid("com.microsoft", 1)], ir_version=10), sortie)
    print(sortie, Path(sortie).stat().st_size)


if __name__ == "__main__":
    {"exporter": exporter, "extremes": extremes}[sys.argv[1]](*sys.argv[2:])
