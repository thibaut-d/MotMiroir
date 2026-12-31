// Étape 1 : le petit modèle relit chaque phrase terminée, dans le navigateur. Et les trois vues de la page.
(function (global) {
  "use strict";
  const $ = (id) => document.getElementById(id);
  const G = global.MOTMIROIR_GRILLE, EXEMPLES = global.MOTMIROIR_EXEMPLES;
  const zone = $("message"), registre = $("registre"), fiche = $("fiche"), resume = $("resume");
  const M = global.MOTMIROIR_MODELE, MM = global.MotMiroir, L = global.MotMiroirLangue;
  const NIVEAUX = { clair: "À relire", moyen: "Peut mal passer", soutenu: "Risque fort", aucune: "Demande peu claire" };
  const RANG = { aucune: 0, clair: 1, moyen: 2, soutenu: 3 };
  const VERDICTS = { confirme: "Confirmé", fausse_alerte: "Fausse alerte", manque: "Ajouté par le LLM" };
  const PROCHE = 0.35; // une famille reconnue est précisée par son critère le plus probable au-dessus de ce score
  const PISTE = 0.3; // sans raison retenue, la famille la plus probable au-dessus de ce score sert de piste
  const CERTITUDE = 0.8; // un critère non confirmé donne une piste, sans couleur, au-dessus de ce score
  const RAISONS_MAX = 3;

  function creer(balise, classe, texte) {
    const e = document.createElement(balise);
    if (classe) e.className = classe;
    if (texte !== undefined) e.textContent = texte;
    return e;
  }

  for (const p of document.querySelectorAll(".points")) {
    for (let i = 0; i < 100; i++) p.append(creer("i", i < Number(p.dataset.nombre) ? "plein" : ""));
  }

  let etat = { texte: "", phrases: [], analyses: 0 }, exemple = null, choisie = -1, vue = "", vueFiche = "";
  let brouillon = null; // {texte, registre} écrit par le visiteur, rendu quand il revient à son message
  let avis = null;      // {registre, phrases: Map(texte → {verdict, criteres, remarque})}, posé par second-avis.js
  const abonnes = [], surExemple = [];

  // Un appel anonyme, sans texte ; son échec ne change rien pour le visiteur.
  function compter(evenement) {
    if (location.protocol === "file:" && !global.MOTMIROIR_ESSAI) return;
    fetch("/api/compte", {
      method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ evenement }),
    }).catch(() => {});
  }

  function analyser(texte) {
    const lu = MM.sansCitations(texte), langue = L && L.notes(lu, registre.value);
    if (!langue && L && L.seule()) return { attente: true, teinte: "aucune", criteres: {}, atouts: {}, familles: [], score: 0, rouge: 0, g: false, p: {}, piste: "" };
    const a = MM.analyser(M, texte, registre.value, langue);
    a.g = a.familles.includes("G") || Object.keys(a.criteres).some((c) => c[0] === "G");
    a.p = MM.probabilites(M, lu, registre.value, langue);
    a.piste = a.teinte !== "aucune" || a.g ? "" : Object.keys(G.criteres)
      .filter((c) => c[0] !== "G" && a.p[c] >= CERTITUDE).sort((x, y) => a.p[y] - a.p[x])[0] || "";
    return a;
  }

  function verdict(phrase) {
    const v = avis && avis.registre === registre.value && avis.phrases.get(phrase.texte);
    return v && v.verdict !== "rien" ? v : null;
  }
  // Une piste ne tient que tant que le LLM ne s'est pas prononcé sur la phrase.
  const enPiste = (p) => !!p.analyse && !!p.analyse.piste && !(avis && avis.registre === registre.value && avis.phrases.has(p.texte));
  const marque = (phrase) => ({ fausse_alerte: "leve", manque: "ajout" })[(verdict(phrase) || {}).verdict] || (enPiste(phrase) ? "a-verifier" : "");
  const signalee = (a) => !!a && (a.teinte !== "aucune" || a.g);
  const aRevoir = (p) => signalee(p.analyse) || !!verdict(p) || enPiste(p);

  // Toutes les raisons retenues, de la plus probable à la moins probable, chacune avec son conseil.
  function expliquer(a) {
    if (a.piste) return [{ ...G.criteres[a.piste], libelle: G.criteres[a.piste].libelle + " ?", p: a.p[a.piste] }];
    const codes = Object.keys(a.criteres), familles = [];
    for (const f of a.familles) {
      if (codes.some((c) => c[0] === f)) continue;
      const proche = Object.keys(G.criteres).filter((c) => c[0] === f && a.p[c] >= PROCHE).sort((x, y) => a.p[y] - a.p[x])[0];
      if (proche) codes.push(proche);
      else familles.push({ ...G.familles[f], p: a.p["fam:" + f] });
    }
    const raisons = codes.map((c) => ({ ...G.criteres[c], p: a.p[c] }));
    if (!raisons.length) raisons.push(...familles);
    if (!raisons.length) {
      const f = Object.keys(G.familles).filter((x) => x !== "G" && a.p["fam:" + x] >= PISTE).sort((x, y) => a.p["fam:" + y] - a.p["fam:" + x])[0];
      if (f) raisons.push({ ...G.familles[f], p: a.p["fam:" + f] });
    }
    if (!raisons.length) raisons.push({ libelle: "À relire", court: G.general, p: a.rouge });
    return raisons.sort((x, y) => (y.p ?? 0) - (x.p ?? 0)).slice(0, RAISONS_MAX);
  }

  function rendreRaison(r) {
    const bloc = creer("div", "raison"), nom = creer("div", "nom", r.libelle);
    bloc.append(nom);
    if (r.p !== undefined) {
      const jauge = creer("progress"), pour = Math.round(r.p * 100);
      nom.append(creer("span", "", pour + " %"));
      jauge.max = 100;
      jauge.value = pour;
      jauge.setAttribute("aria-label", "Score");
      bloc.append(jauge);
    }
    bloc.append(creer("p", "", r.court));
    return bloc;
  }

  function choisir(i) {
    choisie = i;
    editeur.choisir(i);
    rendreFiche();
  }

  function rendreFiche() {
    const liste = etat.phrases.map((p, i) => i).filter((i) => aRevoir(etat.phrases[i]));
    const p = etat.phrases[choisie], rang = liste.indexOf(choisie);
    fiche.hidden = rang < 0;
    const v = rang < 0 ? null : verdict(p);
    // Reconstruire une fiche identique ferait perdre sa place au clavier.
    const nouvelle = rang < 0 ? "" : JSON.stringify([liste, choisie, p.texte, registre.value, v]);
    if (nouvelle === vueFiche) return;
    vueFiche = nouvelle;
    const actif = document.activeElement && fiche.contains(document.activeElement) ? document.activeElement.dataset.sens : null;
    fiche.replaceChildren();
    if (rang < 0) return;
    const tete = creer("div", "fiche-tete");
    const niveau = v ? creer("span", "niveau renfort", VERDICTS[v.verdict])
      : enPiste(p) ? creer("span", "niveau a-verifier", "Piste à vérifier")
      : creer("span", "niveau t-" + p.analyse.teinte, NIVEAUX[p.analyse.teinte]);
    tete.append(niveau);
    if (liste.length > 1) {
      const pas = creer("div", "pas");
      const bouton = (sens, signe, nom) => {
        const b = creer("button", "", signe);
        b.type = "button";
        b.dataset.sens = sens;
        b.setAttribute("aria-label", nom);
        b.addEventListener("click", () => choisir(liste[(rang + Number(sens) + liste.length) % liste.length]));
        return b;
      };
      pas.append(bouton("-1", "‹", "Phrase signalée précédente"), creer("span", "", rang + 1 + " sur " + liste.length),
        bouton("1", "›", "Phrase signalée suivante"));
      tete.append(pas);
    }
    fiche.append(tete, creer("p", liste.length > 1 || enPiste(p) ? "citee" : "cache", p.texte));
    if (v) {
      const noms = v.criteres.map((c) => G.criteres[c].libelle).join(", ");
      const bloc = creer("div", "raison");
      if (noms) bloc.append(creer("div", "nom", noms));
      bloc.append(creer("p", "", v.remarque));
      fiche.append(bloc);
    } else fiche.append(...expliquer(p.analyse).map(rendreRaison));
    if (actif) { const b = fiche.querySelector('[data-sens="' + actif + '"]'); if (b) b.focus(); }
  }

  function afficher() {
    const n = etat.phrases.length, revoir = etat.phrases.filter(aRevoir), lues = etat.phrases.filter((p) => p.analyse).length;
    const attente = etat.phrases.some((p) => p.analyse && p.analyse.attente);
    const pistes = revoir.filter(enPiste).length;
    const reste = revoir.filter((p) => (verdict(p) || {}).verdict !== "fausse_alerte").length - pistes;
    const suite = pistes > 1 ? pistes + " pistes à vérifier." : "une piste à vérifier.";
    if (!etat.phrases[choisie] || !aRevoir(etat.phrases[choisie])) {
      const poids = (p) => (p.analyse ? RANG[p.analyse.teinte] : 0);
      choisie = revoir.length ? etat.phrases.indexOf(revoir.reduce((x, y) => (poids(y) > poids(x) ? y : x))) : -1;
      editeur.choisir(choisie);
    }
    rendreFiche();
    resume.textContent = !n ? "Chaque phrase est relue quand vous la terminez."
      : reste ? (reste > 1 ? reste + " phrases à revoir" : "1 phrase à revoir") + " sur " + n + (pistes ? ", et " + suite : ".")
      : attente ? "Le modèle de langue relit votre message…"
      : pistes ? "Rien de net, mais " + suite
      : lues < n ? "Chaque phrase est relue quand vous la terminez."
      : "Rien n'est signalé. Cela ne garantit pas que le message passera bien.";
    const alertes = etat.phrases.filter((p) => p.analyse).map((p) => global.MotMiroirAlerte.reperer(p.texte));
    global.MotMiroirAlerte.afficher($("encart"),
      alertes.includes("detresse") ? "detresse" : alertes.includes("menace") ? "menace" : "aucune");
    afficherCompteur();
    afficherMoteur();
  }

  // Qui relit, selon les préférences et l'état du chargement.
  function afficherMoteur() {
    const mode = L ? L.mode().langue : null, etatLangue = mode && L.etat();
    $("moteur").textContent = !mode ? "Relu par le modèle rapide."
      : etatLangue === "absent" ? "Le modèle de langue n'a pas pu se charger : le modèle rapide travaille seul."
      : etatLangue === "attente" ? "Le modèle de langue se charge…"
      : mode === "seule" ? "Relu par le modèle de langue." : "Relu par le modèle rapide, puis par le modèle de langue.";
  }

  function afficherCompteur() {
    const a = etat.analyses, cout = global.MOTMIROIR_MESURES && global.MOTMIROIR_MESURES.cout_moyen;
    let texte = (a > 1 ? a + " phrases relues" : a + " phrase relue") + " sur votre appareil : 0 $.";
    if (cout && a) {
      texte += " Avec un LLM à chaque fois : environ " +
        (a * cout).toLocaleString("fr-FR", { minimumFractionDigits: 2, maximumFractionDigits: 2 }) + " $.";
    }
    $("compteur").textContent = texte;
  }

  const exempleIntact = () => (exemple && zone.value === exemple.texte && registre.value === exemple.registre ? exemple : null);

  function rendreTete() {
    const x = exempleIntact(), avatar = $("avatar");
    $("qui").textContent = x ? x.titre : "Votre message";
    avatar.hidden = !x;
    if (x) {
      avatar.className = "avatar a-" + EXEMPLES.indexOf(x);
      avatar.textContent = initiale(x);
    }
  }

  const initiale = (x) => x.titre.replace(/^(Le|Votre) /, "")[0].toUpperCase();

  const editeur = global.MotMiroirEditeur.creer(zone, $("calque"), {
    pause: 1200, analyser, marque,
    surChangement(e) {
      etat = e;
      afficher();
      rendreTete();
      for (const f of abonnes) f(etat, exempleIntact());
    },
    surChoix: (i) => { // sans défiler : le visiteur est en train d'écrire
      if (!aRevoir(etat.phrases[i])) return;
      choisir(i);
      fiche.after($("reponse")); // la phrase touchée passe devant le conseil du LLM
    },
  });

  function garderBrouillon() {
    if (!exempleIntact()) brouillon = zone.value.trim() ? { texte: zone.value, registre: registre.value } : null;
  }

  function ouvrir(x, texte) {
    exemple = x;
    registre.value = texte.registre;
    choisie = -1;
    editeur.reinitialiser(texte.texte);
  }

  // Vues : #relire, #ecrire, #exemple-<id>, #comprendre (et #coulisses, son ancien nom).
  function router(premiere) {
    const ancre = location.hash.slice(1), x = EXEMPLES.find((e) => ancre === "exemple-" + e.id);
    const demandee = x || ancre === "ecrire" ? ancre : ["comprendre", "coulisses"].includes(ancre) ? "comprendre" : "relire";
    if (demandee === vue) return;
    vue = demandee;
    garderBrouillon();
    if (x) {
      if (exempleIntact() !== x) ouvrir(x, x);
      for (const f of surExemple) f(x);
    } else if (vue === "ecrire" && exempleIntact()) {
      ouvrir(null, brouillon || { texte: "", registre: "non_precise" });
      for (const f of surExemple) f({ texte: zone.value });
    }
    const section = x || vue === "ecrire" ? "message" : vue;
    for (const s of ["relire", "message", "comprendre"]) $("v-" + s).hidden = s !== section;
    for (const o of document.querySelectorAll("[data-onglet]")) {
      if ((section === "comprendre") === (o.dataset.onglet === "comprendre")) o.setAttribute("aria-current", "page");
      else o.removeAttribute("aria-current");
    }
    $("saisie").textContent = brouillon ? brouillon.texte.trim().slice(0, 120) : "Écrivez votre message…";
    $("saisie").classList.toggle("brouillon", !!brouillon);
    if (premiere) return;
    global.scrollTo(0, 0);
    if (vue === "ecrire") zone.focus();
    else $("v-" + section).querySelector("h1").focus({ preventScroll: true });
  }

  function aller(ancre) {
    location.hash = ancre;
    router();
  }

  EXEMPLES.forEach((x, i) => {
    const li = creer("li"), b = creer("button"), textes = creer("span"), avatar = creer("span", "avatar a-" + i, initiale(x));
    b.type = "button";
    b.dataset.id = x.id;
    avatar.setAttribute("aria-hidden", "true");
    textes.append(creer("strong", "", x.titre), creer("span", "apercu", x.texte));
    b.append(avatar, textes);
    b.addEventListener("click", () => {
      aller("exemple-" + x.id);
      compter("exemple");
    });
    li.append(b);
    $("exemples").append(li);
  });

  if (!M || !MM || M.pretraitement !== MM.PRETRAITEMENT_VERSION) {
    $("saisie").disabled = true;
    $("saisie").textContent = "Le petit modèle n'a pas pu se charger. Rechargez la page.";
    for (const b of $("exemples").querySelectorAll("button")) b.disabled = true;
    return;
  }

  if (L) L.surChangement(() => editeur.reanalyser());
  $("saisie").addEventListener("click", () => aller("ecrire"));
  registre.addEventListener("change", () => editeur.reinitialiser());
  global.addEventListener("hashchange", () => router());

  global.MotMiroirPage = {
    creer, compter, signalee, exempleIntact, aller, VERDICTS,
    etat: () => etat,
    terminer: () => editeur.terminer(),
    // Marque les phrases du message selon l'avis ; null l'efface. Une phrase réécrite perd sa marque.
    poserAvis(nouveau) {
      avis = nouveau;
      if (avis) {
        const i = etat.phrases.findIndex((p) => ["fausse_alerte", "manque"].includes((verdict(p) || {}).verdict));
        if (i >= 0) choisie = i;
      }
      editeur.choisir(choisie);
      afficher();
    },
    surExemple(f) { surExemple.push(f); },
    abonner(f) { abonnes.push(f); f(etat, exempleIntact()); },
  };

  editeur.reinitialiser(); // le navigateur a pu rendre un texte au rechargement
  router(true);
})(window);
