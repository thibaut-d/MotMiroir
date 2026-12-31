// Modèle de langue, côté page : charge le processus séparé si le mode choisi en a besoin, et garde les notes déjà reçues.
// S'il ne peut pas se charger, le sac de mots prend le relais.
(function (global) {
  "use strict";
  const REGLAGE = global.MOTMIROIR_LANGUE, MODES = global.MotMiroirModes;
  const recues = new Map(), demandees = new Set(), abonnes = [];
  let mode = MODES.courant(), ouvrier = null, etat = "attente", chargee = false;

  const prevenir = () => { for (const f of abonnes) f(); };

  function arreter(raison) {
    etat = "absent";
    if (ouvrier) ouvrier.terminate();
    ouvrier = null;
    console.warn("Modèle de langue absent : " + raison);
    prevenir();
  }

  function demarrer() {
    chargee = true;
    if (!mode.langue || ouvrier || etat === "absent") return;
    try {
      ouvrier = new Worker("langue/ouvrier.js", { type: "module" });
    } catch (e) { return arreter(String(e)); }
    ouvrier.onerror = (e) => arreter(e.message || "chargement impossible");
    ouvrier.onmessage = ({ data }) => {
      if (data.echec) return arreter(data.echec);
      if (data.pret) etat = "pret";
      else {
        recues.set(data.entree, data.notes);
        demandees.delete(data.entree);
      }
      if (data.pret || !demandees.size) prevenir();
    };
    for (const entree of demandees) ouvrier.postMessage(entree);
  }

  // Notes de la phrase et réglages du mode, si elles sont connues ; sinon elles sont demandées et les abonnés prévenus à leur arrivée.
  function notes(texte, registre) {
    if (!mode.langue) return undefined;
    const entree = registre === "non_precise" ? texte : registre + " : " + texte;
    if (recues.has(entree)) return Object.assign({ notes: recues.get(entree) }, REGLAGE[mode.langue]);
    if (etat !== "absent" && !demandees.has(entree)) {
      demandees.add(entree);
      if (ouvrier) ouvrier.postMessage(entree);
    }
    return undefined;
  }

  // Le choix a pu changer dans l'onglet des préférences.
  function relireMode() {
    if (MODES.courant() === mode) return;
    mode = MODES.courant();
    if (chargee) demarrer();
    prevenir();
  }
  global.addEventListener("storage", (e) => { if (e.key === MODES.CLE || e.key === null) relireMode(); });
  global.addEventListener("pageshow", (e) => { if (e.persisted) relireMode(); });

  // La page d'abord : le chargement ne commence qu'une fois tout le reste affiché.
  if (document.readyState === "complete") demarrer();
  else global.addEventListener("load", demarrer);

  global.MotMiroirLangue = {
    notes, etat: () => etat, mode: () => mode,
    seule: () => mode.langue === "seule" && etat !== "absent", // personne d'autre ne répond en attendant
    surChangement(f) { abonnes.push(f); },
  };
})(window);
