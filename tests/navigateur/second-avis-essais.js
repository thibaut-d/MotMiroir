"use strict";
(async () => {
  const $ = (s) => document.querySelector(s), $$ = (s) => document.querySelectorAll(s), attendre = (ms) => new Promise((r) => setTimeout(r, ms));
  const X = window.MOTMIROIR_EXEMPLES, P = window.MotMiroirPage, V = window.MotMiroirAvis;
  const zone = $("#message"), bouton = $("#demander"), avis = () => APPELS.filter((a) => a.url === "/api/avis");
  const visible = (s) => { const e = $(s); return !!e && !e.closest("[hidden]"); };
  function taper(t) { zone.value = t; zone.setSelectionRange(t.length, t.length); zone.dispatchEvent(new Event("input")); }
  // Réponse accordée à la dernière demande envoyée.
  const repondre = (plus) => () => [200, Object.assign({
    phrases: avis().at(-1).corps.phrases.map((p) => ({ n: p.n, verdict: p.signale.length ? "confirme" : "rien",
      criteres: p.signale.length ? ["B3"] : [], remarque: p.signale.length ? "Une remarque." : "" })),
    conseil: "Un conseil.", alerte: "aucune", modele: "Claude Sonnet 5.5", source: "direct" }, plus)];
  await attendre(50);
  // Les vrais avis enregistrés et la vraie mesure ne servent pas ici.
  for (const x of X) x.avis = null;
  window.MOTMIROIR_MESURES = { cout_moyen: null };

  // Service injoignable au chargement : l'étape 1 marche et le parcours à copier existe.
  vrai(document.querySelectorAll("#cartes .carte").length === 2, "étape 1 sans service");
  vrai(!bouton.disabled, "bouton actif sur un exemple");
  bouton.click(); await attendre(20);
  vrai($("#erreur").textContent.includes("n'a pas pu être joint"), "réseau coupé expliqué");
  vrai($("#copier").open, "parcours à copier ouvert");

  REPONSES["/api/etat"] = [200, { restants: 3, budget: true, simule: false }];
  await window.MotMiroirSecondAvis.actualiser();
  vrai($("#restants").textContent.includes("3 avis restants"), "avis restants");
  vrai(!visible("#bandeau"), "pas de bandeau hors simulation");

  // Exemple non modifié, avec une réponse enregistrée.
  const d0 = V.demande(P.etat().phrases.map((p) => p.texte), P.etat().phrases.map((p) => p.analyse), X[0].registre);
  X[0].avis = { date: "2026-12-22", modele: "Claude Sonnet 5.5", demande: d0, reponse: {
    phrases: [[1, "rien"], [2, "confirme"], [3, "fausse_alerte"], [4, "manque"]].map(([n, verdict]) =>
      ({ n, verdict, criteres: verdict === "confirme" || verdict === "manque" ? ["B3"] : [], remarque: "Remarque " + n + "." })),
    conseil: "<img src=x onerror=alert(1)>", alerte: "detresse" } };
  let n = avis().length;
  bouton.click(); await attendre(20);
  egal(avis().length, n, "exemple enregistré : aucun appel");
  let t = $("#reponse").textContent;
  vrai(t.includes("Réponse enregistrée le 22 décembre 2026 avec Claude Sonnet 5.5, sans appel."), "mention enregistrée");
  vrai(["Confirmé", "Fausse alerte du petit modèle", "Manqué par le petit modèle", "Généralisation"].every((x) => t.includes(x)), "verdicts");
  vrai(!t.includes("Remarque 1."), "les phrases sans changement ne sont pas listées");
  vrai(t.includes("<img src=x onerror=alert(1)>") && !$("#reponse img"), "texte brut");
  vrai($("#reponse .encart").textContent.includes("3114"), "encart demandé par le LLM");
  vrai(!visible("#perime"), "avis à jour");
  vrai(!$("#copier").open || !visible("#erreur"), "erreur effacée");

  // Registre changé, puis texte modifié d'un caractère : un vrai appel.
  REPONSES["/api/avis"] = repondre();
  REPONSES["/api/etat"] = [200, { restants: 2, budget: true, simule: false }];
  $("#registre").value = "proche"; $("#registre").dispatchEvent(new Event("change"));
  vrai(visible("#perime"), "registre changé : version précédente");
  bouton.click(); await attendre(20);
  egal([avis().length, avis().at(-1).corps.registre], [n + 1, "proche"], "registre changé : un appel");
  vrai($("#reponse").textContent.includes("Avis de Claude Sonnet 5.5, demandé à l'instant."), "mention en direct");
  vrai(!$("#reponse").textContent.includes("enregistrée"), "jamais dite enregistrée");
  vrai($("#restants").textContent.includes("2 avis restants"), "compte à jour");
  taper(X[0].texte + "!");
  vrai($("#perime").textContent.includes("Cet avis porte sur la version précédente de votre message."), "marqué après modification");

  // Double clic, et modification pendant l'attente.
  n = avis().length;
  REPONSES["/api/avis"] = async () => { await attendre(80); return repondre()(); };
  taper("Tu es toujours en retard. Phrase en cours");
  bouton.click(); bouton.click();
  egal(bouton.disabled, true, "bouton bloqué pendant l'attente");
  vrai($("#attente").textContent.includes("relit"), "attente annoncée");
  egal(avis().at(-1).corps.phrases.map((p) => p.texte), ["Tu es toujours en retard.", "Phrase en cours"], "la phrase en cours est envoyée aussi");
  taper("Autre chose.");
  await attendre(150);
  egal(avis().length, n + 1, "double clic : un seul appel");
  vrai(visible("#perime"), "modifié pendant l'attente");
  egal([bouton.disabled, $("#attente").textContent, zone.value], [false, "", "Autre chose."], "fin de l'attente, brouillon intact");

  // Refus et pannes.
  for (const [code, raison, mot] of [[429, "quota", "vos avis du mois"], [429, "cadence", "quelques minutes"],
    [503, "budget", "budget du mois"], [503, "panne", "ne répond pas"], [400, "demande", "n'a pas pu être lu"], [502, "x", "n'a pas pu être joint"]]) {
    $("#copier").open = false;
    REPONSES["/api/avis"] = [code, { raison }];
    bouton.click(); await attendre(20);
    vrai($("#erreur").textContent.includes(mot), raison + " : " + $("#erreur").textContent);
    vrai($("#copier").open, raison + " : parcours à copier ouvert");
  }
  REPONSES["/api/avis"] = [200, { phrases: [], conseil: "x", alerte: "aucune", modele: "m", source: "direct" }];
  bouton.click(); await attendre(20);
  vrai(visible("#erreur"), "réponse hors schéma refusée");

  // Quota et budget connus d'avance.
  for (const e of [{ restants: 0, budget: true }, { restants: 3, budget: false }]) {
    REPONSES["/api/etat"] = [200, Object.assign({ simule: false }, e)];
    await window.MotMiroirSecondAvis.actualiser();
    vrai(bouton.disabled && $("#restants").textContent.length > 0, "bouton inactif : " + JSON.stringify(e));
    $("#exemples [data-id=collegue]").click();
    vrai(!bouton.disabled, "mais la réponse enregistrée reste disponible");
    taper("Autre chose.");
  }
  REPONSES["/api/etat"] = [200, { restants: 3, budget: true, simule: true }];
  await window.MotMiroirSecondAvis.actualiser();
  vrai(visible("#bandeau") && $("#bandeau").textContent.includes("simulées"), "bandeau de simulation");

  // Limites.
  taper(""); vrai(bouton.disabled, "zone vide");
  taper("a".repeat(1501) + "."); vrai(bouton.disabled && $("#restants").textContent.includes("1 500 caractères"), "trop long");
  taper("Non. ".repeat(21)); vrai(bouton.disabled && $("#restants").textContent.includes("20 phrases"), "trop de phrases");
  taper("Non. ".repeat(20)); vrai(!bouton.disabled, "vingt phrases acceptées");

  // Copier-coller.
  taper("Tu es toujours en retard.");
  $("#copier").open = true; await attendre(20);
  vrai($("#prompt").value.includes("Tu es toujours en retard."), "prompt complet");
  const colle = JSON.stringify({ phrases: [{ n: 1, verdict: "confirme", criteres: ["B3"], remarque: "Collée." }], conseil: "Conseil collé.", alerte: "aucune" });
  $("#colle").value = "Désolé, non."; $("#afficher").click();
  vrai($("#erreur-colle").textContent.length > 0 && $("#colle").value === "Désolé, non.", "collage illisible : gardé");
  $("#copier-prompt").click(); await attendre(20);
  taper("Tu es toujours en retard. Et deux. Et trois.");
  $("#colle").value = "Voici :\n```json\n" + colle + "\n```"; $("#afficher").click();
  t = $("#reponse").textContent;
  vrai(t.includes("Réponse que vous avez collée.") && t.includes("Collée.") && t.includes("Conseil collé."), "collage affiché");
  vrai(visible("#perime"), "le collage porte sur le texte copié");
  vrai(!$("#reponse .precedent"), "pas de comparaison avec l'avis d'un autre texte");
  egal($("#erreur-colle").textContent, "", "erreur de collage effacée");
  vrai(APPELS.some((a) => a.url === "/api/compte" && a.corps.evenement === "prompt_copie"), "copie comptée");
  vrai(APPELS.filter((a) => a.url === "/api/compte").every((a) => Object.keys(a.corps).length === 1), "compteurs sans texte");

  // Comparer : l'avis déjà affiché pour le même message reste sous la réponse collée.
  taper("Tu es toujours en retard.");
  REPONSES["/api/etat"] = [200, { restants: 2, budget: true, simule: false }];
  REPONSES["/api/avis"] = repondre({ conseil: "Conseil en direct." });
  bouton.click(); await attendre(30);
  $("#copier-prompt").click(); await attendre(20);
  for (let i = 0; i < 2; i++) {
    $("#colle").value = colle; $("#afficher").click();
    const ancien = $$("#reponse .precedent");
    egal(ancien.length, 1, "un seul avis précédent");
    vrai(ancien[0].textContent.includes(i ? "Conseil collé." : "Conseil en direct."), "avis précédent gardé " + i);
  }

  // Vider la zone pour réécrire garde l'avis, marqué comme ancien.
  taper("");
  vrai($("#reponse").textContent.includes("Conseil collé.") && visible("#perime"), "zone vidée : avis gardé");
  $("#exemples [data-id='']").click();
  vrai($("#reponse").textContent.includes("Conseil collé."), "« Écrire le mien » garde l'avis");

  // Changer d'exemple efface l'avis d'un autre message.
  $("#exemples [data-id=voisin]").click();
  egal($("#reponse").textContent, "", "avis d'un autre message effacé");

  // Compteur d'économies.
  vrai(!/aurait coûté/.test($("#compteur").textContent), "pas de montant sans mesure");
  window.MOTMIROIR_MESURES = { cout_moyen: 0.01 };
  taper("Un autre texte.");
  const lues = P.etat().analyses;
  vrai($("#compteur").textContent.includes((lues * 0.01).toFixed(2).replace(".", ",") + " $"), "montant : " + $("#compteur").textContent);
  finir();
})();
