// MotMiroir : inférence locale du modèle léger, sans dépendance ni réseau.
// Reproduit exactement entrainement/pretraitement.py et entrainement/inference.py ;
// app/parite.html le vérifie sur des phrases fictives. Charger lexiques.js avant.
(function (global) {
  "use strict";

  const PRETRAITEMENT_VERSION = 2;
  const BLANCS = "\t\n\v\f\r \u00a0\u1680\u2000\u2001\u2002\u2003\u2004\u2005\u2006" +
    "\u2007\u2008\u2009\u200a\u2028\u2029\u202f\u205f\u3000\ufeff";
  const CLASSE = "[\\t\\n\\v\\f\\r \\u00a0\\u1680\\u2000-\\u200a\\u2028\\u2029\\u202f\\u205f\\u3000\\ufeff]";
  const RE_ESPACES = new RegExp(CLASSE + "+", "g");
  const REMPLACEMENTS = [
    ["\u2019", "'"], ["\u2018", "'"], ["\u02bc", "'"], ["`", "'"],
    ["\u00ab", '"'], ["\u00bb", '"'], ["\u201c", '"'], ["\u201d", '"'],
    ["\u00a0", " "], ["\u202f", " "], ["\u2009", " "], ["\u2026", "..."],
  ];
  const RE_MAJ = /^[A-ZÀ-ÖØ-Þ]{2,}$/;
  const RE_LETTRES = /[A-Za-zÀ-ÖØ-öø-ÿ]+/g;
  const RE_ETIRE = /([a-vx-zß-öø-ÿ])\1\1/;
  const RE_LETTRE_OU_CHIFFRE = /[0-9A-Za-zÀ-ÖØ-öø-ÿ]/;
  const RE_REPETEES = /([^wW])\1\1+/g;
  const RE_ROMAIN = /^m{0,3}(?:cm|cd|d?c{0,3})(?:xc|xl|l?x{0,3})(?:ix|iv|v?i{0,3})$/i;
  const RE_GENRE = /\u200d[\u2640\u2642]/g;

  // Lexiques en Map : « constructor » ou « toString » ne doivent rien trouver.
  const LEX = global.MOTMIROIR_LEXIQUES;
  const EMOJIS = new Map(Object.entries(LEX.emojis));
  const EMOTICONES = new Map(Object.entries(LEX.emoticones));
  const ARGOT = new Map(Object.entries(LEX.argot));
  const PRENOMS = new Set(LEX.prenoms);
  const RIRES = new Set(LEX.rires);
  const MOIS = "janvier|fevrier|mars|avril|mai|juin|juillet|aout|septembre|octobre|novembre|decembre";
  const NOMBRE = "(?:[0-9]{1,3}(?: [0-9]{3})+|[0-9]+)(?:[.,][0-9]+)?";

  function emoticone(forme) {
    const lettre = /[a-z]/, isole = /[a-z0-9(]/, fin = forme[forme.length - 1];
    const avant = lettre.test(forme[0]) ? "(?<![a-z0-9])" : "";
    const apres = isole.test(fin) ? "(?![a-z0-9])" : fin === "/" ? "(?!/)" : "";
    return avant + forme.replace(/[.*+?^${}()|[\]\\/]/g, "\\$&") + apres;
  }

  const RE_JETON = new RegExp(
    "(?<date>(?<![a-z0-9])(?:(?:0?[1-9]|[12][0-9]|3[01])/(?:0?[1-9]|1[0-2])/(?:[0-9]{4}|[0-9]{2})" +
    "|(?!10/10)(?:0?[1-9]|[12][0-9]|3[01])/(?:0[1-9]|1[0-2])" +
    "|[0-9]{1,2}(?:er)? (?:" + MOIS + ")(?: [0-9]{4})?)(?![a-z0-9]))" +
    "|(?<heure>(?<![a-z0-9])[0-9]{1,2}(?: ?h(?: ?[0-9]{2})?| heures?|:[0-9]{2})(?![a-z0-9]))" +
    "|(?<somme>(?<![a-z0-9])" + NOMBRE + " ?(?:€|euros?|eur)(?![a-z0-9]))" +
    "|(?<emoticone>" + Array.from(EMOTICONES.keys())
      .sort((a, b) => b.length - a.length || (a < b ? -1 : 1)).map(emoticone).join("|") + ")" +
    "|(?<emoji>[\\u2600-\\u27bf\\u{1f300}-\\u{1f3fa}\\u{1f400}-\\u{1faff}])" +
    "|(?<nombre>(?<![a-z0-9])" + NOMBRE + "(?![a-z0-9]))" +
    "|(?<mot>[a-z0-9]+'?)", "gu");
  const JETONS = ["date", "heure", "somme", "nombre"];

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

  function etire(texte) {
    return (texte.match(RE_LETTRES) || []).some((m) => RE_ETIRE.test(m) && !RE_ROMAIN.test(m));
  }

  // Mots et classes d'émojis, dans l'ordre du texte.
  function jetons(texte) {
    const propre = nettoyer(texte)
      .replace(RE_LETTRES, (m) => (RE_ROMAIN.test(m) ? m : m.replace(RE_REPETEES, "$1")));
    const suite = [], classes = [];
    for (const m of plier(propre).replace(RE_GENRE, "").matchAll(RE_JETON)) {
      const g = m.groups, valeur = m[0];
      const jeton = JETONS.find((n) => g[n] !== undefined);
      if (g.emoticone !== undefined) classes.push("e:" + EMOTICONES.get(valeur));
      else if (g.emoji !== undefined) classes.push("e:" + (EMOJIS.get(valeur) || "autre"));
      else if (jeton) suite.push("<" + jeton + ">");
      else if (RIRES.has(valeur)) classes.push("e:rire");
      else if (ARGOT.has(valeur)) suite.push(...ARGOT.get(valeur));
      else if (PRENOMS.has(valeur)) suite.push("<prenom>");
      else suite.push(valeur);
    }
    return { suite, classes };
  }

  function mots(texte) {
    return jetons(texte).suite;
  }

  function emojis(texte) {
    return jetons(texte).classes;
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
    const { suite: m, classes } = jetons(propre);
    const t = new Set(["r:" + registre, ...classes]);
    for (const x of m) t.add("m:" + x);
    for (let i = 0; i + 1 < m.length; i++) t.add("b:" + m[i] + "_" + m[i + 1]);
    for (let x of m) {
      if (x.startsWith("<")) continue;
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
    if (etire(propre)) t.add("t:etire");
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

  // Propos rapportés entre guillemets : copie de entrainement/citations.py.
  const L = "A-Za-zÀ-ÖØ-öø-ÿ";
  const VERBES = "dit|dis|disait|disais|disent|dites|disant|[ée]crit|[ée]cris|[ée]crivait|[ée]crivez|[ée]crivent|r[ée]pond|r[ée]ponds|r[ée]pondu|r[ée]pondait|r[ée]pondent|r[ée]pondez|r[ée]p[ée]t[ée]|r[ée]p[èe]te|r[ée]p[ée]tait|r[ée]torqu[ée]|lanc[ée]|lance|balanc[ée]|balance|sorti|cri[ée]|crie|criait|hurl[ée]|hurle|affirm[ée]|affirme|pr[ée]tend|pr[ée]tendu|expliqu[ée]|explique|annonc[ée]|annonce|demand[ée]|demande|trait[ée]e?|traite|gliss[ée]|not[ée]|ajout[ée]|conclu|pr[ée]viens|pr[ée]venu|maintiens|jure|promets|assure";
  const RE_PAROLE = new RegExp("(?<![" + L + "])(?:" + VERBES +
    "|messages?|mails?|sms|texto|commentaire|courrier|selon)(?![" + L + "])", "gi");
  const RE_AUTEUR = new RegExp("(?<![" + L + "])(?:(?:mon|mes)(?: (?:messages?|mails?|sms|texto|commentaire|courrier))?|(?:je|j') ?(?:(?:te|vous|me|lui|leur|le|la|les|ne|t'|l'|m'|n') ?)*" +
    "(?:(?:ai|avais|vais) )?(?:(?:d[ée]j[àa]|toujours|juste|bien|encore) )*) ?$", "i");
  const AVANT = 40, APRES = 30, MOTS_CITES = 4;

  function sansCitations(texte) {
    const propre = nettoyer(texte);
    const parole = (s) => Array.from(s.matchAll(RE_PAROLE));
    let sortie = "", fin = 0;
    for (const m of propre.matchAll(/"[^"]*"/g)) {
      const apresCitation = m.index + m[0].length;
      const avant = propre.slice(fin, m.index).split(/[.!?;]/).pop();
      const suite = propre.slice(apresCitation).split('"')[0].split(/[.!?;]/)[0].slice(0, APRES);
      const introduite = parole(avant).filter((p) => avant.length - p.index - p[0].length <= AVANT);
      let rapportee;
      if (introduite.length) {
        rapportee = !RE_AUTEUR.test(avant.slice(0, introduite[introduite.length - 1].index));
      } else {
        const p = parole(suite);
        const auteur = p.some((x) => RE_AUTEUR.test(suite.slice(0, x.index)));
        const nombre = m[0].slice(1, -1).split(" ").filter(Boolean).length;
        rapportee = !auteur && (p.length > 0 || nombre >= MOTS_CITES);
      }
      sortie += propre.slice(fin, m.index) + (rapportee ? '""' : m[0]);
      fin = apresCitation;
    }
    return sortie + propre.slice(fin);
  }

  const caches = new WeakMap();

  // Format compact (traits en liste, écarts entre numéros, poids en millièmes) ou déployé.
  function poidsDe(tete) {
    if (tete.poids) return tete.poids;
    let i = 0;
    return tete.indices.map((ecart, k) => [(i += ecart), tete.valeurs[k] / 1000]);
  }

  function preparer(modele) {
    let pret = caches.get(modele.tetes);
    if (!pret) {
      const inverse = new Map();
      for (const [nom, tete] of Object.entries(modele.tetes)) {
        for (const [i, w] of poidsDe(tete)) {
          if (!inverse.has(i)) inverse.set(i, []);
          inverse.get(i).push([nom, w]);
        }
      }
      const index = new Map(Array.isArray(modele.traits) ? modele.traits.map((t, i) => [t, i]) : Object.entries(modele.traits));
      pret = { inverse, index };
      caches.set(modele.tetes, pret);
    }
    return pret;
  }

  function sigmoide(z) {
    return z >= 0 ? 1 / (1 + Math.exp(-z)) : Math.exp(z) / (1 + Math.exp(z));
  }

  function probabilites(modele, texte, registre) {
    const { index, inverse } = preparer(modele);
    const actifs = new Set();
    for (const t of traits(texte, registre)) {
      if (index.has(t)) actifs.add(index.get(t));
    }
    const z = {};
    for (const [nom, tete] of Object.entries(modele.tetes)) z[nom] = tete.biais;
    for (const i of Array.from(actifs).sort((a, b) => a - b)) {
      for (const [nom, w] of inverse.get(i) || []) z[nom] += w;
    }
    const p = {};
    for (const [nom, v] of Object.entries(z)) p[nom] = sigmoide(v);
    return p;
  }

  // Le détail d'une réponse, pour le mini-cours : le départ, puis ce qu'ajoute ou retire chaque indice connu.
  function contributions(modele, texte, registre, tete) {
    const { index, inverse } = preparer(modele);
    const tous = traits(texte, registre), connus = tous.filter((t) => index.has(t));
    const indices = connus.map((t) => {
      const poids = (inverse.get(index.get(t)) || []).find(([nom]) => nom === tete);
      return [t, poids ? poids[1] : 0];
    });
    const depart = modele.tetes[tete].biais, somme = indices.reduce((s, [, w]) => s + w, depart);
    return { depart, indices, inconnus: tous.length - connus.length, somme, p: sigmoide(somme) };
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

  // Critère ou famille de A à F ou H : ceux qui colorent la phrase en rouge.
  function colore(nom) {
    const famille = nom.startsWith("fam:") ? nom.slice(4) : RE_CRITERE.test(nom) ? nom[0] : "";
    return famille !== "" && "ABCDEFH".includes(famille);
  }

  function analyser(modele, texte, registre) {
    texte = sansCitations(texte);
    if (!RE_LETTRE_OU_CHIFFRE.test(texte)) {
      return { criteres: {}, atouts: {}, familles: [], score: 0.0, teinte: "aucune", rouge: 0.0 };
    }
    const p = probabilites(modele, texte, registre);
    const ensemble = new Set(Object.keys(p).filter((n) => p[n] >= modele.tetes[n].seuil));
    // Rien n'est coloré si la tête rouge dit non ; la famille G et les atouts n'en dépendent pas.
    if (!ensemble.has("rouge")) {
      for (const nom of Array.from(ensemble)) if (colore(nom)) ensemble.delete(nom);
    }
    // H1 précise une phrase déjà jugée problématique (voir inference.py).
    if (ensemble.has("rouge") && traits(texte, registre).some((x) => TRAITS_H1.includes(x))) {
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
    PRETRAITEMENT_VERSION, nettoyer, mots, emojis, traits, decouper, sansCitations, probabilites, contributions, score, teinte, analyser,
  };
})(typeof window !== "undefined" ? window : globalThis);
