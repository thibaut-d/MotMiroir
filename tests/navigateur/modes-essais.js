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
