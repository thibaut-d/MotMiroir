// Étape 2 : l'avis du LLM, seulement quand le visiteur le demande.
(function (global) {
  "use strict";
  const P = global.MotMiroirPage, V = global.MotMiroirAvis, C = global.MOTMIROIR_CONSIGNE, G = global.MOTMIROIR_GRILLE;
  if (!P) return;
  const $ = (id) => document.getElementById(id);
  const bouton = $("demander"), copier = $("copier"), registre = $("registre");
  const ERREURS = {
    quota: "Vous avez utilisé vos avis du mois.",
    cadence: "Trop de demandes d'affilée. Réessayez dans quelques minutes.",
    budget: "Le budget du mois est épuisé.",
    panne: "Le LLM ne répond pas pour le moment. Cet essai ne compte pas dans vos avis.",
    demande: "Votre message n'a pas pu être lu par le service.",
    reseau: "Le service n'a pas pu être joint.",
  };
  const SUITE = " Vous pouvez utiliser votre propre LLM ci-dessous.";
  let service = null;    // dernier état connu du service, null s'il est injoignable
  let enAttente = false;
  let affiche = null;    // {texte, registre, demande, avis, source} du dernier avis affiché
  let copie = null;      // {demande, texte, registre} au moment de la copie

  function photographier() {
    const e = P.etat();
    return {
      texte: e.texte, registre: registre.value,
      demande: V.demande(e.phrases.map((p) => p.texte),
        e.phrases.map((p) => p.analyse || { criteres: {}, familles: [], teinte: "aucune" }), registre.value),
    };
  }

  // Raison pour laquelle un appel est impossible, ou "".
  function empechement(phrases) {
    const longueur = phrases.reduce((n, p) => n + p.texte.length, 0);
    if (!phrases.length) return "Écrivez d'abord un message.";
    if (longueur > C.caracteres_max) return "Le LLM lit 1 500 caractères au plus ; votre message en a " + longueur.toLocaleString("fr-FR") + ".";
    if (phrases.length > C.phrases_max) return "Le LLM lit 20 phrases au plus ; votre message en a " + phrases.length + ".";
    if (service && !service.restants) return "Vous avez utilisé vos avis du mois. Vous pouvez encore utiliser votre propre LLM.";
    if (service && !service.budget) return "Le budget du mois est épuisé. Vous pouvez utiliser votre propre LLM.";
    return "";
  }

  function rafraichir() {
    const exemple = P.exempleIntact(), enregistre = !!(exemple && exemple.avis);
    const raison = enregistre ? "" : empechement(P.etat().phrases);
    bouton.disabled = enAttente || !!raison;
    $("restants").textContent = enregistre ? "Ici, la réponse est déjà enregistrée : rien n'est envoyé."
      : raison || (service ? service.restants + " avis restant" + (service.restants > 1 ? "s" : "") + " ce mois-ci." : "");
    $("bandeau").hidden = !(service && service.simule);
    const aJour = !!affiche && affiche.texte === P.etat().texte && affiche.registre === registre.value;
    $("perime").hidden = !affiche || aJour;
    $("appel").hidden = aJour && !enAttente;
    if (copier.open) $("prompt").value = V.prompt(photographier().demande);
  }

  async function actualiser() {
    try {
      const r = await fetch("/api/etat");
      service = r.ok ? await r.json() : null;
    } catch (e) {
      service = null;
    }
    rafraichir();
  }

  function dire(message) {
    $("erreur").textContent = message;
    $("erreur").hidden = !message;
  }

  function effacer() {
    affiche = null;
    $("reponse").replaceChildren();
    $("bilan").hidden = true;
    P.poserAvis(null);
  }

  const pluriel = (n, mot) => n + " " + mot + (n > 1 ? "s" : "");
  const BILAN = [["confirme", "confirmée"], ["fausse_alerte", "corrigée"], ["manque", "ajoutée"]];

  function resumer(avis) {
    const lignes = BILAN.map(([v, mot]) => [avis.phrases.filter((p) => p.verdict === v).length, mot]).filter(([n]) => n)
      .map(([n, mot]) => pluriel(n, mot));
    $("bilan").replaceChildren(...(lignes.length ? lignes : ["Le LLM ne signale rien"]).map((l) => P.creer("li", "", l)));
    $("bilan").hidden = false;
  }

  // Pour comparer deux LLM : l'avis déjà affiché sur le même message, replié sous le nouveau.
  function garder(photo) {
    if (!affiche || affiche.texte !== photo.texte || affiche.registre !== photo.registre) return null;
    const e = P.creer, bloc = e("details", "pli precedent"), liste = e("ul");
    for (const p of affiche.avis.phrases) {
      if (p.verdict === "rien") continue;
      const li = e("li"), noms = p.criteres.map((c) => G.criteres[c].libelle).join(", ");
      li.append(e("strong", "", P.VERDICTS[p.verdict] + (noms ? " : " + noms : "")),
        e("p", "", affiche.demande.phrases[p.n - 1].texte), e("p", "note", p.remarque));
      liste.append(li);
    }
    bloc.append(e("summary", "", "Comparer avec l'avis précédent"), liste, e("p", "", affiche.avis.conseil), e("p", "note", affiche.source));
    return bloc;
  }

  function montrer(avis, photo, source) {
    const e = P.creer, encart = e("div", "encart"), ensemble = e("section", "conseil");
    global.MotMiroirAlerte.afficher(encart, avis.alerte);
    ensemble.append(e("h2", "", "Conseil d'ensemble"), e("p", "", avis.conseil));
    const ancien = garder(photo);
    $("reponse").replaceChildren(encart, ensemble, e("p", "note", source));
    if (ancien) $("reponse").append(ancien);
    $("bilan").after($("reponse")); // le conseil d'abord ; toucher une phrase ramène sa fiche devant (page.js)
    resumer(avis);
    affiche = Object.assign({ avis, source }, photo);
    P.poserAvis({ registre: photo.registre, phrases: new Map(avis.phrases.map((p) => [photo.demande.phrases[p.n - 1].texte, p])) });
    dire("");
    rafraichir();
    $("bilan").focus({ preventScroll: true });
    $("v-message").scrollIntoView({ block: "start" }); // les changements se lisent dans le message
  }

  function echouer(raison) {
    dire((ERREURS[raison] || ERREURS.reseau) + SUITE);
    copier.open = true;
    rafraichir();
  }

  async function appeler(photo) {
    const arret = new AbortController(), minuterie = setTimeout(() => arret.abort(), 110000);
    try {
      const r = await fetch("/api/avis", {
        method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(photo.demande),
        signal: arret.signal,
      });
      const corps = await r.json();
      if (!r.ok) return echouer(corps.raison);
      montrer(V.controler(corps, photo.demande), photo,
        corps.source === "simule" ? "Réponse simulée : aucun LLM n'a été appelé." : "Avis de " + corps.modele + ", demandé à l'instant.");
    } catch (e) {
      echouer("reseau");
    } finally {
      clearTimeout(minuterie);
    }
  }

  bouton.addEventListener("click", async () => {
    if (enAttente) return;
    dire("");
    const exemple = P.exempleIntact();
    if (exemple && exemple.avis) {
      const a = exemple.avis;
      const date = new Date(a.date + "T12:00:00").toLocaleDateString("fr-FR", { day: "numeric", month: "long", year: "numeric" });
      // « Bien vu » ou « manqué » se juge sur les couleurs affichées, pas sur celles du jour de l'enregistrement.
      P.terminer();
      const actuelle = photographier().demande, demande = actuelle.phrases.length === a.demande.phrases.length ? actuelle : a.demande;
      montrer(V.controler(a.reponse, demande), { texte: exemple.texte, registre: exemple.registre, demande },
        "Réponse enregistrée le " + date + " avec " + a.modele + ", sans appel.");
      P.compter("avis_enregistre");
      return;
    }
    P.terminer();
    enAttente = true;
    $("attente").textContent = "Le LLM relit votre message…";
    rafraichir();
    await appeler(photographier());
    enAttente = false;
    $("attente").textContent = "";
    await actualiser();
  });

  copier.addEventListener("toggle", rafraichir);

  function retenir() {
    P.terminer();
    copie = photographier();
    $("prompt").value = V.prompt(copie.demande);
    P.compter("prompt_copie");
  }
  $("prompt").addEventListener("copy", () => { if (!copie || copie.texte !== P.etat().texte) copie = photographier(); });
  $("copier-prompt").addEventListener("click", async () => {
    retenir();
    try {
      await navigator.clipboard.writeText($("prompt").value);
      $("copie").textContent = "Copié.";
    } catch (e) {
      $("prompt").select();
      $("copie").textContent = "Copie refusée par le navigateur : le texte est sélectionné, copiez-le à la main.";
    }
  });
  $("afficher").addEventListener("click", () => {
    const photo = copie || photographier();
    try {
      const avis = V.lireCollage($("colle").value, photo.demande);
      $("erreur-colle").textContent = "";
      montrer(avis, photo, "Réponse que vous avez collée.");
    } catch (e) {
      $("erreur-colle").textContent = "Cette réponse n'a pas pu être lue. Vérifiez que vous avez collé toute la réponse, " +
        "et qu'elle porte sur la dernière consigne copiée.";
    }
  });

  P.abonner(rafraichir);
  P.surExemple((x) => {
    if (affiche && affiche.texte !== x.texte) effacer();
    rafraichir();
  });
  global.MotMiroirSecondAvis = { actualiser };
  actualiser();
})(window);
