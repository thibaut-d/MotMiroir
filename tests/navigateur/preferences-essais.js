"use strict";
window.addEventListener("load", () => {
  const MODES = window.MotMiroirModes, choix = Array.from(document.querySelectorAll("#modes input"));
  egal(choix.map((c) => [c.value, c.checked]), MODES.LISTE.map((m, i) => [m.id, i === 0]), "un choix par mode, le premier par défaut");
  choix[1].click();
  egal([MODES.choisi().id, document.getElementById("etat").textContent], [choix[1].value, "Enregistré sur cet appareil : modèle rapide seul."], "choix gardé et annoncé");
  egal(document.querySelectorAll("#banc-tete th").length, MODES.LISTE.length, "une colonne par mode");
  vrai(document.querySelectorAll("#banc tr").length >= 6, "les mesures sont là");
  vrai(!/undefined|NaN/.test(document.querySelector("main").textContent), "aucune mesure manquante");
  localStorage.removeItem(MODES.CLE);
  finir();
});
