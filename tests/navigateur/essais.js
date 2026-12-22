"use strict";
const ecarts = [];
let total = 0;
function egal(obtenu, attendu, nom) {
  total++;
  const a = JSON.stringify(obtenu), b = JSON.stringify(attendu);
  if (a !== b) ecarts.push(nom + " : obtenu " + String(a).slice(0, 400) + " ; attendu " + String(b).slice(0, 400));
}
function vrai(valeur, nom) { egal(!!valeur, true, nom); }
function leve(f, nom) {
  let message = null;
  try { f(); } catch (e) { message = e.message; }
  vrai(message !== null, nom);
}
function finir() {
  const tete = ecarts.length ? "TESTS ECHEC " + ecarts.length + "/" + total : "TESTS OK " + total + "/" + total;
  console.log(tete + "\n" + ecarts.join("\n"));
}
window.addEventListener("error", (e) => { ecarts.push("erreur : " + e.message); total++; finir(); });
window.addEventListener("unhandledrejection", (e) => { ecarts.push("promesse : " + (e.reason && e.reason.stack)); total++; finir(); });

// Remplace le réseau : chaque appel est noté, et REPONSES[chemin] décide de la réponse.
const APPELS = [], REPONSES = {};
window.fetch = async (url, options) => {
  APPELS.push({ url, corps: options && options.body ? JSON.parse(options.body) : null });
  const r = REPONSES[url];
  if (!r) throw new TypeError("réseau coupé");
  const [code, corps] = typeof r === "function" ? await r() : r;
  return { ok: code < 400, status: code, json: async () => corps };
};
window.MOTMIROIR_ESSAI = true;
