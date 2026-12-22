// Étape 1 : le petit modèle relit chaque phrase terminée, dans le navigateur.
(function (global) {
  "use strict";
  const $ = (id) => document.getElementById(id);
  const G = global.MOTMIROIR_GRILLE, EXEMPLES = global.MOTMIROIR_EXEMPLES;
  const zone = $("message"), registre = $("registre"), cartes = $("cartes"), resume = $("resume");
  const M = global.MOTMIROIR_MODELE, MM = global.MotMiroir;

  if (!M || !MM || M.pretraitement !== MM.PRETRAITEMENT_VERSION) {
    resume.textContent = "Le petit modèle n'a pas pu se charger. Rechargez la page.";
    return;
  }

  let etat = { texte: "", phrases: [], analyses: 0 }, exemple = null, choisie = -1, vues = "";
  let brouillon = null; // {texte, registre} écrit par le visiteur, rendu par « Écrire le mien »
  const abonnes = [], surExemple = [];

  function creer(balise, classe, texte) {
    const e = document.createElement(balise);
    if (classe) e.className = classe;
    if (texte !== undefined) e.textContent = texte;
    return e;
  }

  // Un appel anonyme, sans texte ; son échec ne change rien pour le visiteur.
  function compter(evenement) {
    if (location.protocol === "file:" && !global.MOTMIROIR_ESSAI) return;
    fetch("/api/compte", {
      method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ evenement }),
    }).catch(() => {});
  }

  function analyser(texte) {
    const a = MM.analyser(M, texte, registre.value);
    a.g = a.familles.includes("G") || Object.keys(a.criteres).some((c) => c[0] === "G");
    return a;
  }

  const signalee = (a) => !!a && (a.teinte !== "aucune" || a.g);

  // Libellés à afficher et conseil du critère le plus grave, sinon de la famille, sinon général.
  function expliquer(a) {
    const codes = Object.keys(a.criteres).sort((x, y) => a.criteres[y] - a.criteres[x] || (x < y ? -1 : 1));
    const familles = a.familles.filter((f) => !codes.some((c) => c[0] === f));
    const noms = codes.map((c) => G.criteres[c].libelle).concat(codes.length ? [] : familles.map((f) => G.familles[f].libelle));
    const conseil = codes.length ? G.criteres[codes[0]].conseil : familles.length ? G.familles[familles[0]].conseil : G.general;
    return { noms: noms.length ? noms : ["À relire"], conseil };
  }

  function choisir(i) {
    choisie = i;
    editeur.choisir(i);
    for (const c of cartes.querySelectorAll(".carte")) {
      c.classList.toggle("choisie", Number(c.dataset.phrase) === i);
    }
  }

  function afficher() {
    const signalees = etat.phrases.map((p, i) => [p, i]).filter(([p]) => signalee(p.analyse));
    // Reconstruire des cartes identiques ferait perdre sa place au clavier.
    const nouvelles = JSON.stringify(signalees.map(([p, i]) => [i, p.texte, p.analyse.criteres, p.analyse.familles, p.analyse.teinte]));
    if (nouvelles !== vues) cartes.replaceChildren(...signalees.map(([p, i]) => {
      const { noms, conseil } = expliquer(p.analyse);
      const li = creer("li"), carte = creer("button", "carte"), extrait = creer("span", "extrait");
      carte.type = "button";
      carte.dataset.phrase = i;
      extrait.append(creer("span", p.analyse.teinte !== "aucune" ? "t-" + p.analyse.teinte : "g", p.texte));
      carte.append(extrait, creer("span", "noms", noms.join(" · ")), creer("span", "conseil", conseil));
      carte.addEventListener("click", () => choisir(i));
      li.append(carte);
      return li;
    }));
    vues = nouvelles;
    const n = etat.phrases.length, k = signalees.length, lues = etat.phrases.filter((p) => p.analyse).length;
    resume.textContent = !n ? "Écrivez un message, ou partez d'un exemple."
      : k ? (k > 1 ? k + " phrases signalées" : "1 phrase signalée") + " sur " + n + "."
      : lues < n ? "Chaque phrase est relue quand vous la terminez."
      : "Rien n'est signalé. Cela ne garantit pas que le message passera bien.";
    const alertes = etat.phrases.filter((p) => p.analyse).map((p) => global.MotMiroirAlerte.reperer(p.texte));
    global.MotMiroirAlerte.afficher($("encart"),
      alertes.includes("detresse") ? "detresse" : alertes.includes("menace") ? "menace" : "aucune");
    afficherCompteur();
  }

  function afficherCompteur() {
    const a = etat.analyses, cout = global.MOTMIROIR_MESURES && global.MOTMIROIR_MESURES.cout_moyen;
    let texte = (a > 1 ? a + " phrases analysées" : a + " phrase analysée") + " ici, pour 0 $ et sans envoyer votre texte.";
    if (cout && a) {
      texte += " Appeler le LLM à chaque fois aurait coûté environ " +
        (a * cout).toLocaleString("fr-FR", { minimumFractionDigits: 2, maximumFractionDigits: 2 }) + " $.";
    }
    $("compteur").textContent = texte;
  }

  function marquerExemple() {
    const intact = exemple && zone.value === exemple.texte && registre.value === exemple.registre;
    for (const b of $("exemples").children) {
      b.setAttribute("aria-pressed", String(!!intact && b.dataset.id === exemple.id));
    }
    return intact ? exemple : null;
  }

  const editeur = global.MotMiroirEditeur.creer(zone, $("calque"), {
    pause: 1200, analyser,
    surChangement(e) {
      etat = e;
      afficher();
      const intact = marquerExemple();
      for (const f of abonnes) f(etat, intact);
    },
    surChoix: choisir, // sans défiler : le visiteur est en train d'écrire
  });

  function ouvrir(x) {
    exemple = x;
    registre.value = x.registre;
    editeur.reinitialiser(x.texte);
  }

  const VIDE = { id: "", titre: "Écrire le mien", registre: "non_precise", texte: "" };
  for (const x of EXEMPLES.concat(VIDE)) {
    const b = creer("button", "", x.titre);
    b.type = "button";
    b.dataset.id = x.id;
    b.addEventListener("click", () => {
      const intact = marquerExemple();
      if (!intact) brouillon = zone.value.trim() ? { id: "", texte: zone.value, registre: registre.value } : null;
      if (x === VIDE) {
        if (intact) ouvrir(brouillon || VIDE);
        zone.focus();
        return;
      }
      ouvrir(x);
      for (const f of surExemple) f(x);
      compter("exemple");
    });
    $("exemples").append(b);
  }
  registre.addEventListener("change", () => editeur.reinitialiser());

  global.MotMiroirPage = {
    creer, compter, signalee,
    etat: () => etat,
    exempleIntact: marquerExemple,
    terminer: () => editeur.terminer(),
    surExemple(f) { surExemple.push(f); },
    abonner(f) { abonnes.push(f); f(etat, marquerExemple()); },
  };

  // Le premier exemple est déjà dans la page : on garde ce que le visiteur a pu taper entre-temps.
  exemple = EXEMPLES[0];
  editeur.reinitialiser();
})(window);
