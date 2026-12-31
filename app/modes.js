// Les modes de relecture proposés dans preferences.html, et le choix du visiteur, gardé dans son navigateur.
// Pour ajouter un modèle : une ligne ici (« experimental: true » s'il est à l'essai), son calcul, puis sa mesure dans entrainement/banc.py.
(function (global) {
  "use strict";
  const CLE = "pese-mots.mode";
  // langue : null (sac de mots seul), « melange » (sac de mots, puis modèle de langue) ou « seule ». Voir langue/reglage.js.
  const LISTE = [
    { id: "deux-vitesses", nom: "Deux vitesses", langue: "melange",
      texte: "Le modèle rapide colore tout de suite. Le modèle de langue relit ensuite la phrase entière et corrige la couleur et les raisons." },
    { id: "rapide", nom: "Modèle rapide seul", langue: null,
      texte: "Il pèse les mots un par un. Presque rien à télécharger, mais plus de fausses alertes." },
    { id: "langue", nom: "Modèle de langue seul", langue: "seule",
      texte: "Il lit la phrase entière et décide de tout, mais il explique moins bien ses raisons. Rien ne s'affiche avant la fin de son chargement." },
  ];

  // Le mode choisi, ou null si le visiteur n'a rien choisi (ou si le navigateur refuse de garder ce choix).
  function choisi() {
    try {
      const id = global.localStorage.getItem(CLE);
      return LISTE.find((m) => m.id === id) || null;
    } catch (e) { return null; }
  }

  // Sans choix, un navigateur en économie de données ne télécharge pas le grand modèle.
  function courant() {
    const reseau = global.navigator.connection;
    return choisi() || (reseau && reseau.saveData ? LISTE.find((m) => m.id === "rapide") : LISTE[0]);
  }

  function choisir(id) {
    try {
      global.localStorage.setItem(CLE, id);
      return choisi() !== null;
    } catch (e) { return false; }
  }

  global.MotMiroirModes = { CLE, LISTE, choisi, courant, choisir };
})(window);
