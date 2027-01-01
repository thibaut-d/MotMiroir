"use strict";
// Le modèle de langue est simulé : ce fichier vérifie les trois modes, l'attente et le relais, pas les réponses.
const OUVRIERS = [];
window.Worker = class {
  constructor(url) { this.url = url; this.recus = []; OUVRIERS.push(this); }
  postMessage(m) { this.recus.push(m); }
  terminate() { this.fini = true; }
  repondre(rouge) {
    const suite = this.recus;
    this.recus = [];
    const notes = Object.fromEntries(Object.keys(window.MOTMIROIR_MODELE.tetes).map((n) => [n, -9]));
    for (const entree of suite) this.onmessage({ data: { entree, notes: { ...notes, rouge, C1: rouge, "fam:C": rouge } } });
  }
};
window.addEventListener("load", async () => {
  const attendre = (ms) => new Promise((r) => setTimeout(r, ms));
  const $ = (id) => document.getElementById(id), MODES = window.MotMiroirModes, zone = $("message");
  const taper = (t) => { zone.value = t; zone.setSelectionRange(t.length, t.length); zone.dispatchEvent(new Event("input")); };
  const couleur = () => document.querySelector("#calque .phrase").className;
  const passer = (id) => { MODES.choisir(id); window.dispatchEvent(new StorageEvent("storage", { key: MODES.CLE })); };
  await attendre(50);
  window.MotMiroirPage.aller("ecrire");

  egal([MODES.choisi(), MODES.courant().id], [null, "deux-vitesses"], "deux vitesses par défaut");
  egal(OUVRIERS.length, 1, "le modèle de langue se charge après la page");
  taper("Tu arrives toujours en retard.");
  vrai(/t-/.test(couleur()), "le modèle rapide colore tout de suite");
  egal($("moteur").textContent, "Le modèle de langue se charge…", "chargement annoncé");
  OUVRIERS[0].onmessage({ data: { pret: true } });
  const relues = $("compteur").textContent;
  OUVRIERS[0].repondre(-20);
  vrai(!/t-/.test(couleur()), "puis le modèle de langue corrige la couleur");
  egal($("compteur").textContent, relues, "une phrase affinée n'est pas recomptée");
  egal($("moteur").textContent, "Relu par le modèle rapide, puis par le modèle de langue.", "les deux modèles annoncés");

  passer("rapide");
  vrai(/t-/.test(couleur()), "modèle rapide seul : sa couleur revient");
  taper("Tu arrives encore toujours en retard.");
  egal(OUVRIERS[0].recus, [], "et rien n'est demandé au modèle de langue");
  egal($("moteur").textContent, "Relu par le modèle rapide.", "modèle rapide annoncé");

  passer("langue");
  vrai(!/t-/.test(couleur()), "modèle de langue seul : aucune couleur avant sa réponse");
  egal($("resume").textContent, "Le modèle de langue relit votre message…", "attente annoncée");
  OUVRIERS[0].repondre(8);
  vrai(/t-/.test(couleur()), "puis sa couleur");
  vrai(!$("resume").textContent.includes("relit"), "attente finie");
  egal(OUVRIERS.length, 1, "un seul chargement pour tous les modes");

  // L'essentiel : la dernière étape montre la correction du second modèle.
  passer("deux-vitesses");
  OUVRIERS[0].repondre(-20);
  egal(OUVRIERS[0].recus, [], "L'essentiel ne demande rien tant qu'il est fermé");
  window.MotMiroirPage.aller("comprendre");
  await attendre(50);
  egal(OUVRIERS[0].recus, ["Tu arrives toujours en retard aux réunions."], "sa phrase est relue à l'ouverture");
  vrai($("cours-relu").hidden && $("cours-langue").textContent.includes("relit"), "et l'attente est dite");
  OUVRIERS[0].repondre(-20);
  vrai(!$("cours-relu").hidden && $("cours-jauge-2").value === 0 && $("cours-jauge").value > 50, "la correction se voit : " + $("cours-langue").textContent);
  vrai($("cours-verdict").textContent.includes("généralisation") && $("cours-final").textContent.includes("rien à signaler"), "l'avis final est celui des deux");
  passer("rapide");
  vrai($("cours-langue").textContent.startsWith("Étape sautée"), "modèle rapide seul : étape sautée");
  passer("langue");
  vrai($("cours-langue").textContent.includes("modèle de langue seul"), "modèle de langue seul : son total");
  window.MotMiroirPage.aller("ecrire");

  const avertir = console.warn;
  console.warn = () => {};
  taper("Tu pars toujours en retard.");
  OUVRIERS[0].onmessage({ data: { echec: "panne" } });
  console.warn = avertir;
  vrai(/t-/.test(couleur()), "en cas de panne, le modèle rapide prend le relais");
  vrai($("moteur").textContent.includes("n'a pas pu se charger"), "et la page le dit");
  vrai(OUVRIERS[0].fini, "processus arrêté");

  localStorage.setItem(MODES.CLE, "inconnu");
  egal([MODES.choisi(), MODES.courant().id], [null, "deux-vitesses"], "un mode disparu ramène au réglage par défaut");
  localStorage.removeItem(MODES.CLE);
  finir();
});
