// Le mini-cours : chaque étape montre le vrai calcul du petit modèle sur la phrase choisie, puis la correction du modèle de langue.
(function (global) {
  "use strict";
  const $ = (id) => document.getElementById(id);
  const M = global.MOTMIROIR_MODELE, MM = global.MotMiroir, G = global.MOTMIROIR_GRILLE, P = global.MotMiroirPage, L = global.MotMiroirLangue;
  if (!M || !MM || !P) return;
  const creer = P.creer;
  const PHRASES = ["Tu arrives toujours en retard aux réunions.", "Le bus arrive toujours en retard.", "Tu es un sorcier du clavier.", "Tu es ma boussole quand je me perds."];
  const PAUSE = 400; // ms sans frappe avant de demander la relecture
  const BARRES = 7;
  const SIGNES = { "t:maj": "capitales", "t:etire": "lettres étirées", "t:guil": "guillemets" };

  const signe = (n) => (n < 0 ? "−" : "+") + Math.abs(n).toLocaleString("fr-FR", { minimumFractionDigits: 2, maximumFractionDigits: 2 });
  const lisible = (mot) => mot.replace("<prenom>", "prénom").replace(/^<(\w+)>$/, "$1");

  function nommer(trait) {
    const genre = trait[0], reste = trait.slice(2);
    if (genre === "m") return "« " + lisible(reste) + " »";
    if (genre === "s") return "radical « " + lisible(reste) + " »";
    if (genre === "p") return "radicaux « " + reste.split("_").map(lisible).join(" ") + " »";
    if (genre === "w") return "« " + reste.split("_").map(lisible).join(" ") + " »";
    if (genre === "r") return "destinataire";
    return SIGNES[trait] || (genre === "e" ? "émoji" : "signe " + reste);
  }

  // Un mot et son radical forment une barre ; une paire ou une suite de trois mots en forme une autre.
  function regrouper(indices, mots) {
    const groupes = new Map(), radicaux = mots.map(MM.radical);
    for (const [trait, w] of indices) {
      let nom = nommer(trait);
      if (trait[0] === "s") nom = nommer("m:" + mots[radicaux.indexOf(trait.slice(2))]);
      if (trait[0] === "p") {
        const i = radicaux.findIndex((r, k) => r + "_" + radicaux[k + 1] === trait.slice(2));
        nom = nommer("w:" + mots[i] + "_" + mots[i + 1]);
      }
      groupes.set(nom, (groupes.get(nom) || 0) + w);
    }
    const tri = Array.from(groupes).sort((a, b) => Math.abs(b[1]) - Math.abs(a[1]));
    const reste = tri.slice(BARRES).reduce((s, [, w]) => s + w, 0);
    return tri.length > BARRES ? [...tri.slice(0, BARRES), ["les autres", reste]] : tri;
  }

  function barre([nom, w], maximum) {
    const ligne = creer("div", "barre-poids"), piste = creer("span", "piste"), trait = creer("i", w < 0 ? "moins" : "plus");
    trait.style.width = (50 * Math.abs(w)) / maximum + "%";
    piste.setAttribute("aria-hidden", "true");
    piste.append(trait);
    ligne.append(creer("span", "", nom), piste, creer("span", "valeur", signe(w)));
    return ligne;
  }

  function placerSeuil(id, seuil) {
    $(id).textContent = "seuil : " + (Math.round(seuil * 1000) / 10).toLocaleString("fr-FR") + " %";
    $(id).style.left = seuil * 100 + "%";
  }
  placerSeuil("cours-seuil", MM.seuilDe(M.tetes.rouge, "non_precise"));

  function conclure(a) {
    const noms = [...Object.keys(a.criteres).map((x) => G.criteres[x].libelle),
      ...a.familles.filter((f) => !Object.keys(a.criteres).some((x) => x[0] === f)).map((f) => G.familles[f].libelle)];
    return a.teinte === "aucune" && !noms.length ? "rien à signaler."
      : (noms.length ? noms.join(", ").toLowerCase() : "à relire, sans raison précise") + ".";
  }

  // La relecture : seulement quand cette page est ouverte, et après une pause dans la frappe.
  let courante = "", attente = 0;
  function relire() {
    const phrase = MM.sansCitations(courante), mode = L ? L.mode().langue : null;
    if ($("v-comprendre").hidden || !MM.mots(phrase).length) return;
    const langue = mode ? L.notes(phrase, "non_precise") : undefined;
    $("cours-relu").hidden = !langue;
    if (!langue) {
      $("cours-langue").textContent = !mode ? "Étape sautée : vous avez choisi le modèle rapide seul dans les préférences."
        : L.etat() === "absent" ? "Le modèle de langue n'a pas pu se charger : le petit modèle décide seul."
        : L.etat() === "attente" ? "Le modèle de langue se charge…" : "Le modèle de langue relit la phrase…";
      return;
    }
    const sac = MM.contributions(M, phrase, "non_precise", "rouge").somme, lui = langue.notes.rouge;
    const p = MM.probabilites(M, phrase, "non_precise", langue).rouge, pour = Math.round(p * 100);
    $("cours-langue").textContent = langue.seule ? "Vous avez choisi le modèle de langue seul : total " + signe(lui) + ", soit " + pour + "\u00a0%."
      : "Modèle de langue " + signe(lui) + ", moitié du petit modèle " + signe(langue.part * sac) + ", total " + signe(lui + langue.part * sac) + " : soit " + pour + "\u00a0%.";
    $("cours-jauge-2").value = pour;
    placerSeuil("cours-seuil-2", langue.seuil_non_precise);
    $("cours-final").textContent = "Affiché au final : " + conclure(MM.analyser(M, courante, "non_precise", langue));
  }

  function rendre(texte) {
    const phrase = MM.sansCitations(texte), mots = MM.mots(phrase), vide = !mots.length;
    $("cours-vide").hidden = !vide;
    $("cours").hidden = vide;
    for (const b of $("cours-choix").children) b.setAttribute("aria-pressed", String(b.textContent === texte));
    courante = texte;
    clearTimeout(attente);
    if (vide) return;
    $("cours-relu").hidden = true;
    $("cours-langue").textContent = "";
    attente = setTimeout(relire, PAUSE);
    const c = MM.contributions(M, phrase, "non_precise", "rouge"), a = MM.analyser(M, texte, "non_precise");
    $("cours-mots").replaceChildren(...mots.flatMap((m) => [creer("span", "", lisible(m)), " "]));
    const n = c.indices.length;
    $("cours-compte").textContent = (n > 1 ? n + " indices connus" : n + " indice connu") + " du modèle dans cette phrase"
      + (c.inconnus ? ", et " + c.inconnus + " qu'il ne connaît pas." : ".");
    const groupes = regrouper(c.indices, mots), maximum = Math.max(0.01, ...groupes.map(([, w]) => Math.abs(w)));
    $("cours-poids").replaceChildren(...groupes.map((g) => barre(g, maximum)));
    $("cours-table").replaceChildren(...c.indices.slice().sort((x, y) => Math.abs(y[1]) - Math.abs(x[1])).map(([t, w]) => {
      const tr = creer("tr");
      tr.append(creer("td", "", nommer(t)), creer("td", "nombre", signe(w)));
      return tr;
    }));
    const pour = Math.round(c.p * 100);
    $("cours-somme").textContent = "Départ " + signe(c.depart) + ", indices " + signe(c.somme - c.depart) + ", total " + signe(c.somme)
      + " : soit " + pour + "\u00a0%.";
    $("cours-jauge").value = pour;
    $("cours-verdict").textContent = "Avis du petit modèle : " + conclure(a);
  }

  for (const t of PHRASES) {
    const b = creer("button", "", t);
    b.type = "button";
    b.addEventListener("click", () => { $("cours-phrase").value = ""; rendre(t); });
    $("cours-choix").append(b);
  }
  $("cours-phrase").addEventListener("input", () => rendre($("cours-phrase").value.trim() || PHRASES[0]));
  rendre(PHRASES[0]);
  new MutationObserver(relire).observe($("v-comprendre"), { attributes: true, attributeFilter: ["hidden"] });
  if (L) L.surChangement(relire);
})(window);
