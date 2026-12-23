// Relire la base : une phrase à la fois, dans son message, et un avis envoyé au service.
(function (global) {
  "use strict";
  const $ = (id) => document.getElementById(id);
  const G = global.MOTMIROIR_GRILLE, BASE = global.MOTMIROIR_BASE;
  const NIVEAUX = ["absent", "léger", "net", "fort"];
  const REGISTRES = { proche: "à un proche", professionnel: "au travail", formel: "message formel", non_precise: "" };
  const ATOUTS = { P1: "Fait observable", P2: "Ressenti dit comme sien", P3: "Ce qui compte pour soi", P4: "Demande claire et ouverte",
    P5: "Point de vue de l'autre reconnu", P6: "Sa part reconnue", P7: "Reconnaissance, gratitude" };
  const REFUS = {
    cadence: "Vous avez envoyé beaucoup d'avis. Réessayez dans dix minutes.",
    version: "La base a changé depuis l'ouverture de la page. Rechargez-la avant d'envoyer.",
    proposition: "Cet avis n'a pas pu être lu. Vérifiez votre remarque, puis réessayez.",
  };

  function creer(balise, classe, texte) {
    const e = document.createElement(balise);
    if (classe) e.className = classe;
    if (texte !== undefined) e.textContent = texte;
    return e;
  }

  const phrases = [];
  BASE.messages.forEach((m) => m.phrases.forEach((p, i) => phrases.push({ ...p, cle: m.id + "-" + (i + 1), message: m })));
  const parCle = new Map(phrases.map((p) => [p.cle, p]));
  // Un ordre différent à chaque visite : sinon, tout le monde relirait les mêmes premières phrases.
  for (let i = phrases.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1));
    [phrases[i], phrases[j]] = [phrases[j], phrases[i]];
  }

  const brouillons = new Map(), faites = new Map();
  let liste = [], courante = null, envoi = false, dernier = 0;

  const brouillon = (p) => {
    if (!brouillons.has(p.cle)) {
      brouillons.set(p.cle, { avis: "", notes: { ...p.criteres, ...p.atouts }, remarque: "", cles: new Map() });
    }
    return brouillons.get(p.cle);
  };
  const nom = (code) => (G.criteres[code] ? G.criteres[code].libelle : ATOUTS[code]);

  function lien(code) {
    const a = creer("a", "", nom(code));
    a.href = "regles.html#" + code;
    a.target = "_blank";
    a.rel = "noopener";
    return a;
  }

  function listeNotes(notes) {
    const codes = Object.keys(notes);
    if (!codes.length) return creer("p", "", "Rien à signaler.");
    const ul = creer("ul", "notes");
    for (const c of codes) {
      const li = creer("li");
      li.append(creer("b", c[0] === "P" ? "atout" : ["", "t-clair", "t-moyen", "t-soutenu"][notes[c]], NIVEAUX[notes[c]]), lien(c));
      ul.append(li);
    }
    return ul;
  }

  function rendreActuel() {
    const bloc = $("actuel"), p = courante;
    bloc.replaceChildren(creer("h3", "", "Classement actuel"), listeNotes({ ...p.criteres, ...p.atouts }));
    if (p.ecart) {
      bloc.append(creer("p", "note", p.ecart === "codes" ? "Les deux IA n'ont pas donné la même réponse. On n'a gardé que leurs points communs."
        : "Les deux IA n'ont pas choisi la même gravité. On a gardé la plus basse."));
    }
    for (const r of p.relectures || []) {
      const x = creer("div", "relecture");
      x.append(creer("strong", "", "Relecture retenue" + (r.pseudonyme ? ", par " + r.pseudonyme : "")));
      if (r.avis === "autre") x.append(listeNotes({ ...r.apres.criteres, ...r.apres.atouts }));
      if (r.remarque) x.append(creer("p", "", r.remarque));
      bloc.append(x);
    }
  }

  function rendreClassement() {
    const bloc = $("classement"), b = brouillon(courante);
    bloc.replaceChildren(creer("p", "note", "Réglez ce qui doit changer. Le reste garde le classement actuel."));
    const groupes = Object.entries(G.familles).map(([f, v]) => [v.libelle, Object.keys(G.criteres).filter((c) => c[0] === f)]);
    groupes.push(["Atouts", Object.keys(ATOUTS)]);
    for (const [titre, codes] of groupes) {
      const pli = creer("details", "groupe"), resume = creer("summary", "", titre), compte = creer("span", "note");
      const compter = () => {
        const n = codes.filter((c) => b.notes[c]).length;
        compte.textContent = n ? (n > 1 ? n + " choisis" : "1 choisi") : "";
      };
      resume.append(compte);
      pli.append(resume);
      pli.open = codes.some((c) => b.notes[c]);
      for (const c of codes) {
        const ligne = creer("div", "ligne"), choix = creer("select"), id = "n-" + c;
        const label = creer("label", "", nom(c)), aide = creer("a", "aide", "?");
        label.htmlFor = choix.id = id;
        aide.href = "regles.html#" + c;
        aide.target = "_blank";
        aide.rel = "noopener";
        aide.setAttribute("aria-label", "Règle : " + nom(c));
        NIVEAUX.forEach((n, i) => { const o = creer("option", "", n); o.value = i; choix.append(o); });
        choix.value = String(b.notes[c] || 0);
        choix.addEventListener("change", () => {
          if (choix.value === "0") delete b.notes[c]; else b.notes[c] = Number(choix.value);
          compter();
        });
        ligne.append(label, aide, choix);
        pli.append(ligne);
      }
      compter();
      bloc.append(pli);
    }
  }

  function rendreAvis() {
    const b = brouillon(courante);
    for (const r of document.querySelectorAll("[name=avis]")) r.checked = r.value === b.avis;
    $("suite").hidden = !b.avis;
    $("classement").hidden = b.avis !== "autre";
    $("remarque").value = b.remarque;
    $("remarque-aide").textContent = b.avis === "remarque" ? "" : "(facultative)";
  }

  function dire(texte) {
    $("erreur").textContent = texte;
    $("erreur").hidden = !texte;
  }

  function montrer(p, deplacer) {
    courante = p;
    dire("");
    $("phrase").hidden = !p;
    if (!p) {
      const passees = liste.filter((x) => !faites.has(x.cle)).length;
      $("etat").textContent = passees ? "Fin de la liste. " + (passees > 1 ? passees + " phrases passées." : "1 phrase passée.")
        : "Vous avez tout relu dans cette liste. Merci ! Choisissez-en une autre.";
      $("revoir").hidden = !passees;
      (passees ? $("revoir") : $("filtre")).focus();
      return;
    }
    $("revoir").hidden = true;
    $("avis").hidden = faites.has(p.cle);
    $("envoye").hidden = !faites.has(p.cle);
    $("envoye").textContent = faites.has(p.cle) ? "Avis n° " + faites.get(p.cle) + " envoyé. Gardez ce numéro si vous voulez le faire supprimer." : "";
    const m = p.message;
    $("situation").textContent = [m.situation, REGISTRES[m.registre] && "(" + REGISTRES[m.registre] + ")"].filter(Boolean).join(" ");
    $("bulle").replaceChildren();
    m.phrases.forEach((x, i) => {
      const autre = parCle.get(m.id + "-" + (i + 1)), b = creer("button", "", x.texte);
      b.type = "button";
      b.setAttribute("aria-pressed", String(autre === p));
      b.addEventListener("click", () => {
        montrer(autre);
        $("bulle").children[i].focus();
      });
      $("bulle").append(b, " ");
    });
    rendreActuel();
    rendreClassement();
    rendreAvis();
    const rang = liste.indexOf(p);
    $("precedente").disabled = rang === 0;
    $("suivante").textContent = faites.has(p.cle) ? "Suivante" : "Passer";
    const n = faites.size;
    $("etat").textContent = n ? (n > 1 ? n + " avis envoyés. Merci !" : "1 avis envoyé. Merci !") + " Dernier numéro : " + dernier + "." : "";
    history.replaceState(null, "", "#" + p.cle);
    if (deplacer) {
      $("titre-phrase").focus({ preventScroll: true });
      $("phrase").scrollIntoView({ block: "start" });
    }
  }

  function filtrer() {
    const f = $("filtre").value;
    liste = phrases.filter((p) => !faites.has(p.cle) && (f === "toutes" || (f === "divergent" && p.ecart)
      || (f === "rien" && !Object.keys(p.criteres).length) || Object.keys(p.criteres).some((c) => c[0] === f)));
  }

  // Pendant l'envoi, rien ne bouge : une phrase quittée ou un texte repris ne saurait plus s'il est parti.
  function bloquer(oui) {
    envoi = oui;
    $("phrase").inert = oui;
    $("filtre").disabled = oui;
    $("envoyer").textContent = oui ? "Envoi…" : "Envoyer mon avis";
    if (oui) $("etat").textContent = "Envoi en cours…";
  }

  function avancer(pas) {
    // Une phrase choisie dans la bulle n'est pas toujours dans la liste : on repart alors de la dernière vue.
    const rang = liste.indexOf(courante);
    position = rang >= 0 ? rang + pas : pas > 0 ? position : position - 1;
    if (pas > 0) while (liste[position] && faites.has(liste[position].cle)) position++;
    position = Math.max(0, Math.min(position, liste.length));
    montrer(liste[position] || null, true);
  }
  let position = 0;

  function cle(b, contenu) {
    // La même clé pour le même contenu : renvoyer après une panne ne crée pas de doublon.
    if (!b.cles.has(contenu)) {
      b.cles.set(contenu, Array.from(crypto.getRandomValues(new Uint8Array(16)), (x) => x.toString(16).padStart(2, "0")).join(""));
    }
    return b.cles.get(contenu);
  }

  function corps(p, b) {
    const notes = (atout) => Object.fromEntries(Object.entries(b.avis === "autre" ? b.notes : {}).filter(([c]) => (c[0] === "P") === atout));
    const d = { version: BASE.version, phrase: p.cle, avis: b.avis, criteres: notes(false), atouts: notes(true),
      remarque: b.remarque.trim(), pseudonyme: $("pseudonyme").value.trim(), site: $("site").value };
    return { ...d, cle: cle(b, JSON.stringify(d)) };
  }

  const triees = (o) => JSON.stringify(Object.entries(o).sort());

  async function envoyer(e) {
    e.preventDefault();
    const p = courante, b = brouillon(p);
    if (envoi) return;
    if (b.avis === "autre" && triees(b.notes) === triees({ ...p.criteres, ...p.atouts })) {
      return dire("Ce classement est le même que l'actuel. Changez un critère ou choisissez « D'accord ».");
    }
    if (b.avis === "remarque" && !b.remarque.trim()) return dire("Écrivez votre remarque avant d'envoyer.");
    dire("");
    bloquer(true);
    let raison = "", numero = 0;
    try {
      const r = await fetch("/api/proposition", {
        method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(corps(p, b)),
        signal: AbortSignal.timeout(20000),
      });
      const reponse = await r.json().catch(() => ({}));
      if (r.ok) numero = reponse.numero; else raison = reponse.raison || "panne";
    } catch (_) {
      raison = "panne";
    }
    bloquer(false);
    if (raison) {
      $("etat").textContent = "";
      $("envoyer").focus();
      dire(REFUS[raison] || "L'envoi a échoué. Votre avis est toujours là : réessayez dans un moment.");
      return;
    }
    faites.set(p.cle, dernier = numero);
    brouillons.delete(p.cle);
    avancer(1);
  }

  for (const [f, v] of Object.entries(G.familles)) {
    const o = creer("option", "", "famille « " + v.libelle + " »");
    o.value = f;
    $("filtre").append(o);
  }
  const recommencer = (deplacer) => { filtrer(); position = 0; montrer(liste[0] || null, deplacer); };
  $("filtre").addEventListener("change", () => recommencer(false));
  $("revoir").addEventListener("click", () => recommencer(true));
  for (const r of document.querySelectorAll("[name=avis]")) {
    r.addEventListener("change", () => { brouillon(courante).avis = r.value; dire(""); rendreAvis(); });
  }
  $("remarque").addEventListener("input", () => { brouillon(courante).remarque = $("remarque").value; });
  $("avis").addEventListener("submit", envoyer);
  $("suivante").addEventListener("click", () => avancer(1));
  $("precedente").addEventListener("click", () => avancer(-1));

  filtrer();
  montrer(parCle.get(location.hash.slice(1)) || liste[0]);
  global.addEventListener("hashchange", () => {
    const p = parCle.get(location.hash.slice(1));
    if (envoi) history.replaceState(null, "", "#" + courante.cle);
    else if (p && p !== courante) montrer(p);
  });
})(window);
