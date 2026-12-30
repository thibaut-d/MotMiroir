// Zone de saisie colorée : le textarea garde le texte, un calque placé dessous porte les couleurs.
(function (global) {
  "use strict";
  const BLANC = /\s/;
  const RE_FINIE = /[.!?…]["'»”’)\]]*$|[.!?…]\s*»$/;

  // Indice de fin de `phrase` dans `texte` à partir de `debut`. Le découpage peut avoir
  // remplacé une suite de blancs par une seule espace (« M.  Dupont »).
  function fin(texte, debut, phrase) {
    let i = debut;
    for (let j = 0; j < phrase.length;) {
      if (i >= texte.length) return -1;
      if (texte[i] === phrase[j] || (phrase[j] === " " && BLANC.test(texte[i]))) { i++; j++; }
      else if (BLANC.test(texte[i])) i++;
      else return -1;
    }
    return i;
  }

  // Phrases du modèle, avec leur place dans le texte saisi.
  function segments(texte) {
    const suite = [];
    let place = 0;
    for (const phrase of global.MotMiroir.decouper(texte)) {
      while (place < texte.length && BLANC.test(texte[place]) && !BLANC.test(phrase[0])) place++;
      const f = fin(texte, place, phrase);
      if (f < 0) break;
      suite.push({ texte: phrase, debut: place, fin: f });
      place = f;
    }
    suite.forEach((s, i) => {
      const apres = texte.slice(s.fin, i + 1 < suite.length ? suite[i + 1].debut : texte.length);
      s.finie = RE_FINIE.test(s.texte) || apres.includes("\n");
    });
    return suite;
  }

  // options : pause (ms), analyser(texte) → {teinte, g}, surChangement({texte, phrases, analyses}), surChoix(i),
  // marque(phrase) → classe à ajouter, facultatif
  function creer(zone, calque, options) {
    let cache = new Map(), phrases = [], analyses = 0, choisie = -1, minuterie = null;

    // Une phrase attend la pause si le curseur est dedans, ou à sa fin sans ponctuation.
    function enCours(s, curseur) {
      return curseur > s.debut && (curseur < s.fin || (curseur === s.fin && !s.finie));
    }

    function relire(pause) {
      const curseur = zone.selectionStart;
      phrases = segments(zone.value);
      const suivant = new Map();
      for (const s of phrases) {
        let a = cache.get(s.texte) || suivant.get(s.texte);
        if (!a && (pause || !enCours(s, curseur))) {
          a = options.analyser(s.texte);
          analyses++;
        }
        s.analyse = a || null;
        if (a) suivant.set(s.texte, a);
      }
      cache = suivant;
      if (choisie >= phrases.length) choisie = -1;
      peindre();
      options.surChangement({ texte: zone.value, phrases, analyses });
    }

    function peindre() {
      const morceaux = document.createDocumentFragment(), texte = zone.value;
      let place = 0;
      phrases.forEach((s, i) => {
        morceaux.append(texte.slice(place, s.debut));
        const span = document.createElement("span");
        const a = s.analyse;
        span.className = "phrase" + (a && a.teinte !== "aucune" ? " t-" + a.teinte : "") + (a && a.g ? " g" : "") +
          (options.marque && options.marque(s) ? " " + options.marque(s) : "") + (i === choisie ? " choisie" : "");
        span.textContent = texte.slice(s.debut, s.fin);
        morceaux.append(span);
        place = s.fin;
      });
      morceaux.append(texte.slice(place) + "\u200b"); // garde la hauteur d'une dernière ligne vide
      calque.replaceChildren(morceaux);
    }

    function planifier() {
      clearTimeout(minuterie);
      minuterie = setTimeout(() => relire(true), options.pause);
    }

    zone.addEventListener("input", () => { relire(false); planifier(); });
    zone.addEventListener("click", () => {
      const c = zone.selectionStart, i = phrases.findIndex((s) => c >= s.debut && c <= s.fin);
      if (i >= 0 && options.surChoix) options.surChoix(i);
    });

    return {
      choisir(i) { choisie = i; peindre(); },
      terminer() { clearTimeout(minuterie); relire(true); }, // analyse aussi la phrase en cours
      // Les phrases déjà lues sont jugées de nouveau : une note plus sûre vient d'arriver.
      reanalyser() {
        for (const s of phrases) if (s.analyse) cache.set(s.texte, s.analyse = options.analyser(s.texte));
        peindre();
        options.surChangement({ texte: zone.value, phrases, analyses });
      },
      // Tout est à relire : registre changé, ou nouveau texte si `texte` est donné.
      reinitialiser(texte) {
        clearTimeout(minuterie);
        if (texte !== undefined) { zone.value = texte; choisie = -1; }
        cache = new Map();
        relire(true);
      },
    };
  }

  global.MotMiroirEditeur = { segments, creer };
})(window);
