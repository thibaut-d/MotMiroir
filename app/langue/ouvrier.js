// Processus séparé : charge le petit modèle de langue et répond aux questions de client.js. Rien ne quitte l'appareil.
import * as ort from "./ort.wasm.bundle.min.mjs";
import "./decoupe.js";

const lire = async (nom, forme) => {
  const r = await fetch(new URL(nom, import.meta.url));
  if (!r.ok) throw new Error(nom + " : " + r.status);
  return r[forme]();
};

ort.env.wasm.numThreads = 1; // plusieurs fils demanderaient des en-têtes de plus au serveur
ort.env.wasm.wasmPaths = { wasm: new URL("ort-wasm-simd-threaded.wasm", import.meta.url).href };

const pret = (async () => {
  const [jetons, tetes, octets] = await Promise.all([lire("jetons.json", "json"), lire("tetes.json", "json"), lire("langue.onnx", "arrayBuffer")]);
  const session = await ort.InferenceSession.create(new Uint8Array(octets), { executionProviders: ["wasm"] });
  return { session, decouper: globalThis.MotMiroirDecoupe.creer(jetons), rouge: tetes.indexOf("rouge") };
})();
pret.then(() => postMessage({ pret: true }), (e) => postMessage({ echec: String(e) }));

let file = Promise.resolve(); // une phrase à la fois
onmessage = ({ data: entree }) => {
  file = file.then(async () => {
    const { session, decouper, rouge } = await pret;
    const debut = performance.now(), ids = decouper(entree);
    const { notes } = await session.run({ ids: new ort.Tensor("int64", BigInt64Array.from(ids, BigInt), [1, ids.length]) });
    postMessage({ entree, note: notes.data[rouge], ms: performance.now() - debut });
  }).catch((e) => postMessage({ echec: String(e) }));
};
