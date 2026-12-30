// Petit modèle de langue, côté page : la couleur vient d'abord du sac de mots, puis s'affine quand sa note arrive.
// Sans lui (navigateur ancien, chargement impossible, économie de données), la page marche comme avant.
(function (global) {
  "use strict";
  const REGLAGE = global.MOTMIROIR_LANGUE, notes = new Map(), demandees = new Set(), abonnes = [];
  const reseau = navigator.connection;
  let ouvrier = null, etat = "attente", attendues = 0;

  function arreter(raison) {
    etat = "absent";
    if (ouvrier) ouvrier.terminate();
    ouvrier = null;
    console.warn("Petit modèle de langue absent : " + raison);
  }

  function demander(entree) {
    demandees.add(entree);
    attendues++;
    ouvrier.postMessage(entree);
  }

  function demarrer() {
    if (reseau && reseau.saveData) return arreter("économie de données");
    try {
      ouvrier = new Worker("langue/ouvrier.js", { type: "module" });
    } catch (e) { return arreter(String(e)); }
    ouvrier.onerror = (e) => arreter(e.message || "chargement impossible");
    ouvrier.onmessage = ({ data }) => {
      if (data.echec) return arreter(data.echec);
      if (data.pret) etat = "pret";
      else {
        notes.set(data.entree, data.note);
        attendues--;
      }
      if (!attendues) for (const f of abonnes) f();
    };
    for (const entree of demandees) demander(entree);
  }

  // Note de la phrase si elle est connue ; sinon elle est demandée, et les abonnés sont prévenus à son arrivée.
  function note(texte, registre) {
    const entree = registre === "non_precise" ? texte : registre + " : " + texte;
    if (notes.has(entree)) return Object.assign({ note: notes.get(entree) }, REGLAGE);
    if (etat !== "absent" && !demandees.has(entree)) {
      if (ouvrier) demander(entree);
      else demandees.add(entree);
    }
    return undefined;
  }

  // La page d'abord : le chargement ne commence qu'une fois tout le reste affiché.
  if (document.readyState === "complete") demarrer();
  else global.addEventListener("load", demarrer);
  global.MotMiroirLangue = { note, surNotes(f) { abonnes.push(f); }, etat: () => etat };
})(window);
