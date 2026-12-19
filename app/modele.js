// MotMiroir : inférence locale du modèle léger, sans dépendance ni réseau.
// Reproduit exactement entrainement/pretraitement.py et entrainement/inference.py ;
// app/parite.html le vérifie sur des phrases fictives.
(function (global) {
  "use strict";

  const PRETRAITEMENT_VERSION = 1;
  const BLANCS = "\t\n\v\f\r \u00a0\u1680\u2000\u2001\u2002\u2003\u2004\u2005\u2006" +
    "\u2007\u2008\u2009\u200a\u2028\u2029\u202f\u205f\u3000\ufeff";
  const CLASSE = "[\\t\\n\\v\\f\\r \\u00a0\\u1680\\u2000-\\u200a\\u2028\\u2029\\u202f\\u205f\\u3000\\ufeff]";
  const RE_ESPACES = new RegExp(CLASSE + "+", "g");
  const REMPLACEMENTS = [
    ["\u2019", "'"], ["\u2018", "'"], ["\u02bc", "'"], ["`", "'"],
    ["\u00ab", '"'], ["\u00bb", '"'], ["\u201c", '"'], ["\u201d", '"'],
    ["\u00a0", " "], ["\u202f", " "], ["\u2009", " "], ["\u2026", "..."],
  ];
  const RE_MOT = /[a-z0-9]+'?/g;
  const RE_MAJ = /^[A-ZÀ-ÖØ-Þ]{2,}$/;
  const RE_LETTRES = /[A-Za-zÀ-ÖØ-öø-ÿ]+/g;
  const RE_ETIRE = /([a-vx-zß-öø-ÿ])\1\1/;
  const RE_LETTRE_OU_CHIFFRE = /[0-9A-Za-zÀ-ÖØ-öø-ÿ]/;
  const MOTS_COURTS = new Set((
    "a ai as ca ce et il je la le les lui ma mais mal me mes moi mon ne ni non nous on ou oui pas " +
    "plus que qui rien sa se ses si son ta te tes toi ton tous tout tu un une va vais vas vous fin " +
    "faux vrai stop ici bien trop deux elle eux dit fait meme jamais").split(" "));
  const TRAITS_H1 = ["t:!!", "t:?!", "t:??", "t:etire", "t:maj"];
  const RE_FIN = new RegExp("(?<=[.!?…])" + CLASSE + "+(?=[A-ZÀ-ÖØ-Þ\"«])");
  const RE_ABREV = new RegExp("(?:^|" + CLASSE + ")(?:M|Mme|Mlle|Dr|Pr|St|[A-Z])\\.$");
  const RE_CRITERE = /^[A-H][0-9]$/;
  const RE_ATOUT = /^P[0-9]$/;

  // Score : docs/score.md, copie de outils/score.py.
  const NIVEAU = { 1: 0.35, 2: 0.65, 3: 1.0 };
  const SEUIL = 0.15, MOYEN = 0.35, SOUTENU = 0.60;
  const ATOUT_PAR_NIVEAU = 0.06, ATOUTS_MAX = 0.30;
  const GROUPES = {
    "1.0": "A2", "0.9": "A1 A3 D1", "0.8": "A5 D2",
    "0.7": "A4 B2 C3 C4 E1 F1", "0.6": "B3 C1 C2 D3 E2 F2 F3 F4",
    "0.5": "B4 C5 D4 H1 H2 G1 G2", "0.4": "B1 D5 E3", "0.3": "B5",
  };
  const POIDS = {};
  for (const [w, codes] of Object.entries(GROUPES)) {
    for (const c of codes.split(" ")) POIDS[c] = parseFloat(w);
  }
  POIDS.G3 = 0.6;

  function strip(texte) {
    let debut = 0, fin = texte.length;
    while (debut < fin && BLANCS.includes(texte[debut])) debut++;
    while (fin > debut && BLANCS.includes(texte[fin - 1])) fin--;
    return texte.slice(debut, fin);
  }

  function nettoyer(texte) {
    let t = texte.normalize("NFC");
    for (const [a, b] of REMPLACEMENTS) t = t.split(a).join(b);
    t = t.replace(RE_ESPACES, " ");
    while (t.startsWith(" ")) t = t.slice(1);
    while (t.endsWith(" ")) t = t.slice(0, -1);
    return t;
  }

  function plier(texte) {
    return texte.toLowerCase().normalize("NFD").replace(/\p{Mn}/gu, "");
  }

  function mots(texte) {
    return plier(nettoyer(texte)).split("'").join("' ").match(RE_MOT) || [];
  }

  function crie(texte) {
    const bouts = texte.match(RE_LETTRES) || [];
    const enMaj = bouts.map((b) => RE_MAJ.test(b));
    for (let i = 0; i < bouts.length; i++) {
      if (enMaj[i] && (bouts[i].length >= 5 || MOTS_COURTS.has(plier(bouts[i])))) return true;
    }
    for (let i = 0; i + 1 < bouts.length; i++) {
      if (enMaj[i] && enMaj[i + 1]) return true;
    }
    return false;
  }

  function traits(texte, registre) {
    const propre = nettoyer(texte);
    const m = mots(propre);
    const t = new Set(["r:" + registre]);
    for (const x of m) t.add("m:" + x);
    for (let i = 0; i + 1 < m.length; i++) t.add("b:" + m[i] + "_" + m[i + 1]);
    for (let x of m) {
      x = x.replace(/'+$/, "");
      const bord = "<" + x + ">";
      for (let i = 0; i + 3 <= bord.length; i++) t.add("c:" + bord.slice(i, i + 3));
    }
    if (crie(propre)) t.add("t:maj");
    if (propre.includes("!!")) t.add("t:!!");
    if (propre.includes("??")) t.add("t:??");
    if (propre.includes("?")) t.add("t:?");
    if (propre.includes("...")) t.add("t:...");
    if (propre.includes("?!") || propre.includes("!?")) t.add("t:?!");
    if (RE_ETIRE.test(propre)) t.add("t:etire");
    if (propre.includes('"')) t.add("t:guil");
    return Array.from(t).sort((a, b) => (a < b ? -1 : a > b ? 1 : 0));
  }

  function decouper(texte) {
    const phrases = [];
    for (const ligne of texte.split("\n")) {
      const morceaux = [];
      for (const m of strip(ligne).split(RE_FIN)) {
        if (morceaux.length && RE_ABREV.test(morceaux[morceaux.length - 1])) {
          morceaux[morceaux.length - 1] += " " + m;
        } else {
          morceaux.push(m);
        }
      }
      for (const m of morceaux) if (strip(m)) phrases.push(m);
    }
    return phrases;
  }

  const caches = new WeakMap();

  function inverse(modele) {
    let inv = caches.get(modele.tetes);
    if (!inv) {
      inv = new Map();
      for (const [nom, tete] of Object.entries(modele.tetes)) {
        for (const [i, w] of tete.poids) {
          if (!inv.has(i)) inv.set(i, []);
          inv.get(i).push([nom, w]);
        }
      }
      caches.set(modele.tetes, inv);
    }
    return inv;
  }

  function sigmoide(z) {
    return z >= 0 ? 1 / (1 + Math.exp(-z)) : Math.exp(z) / (1 + Math.exp(z));
  }

  function probabilites(modele, texte, registre) {
    const index = modele.traits;
    const actifs = new Set();
    for (const t of traits(texte, registre)) {
      if (Object.prototype.hasOwnProperty.call(index, t)) actifs.add(index[t]);
    }
    const z = {};
    for (const [nom, tete] of Object.entries(modele.tetes)) z[nom] = tete.biais;
    const inv = inverse(modele);
    for (const i of Array.from(actifs).sort((a, b) => a - b)) {
      for (const [nom, w] of inv.get(i) || []) z[nom] += w;
    }
    const p = {};
    for (const [nom, v] of Object.entries(z)) p[nom] = sigmoide(v);
    return p;
  }

  function score(criteres, atouts, familleG) {
    const retenus = Object.entries(criteres).filter(([c]) => (c[0] === "G") === !!familleG);
    if (!retenus.length) return 0.0;
    let produit = 1;
    for (const [c, g] of retenus) produit *= 1 - POIDS[c] * NIVEAU[g];
    let s = 1 - produit;
    let somme = 0;
    for (const v of Object.values(atouts || {})) somme += v;
    s *= 1 - Math.min(ATOUTS_MAX, ATOUT_PAR_NIVEAU * somme);
    return Math.max(s, SEUIL);
  }

  function teinte(s) {
    if (s < SEUIL) return "aucune";
    return s < MOYEN ? "clair" : s < SOUTENU ? "moyen" : "soutenu";
  }

  function analyser(modele, texte, registre) {
    if (!RE_LETTRE_OU_CHIFFRE.test(texte)) {
      return { criteres: {}, atouts: {}, familles: [], score: 0.0, teinte: "aucune", rouge: 0.0 };
    }
    const p = probabilites(modele, texte, registre);
    const ensemble = new Set(Object.keys(p).filter((n) => p[n] >= modele.tetes[n].seuil));
    // H1 précise une phrase déjà jugée problématique (voir inference.py).
    const signale = ensemble.has("rouge") ||
      Array.from(ensemble).some((c) => RE_CRITERE.test(c) && "ABCDEF".includes(c[0]));
    if (signale && traits(texte, registre).some((x) => TRAITS_H1.includes(x))) {
      ensemble.add("H1");
      ensemble.add("fam:H");
    }
    const retenu = Array.from(ensemble).sort((a, b) => (a < b ? -1 : a > b ? 1 : 0));
    const gravites = Object.assign({ H1: 2 }, modele.gravites);
    const criteres = {}, atouts = {};
    for (const c of retenu) {
      if (RE_CRITERE.test(c)) criteres[c] = gravites[c];
      else if (RE_ATOUT.test(c)) atouts[c] = gravites[c];
    }
    const familles = retenu.filter((n) => n.startsWith("fam:")).map((n) => n.slice(4)).sort();
    let s = score(criteres, atouts);
    if (s < SEUIL && retenu.includes("rouge")) s = SEUIL;
    return { criteres, atouts, familles, score: s, teinte: teinte(s), rouge: p.rouge || 0.0 };
  }

  global.MotMiroir = {
    PRETRAITEMENT_VERSION, nettoyer, mots, traits, decouper, probabilites, score, teinte, analyser,
  };
})(typeof window !== "undefined" ? window : globalThis);
