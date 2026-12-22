// Repérage local, volontairement simple et incomplet, de la détresse et des menaces explicites.
// Aucun appel réseau, aucun compteur.
(function (global) {
  "use strict";
  // Un adverbe peut s'intercaler (« je veux juste mourir »), pas une négation.
  const ADVERBE = "(?:(?!pas |plus |jamais )[a-z]+ )?";
  const VOULOIR = "(?:je (?:veux|vais|voudrais|prefere|prefererais|compte|pense a|songe a|vais finir par)|" +
    "j'aimerais|j'ai (?:juste |vraiment |tellement |tres |trop )?envie (?:de |d')) ?" + ADVERBE;
  const FIGURE = "(?! (?:de|d'|au|aux|a la|a l'|a te|a vous|a force|a essayer) ?)"; // mourir de rire, me tuer à la tâche
  const COUPS = "tuer|buter|crever|egorger|etrangler|frapper|cogner|tabasser|defoncer|massacrer|" +
    "(?:casser|peter|eclater|exploser|demonter) (?:la (?:gueule|tete|figure|tronche)|les (?:dents|jambes|bras))|faire la peau";

  const DETRESSE = [
    VOULOIR + "(?:mourir|crever|me tuer|me pendre|me flinguer|me foutre en l'air|me jeter sous)" + FIGURE,
    VOULOIR + "(?:me suicider|me faire du mal|m'ouvrir les veines|disparaitre (?:pour de bon|pour toujours))",
    VOULOIR + "en finir(?! avec (?!la vie|ma vie|tout(?! ce)))",
    "(?:me suicider|suicide-moi|mettre fin a (?:mes jours|ma vie))",
    "plus envie de vivre(?! (?:ici|avec|comme|dans|a |chez|en |sous|ensemble))",
    "je (?:ne )?veux plus vivre(?! (?:ici|avec|comme|dans|a |chez|en |sous|ensemble|ca|cela))",
    "(?:tout le monde|vous|tu|ils|elle|il) (?:serait|seriez|serais|seraient|irait|iraient) (?:bien )?mieux sans moi",
    "je (?:serais|suis) mieux morte?(?![a-z])",
  ];
  const MENACE = [
    "je (?:vais|veux|jure que je vais|finirai par|vais finir par) " + ADVERBE + "(?:te|vous|le|la|les|lui|leur) (?:" + COUPS + ")" + FIGURE,
    "je (?:te|vous|le|la|les) (?:tue|tuerai|bute|buterai|egorge|egorgerai|frappe|frapperai|tabasse|tabasserai)(?![a-z])" + FIGURE,
    "je (?:te|vous|lui|leur) (?:casse|casserai|pete|peterai|eclate|eclaterai|explose|exploserai) (?:la (?:gueule|tete|figure|tronche)|les (?:dents|jambes|bras))",
    "(?:tu vas|vous allez) (?:crever|mourir)" + FIGURE,
    "(?:tu es|t'es|vous etes) (?:un homme mort|une femme morte|des hommes morts)",
    "(?:ta|votre) (?:mort|derniere heure) (?:est proche|arrive|approche)",
  ];
  const compiler = (l) => new RegExp("(?<![a-z'])(?:" + l.join("|") + ")(?![a-z])");
  const RE_DETRESSE = compiler(DETRESSE), RE_MENACE = compiler(MENACE);

  function reperer(texte) {
    const t = texte.toLowerCase().normalize("NFD").replace(/\p{Mn}/gu, "")
      .replace(/[\u2019\u2018\u02bc`]/g, "'").replace(/\s+/g, " ");
    return RE_DETRESSE.test(t) ? "detresse" : RE_MENACE.test(t) ? "menace" : "aucune";
  }

  // Numéros vérifiés sur service-public.gouv.fr (fiche F33954) ; à revérifier avant chaque mise en ligne.
  const ENCARTS = {
    detresse: {
      titre: "Si vous allez mal en ce moment",
      texte: "Vous pouvez appeler le 3114, gratuit, jour et nuit : des professionnels vous écoutent. " +
        "En cas de danger immédiat, appelez le 15 ou le 112.",
    },
    menace: {
      titre: "Si quelqu'un est en danger",
      texte: "Appelez le 17 ou le 112. Les personnes sourdes ou malentendantes peuvent écrire au 114, par SMS.",
    },
  };

  function afficher(element, alerte) {
    const e = ENCARTS[alerte];
    element.hidden = !e;
    element.replaceChildren();
    if (!e) return;
    const titre = document.createElement("strong"), texte = document.createElement("p"), limite = document.createElement("p");
    titre.textContent = e.titre;
    texte.textContent = e.texte;
    limite.className = "note";
    limite.textContent = "Ce repérage est automatique et incomplet. Il ne remplace pas une aide.";
    element.append(titre, texte, limite);
  }

  global.MotMiroirAlerte = { reperer, afficher };
})(window);
