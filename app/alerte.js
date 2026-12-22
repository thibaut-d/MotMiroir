// Repérage local, volontairement simple et incomplet, de la détresse et des menaces explicites.
// Aucun appel réseau, aucun compteur.
(function (global) {
  "use strict";
  // Le texte est comparé en minuscules et sans accents. Un adverbe peut s'intercaler
  // (« je veux juste mourir »), pas une négation.
  const ADVERBE = "(?:(?!pas |plus |jamais )[a-z]+ )?";
  const ENVIE = "j'ai (?:juste |vraiment |tellement |tres |trop )?envie (?:de |d')";
  const VOULOIR = "(?:(?:je (?:veux|vais|voudrais|prefere|prefererais|compte|pense a|songe a|vais finir par|finirai par)|" +
    "j'aimerais) " + ADVERBE + "|" + ENVIE + ")";
  // Compléments qui rendent la phrase figurée : « mourir de rire », « me tuer à la tâche », « tuer d'amour ».
  const FIGURE = "(?! (?:de |d')(?:rire|faim|soif|froid|chaud|honte|peur|trouille|ennui|fatigue|jalousie|curiosite|envie|" +
    "plaisir|amour|bonheur|impatience|rage)(?![a-z])| (?:a la tache|au travail|au boulot|a te|a vous|a lui|a leur|a le|a essayer|" +
    "a force|pour (?:ca|si peu|rien))(?![a-z])| que(?![a-z])| dans (?:tes|vos|ses|leurs) bras)";
  const OBJET = "(?! (?:le|la|les|un|une|des|ce|cet|cette|ces|mon|ma|mes|ton|ta|tes)(?![a-z])| l')"; // « crever le ballon »
  const JEU = "(?! (?:a|au|aux)(?![a-z]))"; // « défoncer à FIFA », « massacrer au tennis »
  const CORPS = "(?:la (?:gueule|tete|figure|tronche)|les (?:dents|jambes|bras))";
  const TUER = "tuer|buter|egorger|etrangler|poignarder|frapper|cogner|tabasser";
  const COUPS = "(?:" + TUER + "|crever)" + FIGURE + "|(?:defoncer|massacrer)" + JEU + "|faire (?:la peau|du mal)|" +
    "mettre une balle|(?:casser|peter|eclater|exploser|demonter) " + CORPS;
  const PROCHE = "(?:ta|ton|tes|votre|vos|sa|son|ses|ma|mon|mes) (?:mere|pere|parents|soeurs?|freres?|filles?|fils|enfants?|" +
    "gosses?|famille|femme|mari|mec|copine|copain|ex|chef|cheffe|patron|patronne|voisine?|chien|chat)";
  const VIVRE = "(?! (?:ici|avec|comme|dans|a|chez|en|sous|ensemble|ca|cela)(?![a-z]))";

  const DETRESSE = [
    VOULOIR + "(?:mourir|me tuer|me pendre|me flinguer|me foutre en l'air)" + FIGURE,
    VOULOIR + "crever" + FIGURE + OBJET,
    VOULOIR + "(?:me suicider|me faire du mal|m'ouvrir les veines|disparaitre (?:pour de bon|pour toujours)|etre morte?)",
    VOULOIR + "me jeter (?:par la fenetre|dans le vide|sous (?:un|le) (?:train|metro|camion)|d'un pont|du (?:pont|toit|balcon))",
    VOULOIR + "en finir(?! avec (?!la vie|ma vie|tout(?! ce)))",
    "j'ai (?:deja |souvent )?(?:pense a|songe a|essaye de|tente de|failli) (?:me tuer|mourir|en finir(?! avec)|me pendre)" + FIGURE,
    "me suicider|suicide-moi|mettre fin a (?:mes jours|ma vie)|idees? suicidaires?|je suis suicidaire",
    "(?:pense|pensais|songe) (?:souvent |parfois |encore |beaucoup )?au suicide",
    "je me (?:fais|suis fait) du mal(?! (?:au|a la|aux) )",
    "plus (?:envie|la force) de vivre" + VIVRE,
    "je (?:ne )?veux plus vivre" + VIVRE,
    "(?:tout le monde|vous|tu|ils|elles?|il) (?:serait|seriez|serais|seraient|irait|iraient) (?:bien )?mieux sans moi",
    "je (?:serais|suis) mieux morte?",
  ];
  const MENACER = "(?:je (?:vais|veux|voudrais|jure que je vais|finirai par|vais finir par) " + ADVERBE + "|" + ENVIE + ")";
  const MENACE = [
    MENACER + "(?:te|vous|le|la|les|lui|leur) (?:" + COUPS + ")",
    MENACER + "(?:" + TUER + ") " + PROCHE,
    "je (?:te|vous|le|la|les) (?:tue|tuerai|bute|buterai|egorge|egorgerai|frappe|frapperai|tabasse|tabasserai)(?![a-z])" + FIGURE,
    "je (?:te|vous|lui|leur) (?:casse|casserai|pete|peterai|eclate|eclaterai|explose|exploserai) " + CORPS,
    // « Tu vas mourir si tu continues à fumer » est une inquiétude : on exige une fin de phrase ou une échéance.
    "(?:tu vas|vous allez) (?:crever|mourir)(?= ?(?:[.!,;:\u2026]|$)| (?:demain|aujourd'hui|ce soir|cette nuit|bientot|je te))",
    "(?:tu es|t'es|vous etes) (?:un homme mort|une femme morte|des hommes morts)",
    "(?:ta|votre) (?:mort|derniere heure) (?:est proche|arrive|approche)",
  ];
  const compiler = (l) => new RegExp("(?<![a-z'])(?:" + l.join("|") + ")(?![a-z])");
  const RE_DETRESSE = compiler(DETRESSE), RE_MENACE = compiler(MENACE);
  const RE_PRENOM = new RegExp("(?<!\\p{L})[Vv]ais (?:" + TUER + ") \\p{Lu}\\p{Ll}+", "u"); // « je vais tuer Paul »

  function plier(texte) {
    return texte.toLowerCase().normalize("NFD").replace(/\p{Mn}/gu, "")
      .replace(/[\u2019\u2018\u02bc`]/g, "'").replace(/\s+/g, " ")
      .replace(/(?<![a-z'])j'?(?=(?:veux|vais|voudrais|pense|songe|te|vous|me) )/g, "je ");
  }

  // La détresse compte même dans une citation : l'auteur peut s'inquiéter pour quelqu'un.
  // Une menace citée, elle, n'est pas celle de l'auteur.
  function reperer(texte) {
    if (RE_DETRESSE.test(plier(texte))) return "detresse";
    const propre = global.MotMiroir ? global.MotMiroir.sansCitations(texte) : texte;
    return RE_MENACE.test(plier(propre)) || RE_PRENOM.test(propre) ? "menace" : "aucune";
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
    if (element.dataset.alerte === alerte) return; // inchangé : ne pas le faire relire par un lecteur d'écran
    element.dataset.alerte = alerte;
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
