// Le mini-cours : chaque étape montre le vrai calcul du petit modèle sur la phrase choisie.
(function (global) {
  "use strict";
  const $ = (id) => document.getElementById(id);
  const M = global.MOTMIROIR_MODELE, MM = global.MotMiroir, G = global.MOTMIROIR_GRILLE, P = global.MotMiroirPage;
  if (!M || !MM || !P) return;
  const creer = P.creer;
  const PHRASES = ["Tu arrives toujours en retard aux réunions.", "Le bus arrive toujours en retard.", "Tu es un sorcier du clavier."];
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

  const seuil = Math.round(MM.seuilDe(M.tetes.rouge, "non_precise") * 1000) / 10;
  $("cours-seuil").textContent = "seuil : " + seuil.toLocaleString("fr-FR") + " %";

  function rendre(texte) {
    const phrase = MM.sansCitations(texte), mots = MM.mots(phrase), vide = !mots.length;
    $("cours-vide").hidden = !vide;
    $("cours").hidden = vide;
    for (const b of $("cours-choix").children) b.setAttribute("aria-pressed", String(b.textContent === texte));
    if (vide) return;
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
      + " : soit " + pour + " %.";
    $("cours-jauge").value = pour;
    const noms = [...Object.keys(a.criteres).map((x) => G.criteres[x].libelle),
      ...a.familles.filter((f) => !Object.keys(a.criteres).some((x) => x[0] === f)).map((f) => G.familles[f].libelle)];
    $("cours-verdict").textContent = a.teinte === "aucune" && !noms.length ? "Ici : rien à signaler."
      : "Ici : " + (noms.length ? noms.join(", ").toLowerCase() : "à relire, sans raison précise") + ".";
  }

  for (const t of PHRASES) {
    const b = creer("button", "", t);
    b.type = "button";
    b.addEventListener("click", () => { $("cours-phrase").value = ""; rendre(t); });
    $("cours-choix").append(b);
  }
  $("cours-phrase").addEventListener("input", () => rendre($("cours-phrase").value.trim() || PHRASES[0]));
  rendre(PHRASES[0]);
})(window);
