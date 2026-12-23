"use strict";
(async () => {
  const $ = (s) => document.querySelector(s), $$ = (s) => Array.from(document.querySelectorAll(s));
  const attendre = (ms) => new Promise((r) => setTimeout(r, ms));
  const envoyes = () => APPELS.filter((a) => a.url === "/api/proposition").map((a) => a.corps);
  const cle = () => location.hash.slice(1), G = window.MOTMIROIR_GRILLE;
  const choisir = (v) => $("[name=avis][value=" + v + "]").click();
  const envoyer = async () => { $("#envoyer").click(); await attendre(50); };
  const phrase = () => { const [m, n] = cle().split("-"); return window.MOTMIROIR_BASE.messages.find((x) => x.id === Number(m)).phrases[n - 1]; };

  vrai(phrase().ecart, "les divergences d'abord");
  egal($("#bulle [aria-pressed=true]").textContent, phrase().texte, "phrase mise en avant dans son message");
  egal($("#suite").hidden, true, "rien à remplir avant de choisir");

  const premiere = cle();
  choisir("remarque");
  await envoyer();
  egal([envoyes().length, $("#erreur").hidden], [0, false], "remarque vide refusée");
  $("#remarque").value = "<img src=x> à revoir"; $("#remarque").dispatchEvent(new Event("input"));
  await envoyer();
  vrai($("#erreur").textContent.includes("toujours là"), "panne annoncée");
  egal([cle(), $("#remarque").value], [premiere, "<img src=x> à revoir"], "texte conservé après une panne");

  $("#suivante").click();
  vrai(cle() !== premiere && $("#remarque").value === "", "phrase suivante, champ vide");
  $("#precedente").click();
  egal([cle(), $("#remarque").value], [premiere, "<img src=x> à revoir"], "brouillon retrouvé");
  REPONSES["/api/proposition"] = async () => { await attendre(30); return [200, { numero: 41 }]; };
  $("#envoyer").click(); $("#envoyer").click(); $("#avis").requestSubmit();
  egal([$("#phrase").inert, $("#filtre").disabled], [true, true], "rien ne bouge pendant l'envoi");
  location.hash = "#1-1";
  await attendre(120);
  egal(envoyes().length, 2, "un double clic n'envoie qu'une fois");
  egal(envoyes()[0].cle, envoyes()[1].cle, "même clé au renvoi");
  egal([envoyes()[1].phrase, envoyes()[1].avis, envoyes()[1].criteres], [premiere, "remarque", {}], "contenu");
  vrai(cle() !== premiere && $("#etat").textContent.includes("1 avis envoyé"), "on passe à la suivante");
  $("#precedente").click();
  egal([cle(), $("#avis").hidden, $("#envoye").textContent.includes("n° 41")], [premiere, true, true], "déjà envoyé : pas de second envoi");
  $("#suivante").click();

  // Autre classement : part de l'actuel, et l'identique est refusé.
  $("#filtre").value = "B"; $("#filtre").dispatchEvent(new Event("change"));
  const p = phrase();
  vrai(Object.keys(p.criteres).some((c) => c[0] === "B"), "filtre par famille");
  choisir("autre");
  egal($$("#classement select").length, 39, "32 critères et 7 atouts");
  egal(Object.fromEntries($$("#classement select").filter((s) => s.value !== "0").map((s) => [s.id.slice(2), Number(s.value)]).sort()),
    Object.fromEntries(Object.entries({ ...p.criteres, ...p.atouts }).sort()), "prérempli");
  const avant = envoyes().length;
  await envoyer();
  egal([envoyes().length, $("#erreur").hidden], [avant, false], "classement identique refusé");
  for (const s of $$("#classement select")) { s.value = s.id === "n-F1" ? "3" : "0"; s.dispatchEvent(new Event("change")); }
  $("#pseudonyme").value = "Zoé";
  await envoyer(); await attendre(60);
  const dernier = envoyes().pop();
  egal([dernier.criteres, dernier.atouts, dernier.pseudonyme], [{ F1: 3 }, {}, "Zoé"], "classement envoyé");
  egal(Object.keys(dernier).sort(), ["atouts", "avis", "cle", "criteres", "phrase", "pseudonyme", "remarque", "site", "version"], "champs");

  REPONSES["/api/proposition"] = [429, { raison: "cadence" }];
  choisir("accord");
  await envoyer();
  vrai($("#erreur").textContent.includes("dix minutes"), "cadence");

  // Toucher une autre phrase du message la choisit ; un lien direct aussi.
  location.hash = "#1-1"; await attendre(60);
  egal($("#bulle [aria-pressed=true]").textContent, window.MOTMIROIR_BASE.messages[0].phrases[0].texte, "lien direct");
  $("#bulle").children[1].click();
  egal(cle(), "1-2", "phrase touchée");
  $("#suivante").click();
  vrai(cle() !== "1-2", "on retrouve la liste");

  $("#filtre").value = "rien"; $("#filtre").dispatchEvent(new Event("change"));
  egal([Object.keys(phrase().criteres).length, $("#precedente").disabled], [0, true], "sans problème repéré");
  for (let i = 0; i < 5000 && !$("#phrase").hidden; i++) $("#suivante").click();
  vrai(/^Fin de la liste\. \d+ phrases passées\.$/.test($("#etat").textContent), "phrases passées annoncées");
  egal(document.activeElement.id, "revoir", "focus sur un bouton visible");
  $("#revoir").click();
  egal([$("#phrase").hidden, $("#revoir").hidden], [false, true], "on revoit les phrases passées");
  finir();
})();
