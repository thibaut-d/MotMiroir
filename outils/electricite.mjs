// Temps processeur du modèle de langue sur un message de quatre phrases : d’où viennent les chiffres d’électricité de app/experience.html.
// Le temps processeur ne compte pas l’attente due aux autres programmes. Usage : node outils/electricite.mjs
import fs from "node:fs"; import {fileURLToPath, pathToFileURL} from "node:url";
const A=fileURLToPath(new URL("../app/langue/", import.meta.url));
const ort=await import(pathToFileURL(A+"ort.wasm.bundle.min.mjs").href);
await import(pathToFileURL(A+"decoupe.js").href);
ort.env.wasm.numThreads=1; ort.env.wasm.wasmBinary=fs.readFileSync(A+"ort-wasm-simd-threaded.wasm");
const s=await ort.InferenceSession.create(new Uint8Array(fs.readFileSync(A+"langue.onnx")),{executionProviders:["wasm"]});
const d=globalThis.MotMiroirDecoupe.creer(JSON.parse(fs.readFileSync(A+"jetons.json","utf8")));
const P=["Salut Thomas.","Tu arrives toujours en retard aux réunions.","Tu ne préviens jamais personne.","Est-ce qu'on peut en parler cet après-midi ?"];
const un=async t=>{const i=d(t);await s.run({ids:new ort.Tensor("int64",BigInt64Array.from(i,BigInt),[1,i.length])});return i.length};
for(const t of P) await un(t);
const r=[];
for(let k=0;k<25;k++){const c=process.cpuUsage(),h=performance.now();let n=0;for(const t of P)n+=await un(t);const u=process.cpuUsage(c);r.push([(u.user+u.system)/1000,performance.now()-h,n]);}
const med=i=>r.map(x=>x[i]).sort((a,b)=>a-b)[12];
console.log("message de 4 phrases, jetons",r[0][2],"| temps processeur médian ms",med(0).toFixed(0),"| min",Math.min(...r.map(x=>x[0])).toFixed(0),"| temps horloge médian ms",med(1).toFixed(0));
const s0=med(0)/1000; console.log("à 45 W :",(s0*45/3600).toFixed(4),"Wh");
