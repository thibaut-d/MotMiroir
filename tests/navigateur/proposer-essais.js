"use strict";
(async () => {
  const $ = (s) => document.querySelector(s), $$ = (s) => Array.from(document.querySelectorAll(s));
  const attendre = (ms) => new Promise((r) => setTimeout(r, ms));
  const envois = (url) => APPELS.filter((a) => a.url === url).map((a) => a.corps);
  const soumettre = async () => { $("#envoyer").click(); await attendre(40); };
  const ressentir = (v) => $("[name=ressenti][value=" + v + "]").click();
  await attendre(40);
  egal([$("#miennes").hidden, $("#publiees").hidden, envois("/api/suivi").length], [true, true, 0], "rien à suivre au premier passage");

  await soumettre();
  egal([envois("/api/phrase").length, $("#erreur").hidden], [0, false], "texte vide refusé");
  $("#texte").value = "<img src=x> T'es nul";
  await soumettre();
  egal([envois("/api/phrase").length, $("#erreur").textContent.includes("peut blesser")], [0, true], "ressenti demandé");
  ressentir("blesse");
  await soumettre();
  egal([envois("/api/phrase").length, $("#texte").value, $("#erreur").textContent.includes("toujours là")],
    [1, "<img src=x> T'es nul", true], "panne : le texte reste");

  const code = envois("/api/phrase")[0].suivi;
  vrai(/^[0-9a-f]{32}$/.test(code), "code secret");
  const miennes = [{ numero: 7, statut: "a_relire", texte: "<img src=x> T'es nul", corrige: "", motif: "", recue_le: "2026-12-23" },
    { numero: 6, statut: "quarantaine", texte: "", corrige: "", motif: "", recue_le: "2026-12-23" },
    { numero: 5, statut: "publiee", texte: "a", corrige: "b", motif: "", recue_le: "2026-12-23" },
    { numero: 4, statut: "refusee", texte: "c", corrige: "", motif: "Hors sujet", recue_le: "2026-12-23" }];
  REPONSES["/api/phrase"] = async () => { await attendre(20); return [200, { numero: 7, statut: "a_relire" }]; };
  REPONSES["/api/suivi"] = () => [200, { phrases: miennes }];
  $("#envoyer").click(); $("#proposer").requestSubmit();
  await attendre(120);
  const [un, deux] = envois("/api/phrase");
  egal(envois("/api/phrase").length, 2, "un double envoi ne part qu'une fois");
  egal(un, deux, "même clé et même contenu au renvoi");
  egal(Object.keys(un).sort(), ["cle", "pseudonyme", "registre", "ressenti", "site", "situation", "suivi", "texte"], "champs");
  vrai($("#etat").textContent.includes("n° 7") && $("#etat").textContent.includes("modération"), "numéro annoncé");
  egal($("#texte").value, "", "formulaire vidé");

  const cartes = $$("#liste-miennes li");
  egal(cartes.length, 4, "quatre propositions suivies");
  egal([cartes[0].querySelector(".propos").textContent, $$("#liste-miennes img").length], ["<img src=x> T'es nul", 0],
    "texte affiché tel quel, jamais interprété");
  vrai(cartes[1].textContent.includes("Mise à part") && !cartes[1].querySelector(".propos"), "texte mis à part masqué");
  vrai(cartes[2].textContent.includes("Version corrigée"), "correction montrée");
  vrai(cartes[3].textContent.includes("Hors sujet"), "motif du refus");
  vrai($("#lien").value.endsWith("#" + code), "lien secret");
  vrai(APPELS.every((a) => !a.url.includes(code)), "le code ne passe jamais dans une adresse");

  REPONSES["/api/suivi/effacer"] = () => { miennes.shift(); return [200, { numero: 7 }]; };
  const b = cartes[0].querySelector("button");
  b.click();
  await attendre(20);
  egal(envois("/api/suivi/effacer").length, 0, "la suppression se confirme");
  vrai(b.getAttribute("aria-label").includes("pour de bon") && $("#etat-miennes").textContent.includes("seconde fois"), "confirmation annoncée");
  b.click();
  await attendre(60);
  egal([envois("/api/suivi/effacer"), $$("#liste-miennes li").length], [[{ suivi: code, numero: 7 }], 3], "supprimée");
  egal(document.activeElement.id, "etat-miennes", "le focus reste dans la liste");
  REPONSES["/api/suivi/effacer"] = [409, { raison: "gardee" }];
  const c = $("#liste-miennes button");
  c.click(); c.click();
  await attendre(40);
  vrai($("#etat-miennes").textContent.includes("conservée"), "refus de suppression expliqué");

  // Le lien ouvert sur un autre appareil ajoute son code sans perdre le premier.
  const autre = "e".repeat(32);
  location.hash = "#" + autre;
  await attendre(60);
  egal(location.hash, "", "le code quitte la barre d'adresse");
  egal(envois("/api/suivi").slice(-2).map((x) => x.suivi).sort(), [code, autre].sort(), "les deux suivis sont lus");
  vrai($("#lien").value.endsWith("#" + code + "." + autre), "le lien contient tous les suivis");
  $("#texte").value = "encore";
  ressentir("passe");
  await soumettre();
  egal(envois("/api/phrase").at(-1).suivi, code, "un lien reçu ne sert jamais à déposer");
  for (let i = 0; i < 12; i++) { location.hash = "#" + i.toString(16).repeat(32); await attendre(15); }
  await attendre(60);
  const ranges = JSON.parse(localStorage.getItem("pese-mots.suivi"));
  egal([ranges.moi, ranges.autres.length, ranges.autres.includes(autre)], [code, 9, true], "aucun code chassé par d'autres liens");

  // Un autre onglet a rangé son propre code : rien ne se perd.
  localStorage.setItem("pese-mots.suivi", JSON.stringify({ moi: "f".repeat(32), autres: [] }));
  $("#texte").value = "encore une";
  ressentir("passe");
  await soumettre();
  const reunis = JSON.parse(localStorage.getItem("pese-mots.suivi"));
  egal([reunis.moi, reunis.autres.includes(code)], ["f".repeat(32), true], "les codes de deux onglets se réunissent");

  REPONSES["/api/suivi"] = [503, { raison: "panne" }];
  location.hash = "#" + autre;
  await attendre(60);
  vrai($("#etat-miennes").textContent.includes("pas perdues") && $$("#liste-miennes li").length > 0, "une panne n'efface pas la liste");
  $("#oublier").click();
  egal($("#miennes").hidden, false, "l'oubli se confirme");
  $("#oublier").click();
  await attendre(20);
  egal([$("#miennes").hidden, localStorage.getItem("pese-mots.suivi")], [true, null], "suivi oublié");
  finir();
})();
