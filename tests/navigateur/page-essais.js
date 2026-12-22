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

  // Au chargement : le premier exemple est déjà relu.
  const zone = $("#message"), cartes = () => $$("#cartes .carte");
  egal(zone.value, X[0].texte, "premier exemple affiché");
  egal(document.documentElement.dataset.statique, X[0].texte, "le HTML contient déjà ce texte");
  egal(cartes().length, 2, "deux phrases signalées dans le premier exemple");
  vrai(cartes()[0].textContent.includes("Généralisation"), "libellé du critère");
  vrai(cartes()[0].textContent.includes(G.criteres.B3.conseil), "conseil du critère");
  egal($$("#calque .phrase").length, 4, "quatre phrases dans le calque");
  vrai($("#encart").hidden, "pas d'encart");
  egal(X.length, 5, "cinq exemples");

  function taper(t) {
    zone.value = t; zone.setSelectionRange(t.length, t.length); zone.dispatchEvent(new Event("input"));
  }
  const avant = APPELS.length;
  taper("Tu es un amour d'avoir préparé le dîner hier.");
  egal(cartes().length, 1, "compliment coloré à tort");
  const m = window.MotMiroir.analyser(window.MOTMIROIR_MODELE, zone.value, $("#registre").value);
  egal(Object.keys(m.criteres), [], "sans critère");
  vrai(cartes()[0].textContent.includes(G.familles[m.familles[0]].conseil), "conseil de la famille");
  taper("À cause de toi, j'ai présenté ta partie sans préparation.");
  vrai(cartes()[0].textContent.includes(G.general), "conseil général");
  taper("On se voit dimanche chez maman.");
  egal(cartes().length, 0, "rien de signalé");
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
  egal(APPELS.length, avant, "aucune requête pendant la frappe");

  taper("Tu es toujours en retard. Tu es nul.");
  cartes()[1].click();
  egal($$("#calque .phrase").map((p) => p.classList.contains("choisie")), [false, true], "carte vers phrase");
  zone.setSelectionRange(3, 3); zone.dispatchEvent(new Event("click"));
  egal(cartes().map((c) => c.classList.contains("choisie")), [true, false], "phrase vers carte");

  // Toucher une phrase pour la corriger ne déplace pas la page.
  let defilements = 0;
  Element.prototype.scrollIntoView = () => { defilements++; };
  taper("Tu es nul. ".repeat(14));
  zone.setSelectionRange(140, 140); zone.dispatchEvent(new Event("click"));
  egal([defilements, cartes()[12].classList.contains("choisie")], [0, true], "pas de défilement");

  // Rien n'est reconstruit sans changement : le clavier et le lecteur d'écran restent en place.
  taper("Je vais me tuer. Tu es nul. Et puis");
  const carteAvant = cartes()[0], encartAvant = $("#encart").firstChild;
  carteAvant.focus();
  await attendre(1300);
  egal([cartes()[0] === carteAvant, document.activeElement === carteAvant, $("#encart").firstChild === encartAvant],
    [true, true, true], "cartes et encart conservés");

  // Le brouillon du visiteur revient après un détour par un exemple.
  taper("Mon brouillon à moi.");
  $("#registre").value = "formel"; $("#registre").dispatchEvent(new Event("change"));
  $("#exemples [data-id=voisin]").click();
  $("#exemples [data-id=client]").click();
  $("#exemples [data-id='']").click();
  egal([zone.value, $("#registre").value], ["Mon brouillon à moi.", "formel"], "brouillon rendu");
  $("#exemples [data-id='']").click();
  egal(zone.value, "Mon brouillon à moi.", "un second clic n'efface rien");
  taper("");
  $("#registre").value = "non_precise"; $("#registre").dispatchEvent(new Event("change"));

  for (const b of $$("#exemples button")) {
    b.click();
    const x = X.find((e) => e.id === b.dataset.id);
    egal([zone.value, $("#registre").value], x ? [x.texte, x.registre] : ["", "non_precise"], "exemple " + b.textContent);
    egal($$("#exemples button[aria-pressed=true]").length, 1, "un seul exemple actif");
  }
  $("#exemples [data-id=banal]").click();
  egal(cartes().length, 0, "message banal : rien");
  zone.dispatchEvent(new Event("input"));
  taper(zone.value + " Bises.");
  egal($$("#exemples button[aria-pressed=true]").length, 0, "exemple modifié");
  vrai(/\d+ phrases analysées/.test($("#compteur").textContent), "compteur");
  finir();
})();
