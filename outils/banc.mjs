import { constants, setPriority } from "node:os";
// Exécute le code servi par la page (app/) sur les phrases lues en entrée : réponses et temps de calcul. Lancé par entrainement/banc.py.
import { readFileSync } from "node:fs";
import { gzipSync } from "node:zlib";
import { join } from "node:path";
import { pathToFileURL } from "node:url";
import { runInThisContext } from "node:vm";

const app = process.argv[2], lire = (nom, forme) => readFileSync(join(app, nom), forme);
globalThis.window = globalThis;
for (const f of ["lexiques.js", "modele.js", "modele-donnees.js", "langue/reglage.js", "langue/decoupe.js"]) runInThisContext(lire(f, "utf8"));
const ort = await import(pathToFileURL(join(app, "langue/ort.wasm.bundle.min.mjs")).href);
ort.env.wasm.numThreads = 1;
ort.env.logLevel = "error";
ort.env.wasm.wasmBinary = lire("langue/ort-wasm-simd-threaded.wasm");
const session = await ort.InferenceSession.create(new Uint8Array(lire("langue/langue.onnx")), { executionProviders: ["wasm"] });
const decouper = MotMiroirDecoupe.creer(JSON.parse(lire("langue/jetons.json", "utf8"))), tetes = JSON.parse(lire("langue/tetes.json", "utf8"));
const M = MOTMIROIR_MODELE, MM = MotMiroir, R = MOTMIROIR_LANGUE, phrases = JSON.parse(readFileSync(0, "utf8")), ESSAIS = +process.argv[3];
if (ESSAIS > 1) setPriority(constants.priority.PRIORITY_ABOVE_NORMAL); // un seul fil, pendant une minute : moins gêné par les autres programmes

async function notes(texte, registre) {
  const ids = decouper(registre === "non_precise" ? texte : registre + " : " + texte);
  const r = await session.run({ ids: new ort.Tensor("int64", BigInt64Array.from(ids, BigInt), [1, ids.length]) });
  return Object.fromEntries(tetes.map((n, i) => [n, r.notes.data[i]]));
}

// Le meilleur de plusieurs essais : la mesure porte sur le code, pas sur la charge de la machine.
async function chrono(f) {
  let mieux = Infinity, r;
  for (let k = 0; k < ESSAIS; k++) { const t = performance.now(); r = await f(); mieux = Math.min(mieux, performance.now() - t); }
  return [r, mieux];
}

const reponses = { "deux-vitesses": [], rapide: [], langue: [] }, temps = { sac: [], langue: [] };
await notes("Mise en route.", "proche");
for (const [t, r] of phrases) {
  const [a, sac] = await chrono(() => MM.analyser(M, t, r)), [n, langue] = await chrono(() => notes(MM.sansCitations(t), r));
  temps.sac.push(sac);
  temps.langue.push(langue);
  for (const [nom, x] of [["deux-vitesses", MM.analyser(M, t, r, { notes: n, ...R.melange })], ["rapide", a], ["langue", MM.analyser(M, t, r, { notes: n, ...R.seule })]]) {
    reponses[nom].push([x.teinte, x.criteres]);
  }
}
const quantile = (l, q) => { const s = [...l].sort((a, b) => a - b); return +s[Math.min(s.length - 1, Math.floor(q * s.length))].toFixed(2); };
const mo = (...noms) => +(noms.reduce((s, n) => s + gzipSync(lire(n), { level: 9 }).length, 0) / 1e6).toFixed(1);
const petit = mo("modele-donnees.js", "lexiques.js");
const grand = mo("langue/langue.onnx", "langue/jetons.json", "langue/ort.wasm.bundle.min.mjs", "langue/ort-wasm-simd-threaded.wasm");
const S = { ms: quantile(temps.sac, 0.5), ms_95: quantile(temps.sac, 0.95) }, L = { ms: quantile(temps.langue, 0.5), ms_95: quantile(temps.langue, 0.95) };
console.log(JSON.stringify({ phrases: phrases.length, node: process.version, modes: {
  "deux-vitesses": { ...L, premiere_ms: S.ms, mo: +(petit + grand).toFixed(1) }, rapide: { ...S, mo: petit }, langue: { ...L, mo: +(petit + grand).toFixed(1) } }, reponses }));
