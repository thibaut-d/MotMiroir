// Proposer une phrase, puis suivre sa relecture sans compte : un code secret, tiré ici, sert de clé.
(function (global) {
  "use strict";
  const $ = (id) => document.getElementById(id);
  const RANGEMENT = "pese-mots.suivi", CODE = /^[0-9a-f]{32}$/, CODES_MAX = 10;
  const STATUTS = {
    a_relire: ["En modération", ""], quarantaine: ["Mise à part", "Une personne doit la relire. Elle n'est pas publiée."],
    validee: ["Validée", "Elle sera bientôt publiée."], publiee: ["Publiée", ""], refusee: ["Refusée", ""],
  };
  const RESSENTIS = { blesse: "peut blesser", passe: "passe bien", incertain: "à discuter" };
  const REFUS = {
    jour: "Vous avez envoyé beaucoup de propositions aujourd'hui. Gardez votre texte et réessayez demain.",
    pleine: "Le site ne prend plus de propositions pour le moment. Gardez votre texte et réessayez demain.",
    cadence: "Vous avez envoyé beaucoup de propositions. Réessayez dans dix minutes.",
    phrase: "Cette proposition n'a pas pu être lue. Vérifiez le texte, puis réessayez.",
  };

  function creer(balise, classe, texte) {
    const e = document.createElement(balise);
    if (classe) e.className = classe;
    if (texte !== undefined) e.textContent = texte;
    return e;
  }
  const hasard = () => Array.from(crypto.getRandomValues(new Uint8Array(16)), (x) => x.toString(16).padStart(2, "0")).join("");

  // « moi » sert à déposer ; « autres », reçus par un lien, ne servent qu'à suivre. Un lien piégé ne
  // peut donc pas faire déposer un texte sous le code de quelqu'un d'autre.
  // Sans stockage (navigation privée), les codes ne vivent que le temps de la page.
  let moi = "", autres = [], garde = true, avis = "";
  const codes = () => [moi, ...autres].filter(Boolean);

  // Un autre onglet a pu ranger un code entre-temps : on réunit, on n'écrase jamais.
  function relire() {
    try {
      const lu = JSON.parse(localStorage.getItem(RANGEMENT) || "{}") || {};
      const range = typeof lu.moi === "string" && CODE.test(lu.moi) ? lu.moi : "";
      const connus = [moi, ...autres, ...(Array.isArray(lu.autres) ? lu.autres : [])];
      moi = range || moi;
      autres = [...new Set(connus)].filter((c) => typeof c === "string" && CODE.test(c) && c !== moi);
    } catch (_) { garde = false; }
  }
  function ranger() {
    try {
      if (codes().length) localStorage.setItem(RANGEMENT, JSON.stringify({ moi, autres })); else localStorage.removeItem(RANGEMENT);
    } catch (_) { garde = false; }
  }

  // Les codes suivent le « # » : le navigateur ne les envoie pas dans l'adresse demandée au serveur.
  function lireLien() {
    const recus = location.hash.slice(1).split(".");
    if (!recus.every((c) => CODE.test(c))) return false;
    relire();
    const nouveaux = [...new Set(recus)].filter((c) => !codes().includes(c)), place = Math.max(0, CODES_MAX - codes().length);
    autres.push(...nouveaux.slice(0, place));
    ranger();
    history.replaceState(null, "", location.pathname + location.search);
    avis = nouveaux.length > place ? "Cet appareil suit déjà trop de liens. Celui-ci n'a pas été ajouté en entier."
      : nouveaux.length ? "Suivi ajouté à cet appareil." : "";
    return true;
  }

  async function appeler(chemin, corps) {
    try {
      const r = await fetch(chemin, corps === undefined ? { signal: AbortSignal.timeout(20000) } : {
        method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(corps), signal: AbortSignal.timeout(20000),
      });
      const reponse = await r.json().catch(() => ({}));
      return r.ok ? { ok: true, ...reponse } : { ok: false, raison: reponse.raison || "panne" };
    } catch (_) {
      return { ok: false, raison: "panne" };
    }
  }

  function dire(texte) {
    $("erreur").textContent = texte;
    $("erreur").hidden = !texte;
  }

  function carte(p, code) {
    const li = creer("li"), tete = creer("div", "fiche-tete"), [nom, detail] = STATUTS[p.statut] || [p.statut, ""];
    tete.append(creer("strong", "statut s-" + p.statut, nom), creer("span", "note", "n° " + p.numero));
    li.append(tete);
    if (p.texte) li.append(creer("p", "propos", p.texte));
    else if (!p.corrige) li.append(creer("p", "note", p.statut === "quarantaine" ? "Le texte n'est plus affiché." : "Votre texte n'est plus affiché ou a été effacé."));
    if (p.corrige && p.corrige !== p.texte) li.append(creer("p", "note", p.texte ? "Version corrigée :" : "Version publiée :"), creer("p", "propos", p.corrige));
    if (detail) li.append(creer("p", "note", detail));
    if (p.motif) li.append(creer("p", "note", "Motif : " + p.motif));
    const b = creer("button", "lien", "Supprimer");
    b.type = "button";
    b.setAttribute("aria-label", "Supprimer la proposition n° " + p.numero);
    b.addEventListener("click", async () => {
      // Deux appuis : la suppression ne se rattrape pas.
      if (!b.dataset.sur) {
        b.dataset.sur = "1";
        b.textContent = "Supprimer pour de bon ?";
        b.setAttribute("aria-label", "Supprimer pour de bon la proposition n° " + p.numero);
        $("etat-miennes").textContent = "Appuyez une seconde fois pour supprimer la proposition n° " + p.numero + ".";
        return;
      }
      b.disabled = true;
      const r = await appeler("/api/suivi/effacer", { suivi: code, numero: p.numero });
      if (r.ok || r.raison === "inconnue") {
        li.remove();
        await rafraichir();
        const suite = $("etat-miennes").textContent;
        $("etat-miennes").textContent = "Proposition n° " + p.numero + " supprimée. " + suite;
        $("etat-miennes").focus();
      } else {
        b.disabled = false;
        $("etat-miennes").textContent = r.raison === "gardee" ? "Cette proposition est conservée le temps d'une décision. Écrivez-nous depuis la page Contact."
          : "La suppression a échoué. Réessayez dans un moment.";
      }
    });
    li.append(b);
    return li;
  }

  let tour = 0;
  async function rafraichir() {
    const ici = ++tour;
    const suivis = codes();
    $("miennes").hidden = !suivis.length;
    if (!suivis.length) return $("liste-miennes").replaceChildren();
    $("lien").value = location.origin + location.pathname + "#" + suivis.join(".");
    const reponses = await Promise.all(suivis.map((c) => appeler("/api/suivi", { suivi: c })));
    if (ici !== tour) return;
    const cartes = reponses.flatMap((r, i) => (r.ok ? r.phrases.map((p) => [p, suivis[i]]) : []))
      .sort((a, b) => b[0].numero - a[0].numero).map(([p, c]) => carte(p, c));
    const panne = reponses.some((r) => !r.ok);
    // Une panne ne doit pas faire croire que les propositions ont disparu.
    if (!panne || cartes.length) $("liste-miennes").replaceChildren(...cartes);
    $("etat-miennes").textContent = (avis ? avis + " " : "") + (panne ? "Le suivi ne répond pas. Vos propositions ne sont pas perdues : rechargez la page plus tard."
      : !cartes.length ? "Aucune proposition pour le moment."
        : garde ? "" : "Votre navigateur ne garde pas ce suivi. Copiez le lien secret avant de quitter la page.");
    avis = "";
  }

  let envoi = false, cles = new Map();
  $("proposer").addEventListener("submit", async (e) => {
    e.preventDefault();
    if (envoi) return;
    const texte = $("texte").value.trim(), ressenti = document.querySelector("[name=ressenti]:checked");
    if (!texte) { $("texte").focus(); return dire("Écrivez la phrase ou le message."); }
    if (!ressenti) { document.querySelector("[name=ressenti]").focus(); return dire("Dites si cette phrase peut blesser, selon vous."); }
    dire("");
    $("etat").textContent = "";
    relire();
    if (!moi) moi = hasard();
    ranger();
    const d = { suivi: moi, texte, registre: $("registre").value, situation: $("situation").value.trim(), ressenti: ressenti.value,
      pseudonyme: $("pseudonyme").value.trim(), site: $("site").value };
    // La même clé pour le même contenu : renvoyer après une panne ne crée pas de doublon.
    const contenu = JSON.stringify(d);
    if (!cles.has(contenu)) cles.set(contenu, hasard());
    envoi = true;
    $("proposer").inert = true;
    $("envoyer").textContent = "Envoi…";
    const r = await appeler("/api/phrase", { ...d, cle: cles.get(contenu) });
    envoi = false;
    $("proposer").inert = false;
    $("envoyer").textContent = "Envoyer ma proposition";
    if (!r.ok) {
      $("envoyer").focus();
      return dire(REFUS[r.raison] || "L'envoi a échoué. Votre texte est toujours là : réessayez dans un moment.");
    }
    cles = new Map();
    for (const id of ["texte", "situation"]) $(id).value = "";
    ressenti.checked = false;
    $("etat").textContent = "Proposition n° " + r.numero + " envoyée. Merci ! " + (r.statut === "quarantaine"
      ? "Elle a été mise à part : une personne la relira." : "Elle est en modération.");
    $("etat").focus();
    rafraichir();
  });

  $("copier").addEventListener("click", async () => {
    try {
      await navigator.clipboard.writeText($("lien").value);
      $("copie").textContent = "Lien copié.";
    } catch (_) {
      $("lien").select();
      $("copie").textContent = "Copiez le lien sélectionné.";
    }
  });
  $("oublier").addEventListener("click", () => {
    const b = $("oublier");
    if (!b.dataset.sur) {
      b.dataset.sur = "1";
      b.textContent = "Oublier pour de bon ?";
      $("copie").textContent = "Sans le lien secret, vous ne pourrez plus retrouver ni supprimer ces propositions.";
      return;
    }
    delete b.dataset.sur;
    b.textContent = "Oublier sur cet appareil";
    $("copie").textContent = "";
    moi = "";
    autres = [];
    ranger();
    rafraichir();
    $("etat").textContent = "Suivi oublié sur cet appareil. Les propositions, elles, sont toujours en relecture.";
    $("etat").focus();
  });

  global.addEventListener("hashchange", () => { if (lireLien()) rafraichir(); });
  // Un oubli dans un onglet vaut pour les autres.
  global.addEventListener("storage", (e) => {
    if (e.key !== RANGEMENT && e.key !== null) return;
    if (!e.newValue) { moi = ""; autres = []; } else relire();
    rafraichir();
  });
  relire();
  lireLien();
  rafraichir();
  appeler("/api/phrases").then((r) => {
    if (!r.ok || !Array.isArray(r.phrases) || !r.phrases.length) return;
    $("liste-publiees").replaceChildren(...r.phrases.map((p) => {
      const li = creer("li");
      li.append(creer("p", "propos", p.texte), creer("p", "note", (RESSENTIS[p.ressenti] || "") + (p.pseudonyme ? " · proposée par " + p.pseudonyme : "")));
      return li;
    }));
    $("publiees").hidden = false;
  });
})(window);
