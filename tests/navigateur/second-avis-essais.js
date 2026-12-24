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

  const exemple = (id) => { P.aller("relire"); $("#exemples [data-id=" + id + "]").click(); };
  exemple("collegue");

  // Service injoignable au chargement : l'étape 1 marche et le parcours à copier existe.
  vrai(!$("#fiche").hidden, "étape 1 sans service");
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
  egal($("#bilan").textContent, "1 confirmée1 corrigée1 ajoutée", "bilan");
  egal([...$$("#calque .phrase")].map((x) => [x.classList.contains("leve"), x.classList.contains("ajout")]),
    [[false, false], [false, false], [true, false], [false, true]], "le message porte les corrections");
  vrai($("#appel").hidden, "pas de second appel à proposer");
  let fiches = "";
  for (let i = 0; i < 3; i++) { fiches += $("#fiche").textContent; $("#fiche [data-sens='1']").click(); }
  vrai(t.includes("Réponse enregistrée le 22 décembre 2026 avec Claude Sonnet 5.5, sans appel."), "mention enregistrée");
  vrai(["Confirmé", "Fausse alerte", "Ajouté par le LLM", "Généralisation", "Remarque 2.", "Remarque 3.", "Remarque 4."].every((x) => fiches.includes(x)), "verdicts");
  vrai(!fiches.includes("Remarque 1."), "les phrases sans changement ne sont pas listées");
  vrai(t.includes("<img src=x onerror=alert(1)>") && !$("#reponse img"), "texte brut");
  vrai($("#reponse .conseil p") && $("#reponse .conseil p").checkVisibility({ contentVisibilityAuto: true }) && !$("#reponse .conseil").closest("details"), "conseil d'ensemble visible sans rien ouvrir");
  vrai($("#reponse .encart").textContent.includes("3114"), "encart demandé par le LLM");
  const avant = (a, b) => !!($(a).compareDocumentPosition($(b)) & Node.DOCUMENT_POSITION_FOLLOWING);
  vrai(avant("#bilan", "#reponse") && avant("#reponse", "#fiche"), "le conseil arrive avant le détail des phrases");
  { const ici = P.etat().phrases[0].texte.length + 5; zone.setSelectionRange(ici, ici); zone.dispatchEvent(new Event("click")); }
  vrai(avant("#fiche", "#reponse") && visible("#reponse .conseil"), "toucher une phrase ramène sa fiche devant");
  vrai(!visible("#perime"), "avis à jour");
  vrai(!$("#copier").open || !visible("#erreur"), "erreur effacée");

  // Registre changé, puis texte modifié d'un caractère : un vrai appel.
  REPONSES["/api/avis"] = repondre();
  REPONSES["/api/etat"] = [200, { restants: 2, budget: true, simule: false }];
  $("#registre").value = "proche"; $("#registre").dispatchEvent(new Event("change"));
  vrai(visible("#perime") && visible("#appel"), "registre changé : version précédente");
  bouton.click(); await attendre(20);
  egal([avis().length, avis().at(-1).corps.registre], [n + 1, "proche"], "registre changé : un appel");
  vrai($("#reponse").textContent.includes("Avis de Claude Sonnet 5.5, demandé à l'instant."), "mention en direct");
  vrai(!$("#reponse").textContent.includes("enregistrée"), "jamais dite enregistrée");
  vrai($("#restants").textContent.includes("2 avis restants"), "compte à jour");
  taper(X[0].texte + "!");
  vrai($("#perime").textContent.includes("Le message a changé depuis le second avis."), "marqué après modification");

  // Une piste que le LLM n'a pas retenue disparaît.
  $("#registre").value = "formel"; $("#registre").dispatchEvent(new Event("change"));
  taper("Soit vous déplacez la voiture, soit je préviens la mairie.");
  egal($$("#calque .a-verifier").length, 1, "piste avant l'avis");
  REPONSES["/api/avis"] = [200, { phrases: [{ n: 1, verdict: "rien", criteres: [], remarque: "" }], conseil: "Rien.", alerte: "aucune", modele: "m", source: "direct" }];
  bouton.click(); await attendre(20);
  egal([$$("#calque .a-verifier").length, $("#fiche").hidden], [0, true], "piste écartée par le LLM");
  $("#registre").value = "proche"; $("#registre").dispatchEvent(new Event("change"));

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
    exemple("collegue");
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
  vrai(t.includes("Réponse que vous avez collée.") && t.includes("Conseil collé."), "collage affiché");
  vrai($("#fiche").textContent.includes("Collée."), "remarque collée");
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

  // Changer d'exemple efface l'avis d'un autre message.
  exemple("voisin");
  egal([$("#reponse").textContent, $("#bilan").hidden], ["", true], "avis d'un autre message effacé");
  X.find((x) => x.id === "voisin").avis = null;
  REPONSES["/api/avis"] = repondre();
  bouton.click(); await attendre(30);
  vrai(!$("#bilan").hidden, "avis sur l'exemple");
  P.aller("ecrire");
  egal([$("#reponse").textContent, $("#bilan").hidden], ["", true], "l'avis d'un exemple ne suit pas le brouillon");

  // Compteur d'économies.
  vrai(!/aurait coûté/.test($("#compteur").textContent), "pas de montant sans mesure");
  window.MOTMIROIR_MESURES = { cout_moyen: 0.01 };
  taper("Un autre texte.");
  const lues = P.etat().analyses;
  vrai($("#compteur").textContent.includes((lues * 0.01).toFixed(2).replace(".", ",") + " $"), "montant : " + $("#compteur").textContent);
  finir();
})();
