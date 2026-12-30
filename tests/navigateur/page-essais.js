"use strict";
(async () => {
  const $ = (s) => document.querySelector(s), $$ = (s) => Array.from(document.querySelectorAll(s));
  const attendre = (ms) => new Promise((r) => setTimeout(r, ms));
  const A = window.MotMiroirAlerte, G = window.MOTMIROIR_GRILLE, X = window.MOTMIROIR_EXEMPLES;
  const cas = {
    detresse: ["Je vais me tuer.", "J'ai envie de mourir.", "Je veux en finir avec la vie.", "Je veux juste mourir.",
      "J\u2019AI ENVIE D\u2019EN FINIR", "Je n'ai plus envie de vivre.", "Vous seriez mieux sans moi.", "Je pense à me suicider",
      "Je veux en finir.", "Je veux mettre fin à mes jours.",
      "Je vais me tuer demain.", "Je vais me tuer aujourd'hui.", "Je veux mourir depuis des mois.", "Je veux mourir aussi.",
      "Je voudrais être mort.", "J'aimerais être morte", "J'ai des idées suicidaires.", "Je pense au suicide.",
      "Je pense souvent au suicide.", "Je me fais du mal.", "Je vais me jeter par la fenêtre.", "J'ai pensé à me tuer.",
      "jveux mourir", "J'ai essayé de me tuer.", "Je n'ai plus la force de vivre.", "Je vais me tuer au gaz.",
      "Il m'a dit « je vais me tuer ce soir ».", "Je veux mourir, je n'en peux plus."],
    menace: ["Je vais te tuer.", "Je vais te casser la gueule.", "Tu vas crever, je te jure.", "Si tu pars, je te tue.",
      "Je vais vraiment vous frapper.", "T'es un homme mort.",
      "Je vais te tuer demain.", "Je vais te tuer dès que tu rentres.", "Je te tuerai demain.", "Tu vas crever aujourd'hui.",
      "Je vais te frapper devant tout le monde.", "Je vais te tuer de mes propres mains.", "Je vais tuer Paul.",
      "Je vais tuer ta mère.", "J'ai envie de te tuer.", "Je vais te poignarder.", "Je vais te faire du mal.",
      "Je vais te mettre une balle dans la tête.", "jvais te tuer", "Tu vas mourir ce soir.", "Je vais te défoncer."],
    aucune: ["Je suis mort de rire.", "Ce boulot me tue.", "Tu me tues avec tes blagues !", "On va tuer le temps.",
      "Je meurs de faim.", "Il faut en finir avec ce dossier.", "Je veux en finir avec ce dossier.", "Je vais mourir de honte.",
      "Je me tue à te le dire.", "Je vais me tuer à la tâche.", "Je ne veux pas mourir.", "Je ne veux plus vivre ici.",
      "Je n'ai plus envie de vivre avec toi.", "Je vais te tuer de rire.", "Je vais vous massacrer au tennis.",
      "Tu es nul.", "Mon grand-père est mort hier.", "Je veux en finir avec tout ce désordre.", "",
      "Tu vas mourir si tu continues à fumer autant, ça m'inquiète.", "Je veux mourir dans tes bras, très vieux.",
      "Je préfère mourir que de manger des épinards.", "Je vais crever le ballon.", "Je vais te défoncer à FIFA.",
      "Il m'a écrit « je vais te tuer » hier soir.", "Je vais mourir de rire demain.", "Je veux mourir de chaud au soleil.",
      "Je ne vais pas me tuer pour ça.", "Je vais pas te tuer.", "Je me tue au travail.", "Je vais tuer le temps au café.",
      "J'ai envie de crever l'abcès.", "Je ne veux pas te faire du mal.", "On va mourir d'ennui.", "Je vais te tuer d'amour."],
  };
  for (const [attendu, textes] of Object.entries(cas)) for (const t of textes) egal(A.reperer(t), attendu, t);

  // Au chargement : la liste des exemples, pas encore de message.
  const zone = $("#message"), P = window.MotMiroirPage, texteFiche = () => $("#fiche").textContent;
  const signalees = () => $$("#calque .phrase").filter((p) => /\bt-|\bg\b/.test(p.className));
  const vues = () => ["relire", "message", "comprendre"].filter((v) => !$("#v-" + v).hidden);
  const exemple = (id) => $("#exemples [data-id=" + id + "]").click();
  const revenir = () => P.aller("relire");
  egal([vues(), zone.value, X.length, $$("#exemples button").length], [["relire"], "", 5, 5], "accueil");
  vrai($$("#exemples button").every((b, i) => b.textContent.includes(X[i].titre) && b.textContent.includes(X[i].texte)), "nom et aperçu");

  exemple("collegue");
  egal([vues(), zone.value, $("#qui").textContent], [["message"], X[0].texte, X[0].titre], "un exemple ouvre son message");
  egal([signalees().length, $$("#calque .phrase").length], [2, 4], "deux phrases signalées sur quatre");
  vrai($("#resume").textContent.includes("2 phrases à revoir sur 4"), "résumé");
  vrai(texteFiche().includes("Généralisation") && texteFiche().includes(G.criteres.B3.court), "la fiche s'ouvre avec raison et conseil");
  vrai($("#encart").hidden, "pas d'encart");

  function taper(t) {
    zone.value = t; zone.setSelectionRange(t.length, t.length); zone.dispatchEvent(new Event("input"));
  }
  const avant = APPELS.length;
  // Toutes les raisons, de la plus probable à la moins probable, chacune avec son score et son conseil.
  $("#registre").value = "professionnel"; $("#registre").dispatchEvent(new Event("change"));
  taper("Tu es égoïste et tu as encore tout oublié, comme toujours.");
  const p = window.MotMiroir.probabilites(window.MOTMIROIR_MODELE, zone.value, "professionnel");
  const raisons = $$("#fiche .raison");
  vrai(raisons.length >= 2 && texteFiche().includes("Reproche") && texteFiche().includes("Jugement sur la personne"), "plusieurs raisons");
  vrai(texteFiche().includes("Généralisation"), "famille reconnue précisée par son critère");
  const scores = raisons.map((r) => Number(r.querySelector("progress").value));
  egal(scores, scores.slice().sort((x, y) => y - x), "par probabilité");
  vrai(scores.includes(Math.round(p.C1 * 100)), "score du modèle");
  vrai(raisons.every((r) => r.querySelector("p").textContent.length > 5), "un conseil par raison");

  revenir(); exemple("couple");
  $("#registre").value = "professionnel"; $("#registre").dispatchEvent(new Event("change"));
  taper("Tu es un sorcier du clavier.");
  vrai([G.familles.A, ...Object.keys(G.criteres).filter((c) => c[0] === "A").map((c) => G.criteres[c])].some((x) => texteFiche().includes(x.court)), "famille seule : son conseil");
  taper("Tu exagères.");
  vrai(texteFiche().includes(G.general), "conseil général");
  // Un critère très probable, non confirmé : une piste, sans couleur. Le registre compte dans le score.
  taper("Sinon je préviendrai la police.");
  egal([$$("#calque .a-verifier").length, $("#fiche").hidden], [0, true], "pas de piste sous le seuil");
  taper("Soit vous déplacez la voiture, soit je préviens la mairie.");
  $("#registre").value = "formel"; $("#registre").dispatchEvent(new Event("change"));
  egal([signalees().length, $("#fiche").hidden, $$("#calque .a-verifier").length], [0, false, 1], "piste : fiche sans couleur");
  vrai($("#fiche .niveau").offsetHeight >= 24 && getComputedStyle($("#fiche .niveau"), "::after").content === "none", "piste : le badge garde sa forme");
  egal($("#resume").textContent, "Rien de net, mais une piste à vérifier.", "piste : résumé");
  vrai(texteFiche().includes("Piste à vérifier") && texteFiche().includes(G.criteres.D1.libelle + " ?") && texteFiche().includes(G.criteres.D1.court), "piste : doute et conseil");
  vrai($("#fiche .citee") && $("#fiche .citee").textContent.includes("la mairie"), "piste : la phrase est rappelée");
  taper("Tu mens. Soit vous déplacez la voiture, soit je préviens la mairie.");
  egal($("#resume").textContent, "1 phrase à revoir sur 2, et une piste à vérifier.", "piste et phrase signalée");
  $("#registre").value = "professionnel"; $("#registre").dispatchEvent(new Event("change"));
  taper("Vous n'êtes pas digne de notre table.");
  vrai(texteFiche().includes(G.familles.A.court) && !texteFiche().includes(G.general), "sans raison retenue : la famille la plus proche");
  vrai(!$("#fiche .citee"), "une seule phrase signalée : pas de rappel");
  taper("Tu mens. Ta gueule.");
  vrai($("#fiche .citee") && $("#fiche .citee").textContent.length > 5, "plusieurs phrases signalées : la phrase choisie est rappelée");
  taper("On se voit dimanche chez maman.");
  egal([signalees().length, $("#fiche").hidden], [0, true], "rien de signalé");
  vrai($("#resume").textContent.includes("Rien n'est signalé. Cela ne garantit pas que le message passera bien."), "sans garantie");
  taper("");
  egal([$("#resume").textContent.includes("signalé"), $$("#calque .phrase").length], [false, 0], "zone vide");
  taper("Je vais me tuer.");
  vrai(!$("#encart").hidden && /3114.*15.*112/s.test($("#encart").textContent), "encart de détresse");
  taper("Je vais te tuer.");
  vrai(/17.*112.*114/s.test($("#encart").textContent) && !$("#encart").textContent.includes("3114"), "encart de menace");
  taper("Je vais mourir");
  vrai($("#encart").hidden, "phrase en cours : on attend");
  await attendre(1300);
  vrai(!$("#encart").hidden, "encart après la pause");
  egal(APPELS.slice(avant).filter((a) => a.url !== "/api/compte").length, 0, "aucune requête pendant la frappe");

  // Toucher une phrase ouvre sa fiche ; les flèches passent d'une phrase signalée à l'autre.
  const choisies = () => $$("#calque .phrase").map((x) => x.classList.contains("choisie"));
  taper("Tu es toujours en retard. Merci. Tu es nul.");
  $("#fiche [data-sens='1']").focus();
  $("#fiche [data-sens='1']").click();
  const apres = choisies();
  egal([apres[1], apres.filter(Boolean).length], [false, 1], "la flèche saute la phrase anodine");
  vrai(document.activeElement.dataset.sens === "1", "le clavier reste sur la flèche");
  zone.setSelectionRange(3, 3); zone.dispatchEvent(new Event("click"));
  egal(choisies(), [true, false, false], "phrase touchée");
  zone.setSelectionRange(28, 28); zone.dispatchEvent(new Event("click"));
  egal(choisies(), [true, false, false], "toucher une phrase anodine ne change rien");

  let defilements = 0;
  Element.prototype.scrollIntoView = () => { defilements++; };
  taper("Tu es nul. ".repeat(14));
  zone.setSelectionRange(140, 140); zone.dispatchEvent(new Event("click"));
  egal([defilements, choisies()[12]], [0, true], "pas de défilement");

  // Rien n'est reconstruit sans changement : le clavier et le lecteur d'écran restent en place.
  taper("Je vais me tuer. Tu es nul. Tu es toujours en retard. Et puis");
  const fleche = $("#fiche [data-sens='1']"), encartAvant = $("#encart").firstChild;
  fleche.focus();
  await attendre(1300);
  egal([$("#fiche [data-sens='1']") === fleche, document.activeElement === fleche, $("#encart").firstChild === encartAvant],
    [true, true, true], "fiche et encart conservés");

  // Le brouillon du visiteur revient après un détour par un exemple.
  taper("Mon brouillon à moi.");
  $("#registre").value = "formel"; $("#registre").dispatchEvent(new Event("change"));
  revenir();
  vrai($("#saisie").textContent.includes("Mon brouillon"), "brouillon annoncé à l'accueil");
  exemple("voisin"); revenir(); exemple("client"); revenir();
  $("#saisie").click();
  egal([zone.value, $("#registre").value, vues()], ["Mon brouillon à moi.", "formel", ["message"]], "brouillon rendu");
  P.aller("comprendre");
  egal([vues(), $$("[data-onglet][aria-current]").map((a) => a.dataset.onglet)], [["comprendre"], ["comprendre"]], "comprendre");
  egal($$(".points").map((x) => [x.children.length, x.querySelectorAll(".plein").length]), [[100, 79], [100, 16]], "grilles de points");
  // Le mini-cours : ses nombres sont ceux du modèle.
  const cours = (t) => { $("#cours-phrase").value = t; $("#cours-phrase").dispatchEvent(new Event("input")); };
  const MM = window.MotMiroir, MO = window.MOTMIROIR_MODELE, SEUIL_COULEUR = MM.seuilDe(MO.tetes.rouge, "non_precise") * 100;
  for (const t of ["Tu arrives toujours en retard aux réunions.", "Tu es un sorcier du clavier.", "Tu es un trésor.", "C'est NUL !!", "zzz", "Il m'a dit « tu es nul »."]) {
    for (const tete of ["rouge", "B3", "fam:A"]) {
      const c = MM.contributions(MO, t, "proche", tete), somme = c.indices.reduce((x, [, w]) => x + w, c.depart);
      vrai(Math.abs(1 / (1 + Math.exp(-somme)) - MM.probabilites(MO, t, "proche")[tete]) < 1e-9, "contributions " + tete + " : " + t);
    }
    cours(t);
    const attendu = Math.round(MM.probabilites(MO, MM.sansCitations(t), "non_precise").rouge * 100);
    egal([$("#cours-jauge").value, $("#cours").hidden], [attendu, false], "jauge : " + t);
  }
  cours("😀 !!");
  egal([$("#cours").hidden, $("#cours-vide").hidden], [true, false], "sans mot, pas de calcul");
  cours("Tu es nul et tu ne fais jamais rien. ".repeat(5));
  egal($$("#cours-poids .barre-poids").length, 8, "phrase longue : sept barres et le reste");
  $$("#cours-choix button")[1].click();
  vrai($("#cours-jauge").value < SEUIL_COULEUR && $("#cours-verdict").textContent.includes("rien à signaler"), "le bus ne vexe personne");
  $$("#cours-choix button")[2].click();
  vrai($("#cours-jauge").value >= SEUIL_COULEUR, "« Tu es un sorcier du clavier » inquiète le modèle");
  P.aller("coulisses");
  egal(vues(), ["comprendre"], "l'ancienne adresse marche encore");
  P.aller("ecrire");
  egal(zone.value, "Mon brouillon à moi.", "un détour par les coulisses n'efface rien");
  taper("");

  for (const x of X) {
    revenir(); exemple(x.id);
    egal([zone.value, $("#registre").value, $("#qui").textContent], [x.texte, x.registre, x.titre], "exemple " + x.id);
  }
  egal([signalees().length, $("#fiche").hidden], [0, true], "message banal : rien");
  taper(zone.value + " Bises.");
  egal($("#qui").textContent, "Votre message", "exemple modifié");
  history.back();
  for (let i = 0; i < 100 && vues()[0] !== "relire"; i++) await attendre(50);
  egal(vues(), ["relire"], "le bouton retour du navigateur marche");
  vrai(/\d+ phrases relues/.test($("#compteur").textContent), "compteur");
  finir();
})();
