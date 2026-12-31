// MotMiroir : inférence locale du modèle léger, sans dépendance ni réseau.
// Reproduit exactement entrainement/pretraitement.py et entrainement/inference.py ;
// app/parite.html le vérifie sur des phrases fictives. Charger lexiques.js avant.
(function (global) {
  "use strict";

  const PRETRAITEMENT_VERSION = 3;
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

  // Radical par règles, copie de entrainement/pretraitement.py.
  const IRREGULIERS = new Map();
  for (const [verbe, formes] of Object.entries({
    etre: "suis es est sommes etes sont etais etait etions etiez etaient serai seras sera serons serez seront serais serait seriez seraient sois soit soyez soient ete etre etant",
    avoir: "ai as a avons avez ont avais avait avions aviez avaient aurai auras aura aurons aurez auront aurais aurait auriez auraient aie aies ait ayez eu avoir ayant",
    faire: "fais fait faites font faisais faisait faisiez faisaient ferai feras fera ferez feront ferais ferait feriez fasse fasses faire faisant",
    aller: "vais vas va allons allez vont allais allait alliez iras ira irez iront irais irait iriez aille ailles aller alle allee",
    pouvoir: "peux peut pouvons pouvez peuvent pouvais pouvait pouviez pourrai pourras pourra pourrez pourrais pourrait pourriez pourrions pourraient pourrons pourront puisse puisses puissent puissiez pu pouvoir",
    vouloir: "veux veut voulons voulez veulent voulais voulait vouliez voudrais voudrait voudriez voudras voudra veuillez voulu vouloir",
    devoir: "dois doit devons devez doivent devais devait deviez devrai devras devra devrez devrais devrait devriez du devoir",
    savoir: "sais sait savons savez savent savais savait saviez saurais saurait sauras sache saches sachez su savoir",
    dire: "dis dit disons dites disent disais disait disiez dirai diras dira direz dirais dirait dise dire disant",
    voir: "vois voit voyons voyez voient voyais voyait verras verra verrez verrais vu vue voir",
    prendre: "prends prend prenons prenez prennent prenais prenait prenne pris prise prendre prendrai prendras",
    mettre: "mets met mettons mettez mettent mettais mettait mis mise mettre mettra mettras",
    venir: "viens vient venons venez viennent venais venait venu venue venir viendras viendra viendrez vienne",
  })) for (const f of formes.split(" ")) IRREGULIERS.set(f, verbe);
  const TERMINAISONS = ("eusements issements eusement issaient issantes issement ivements atrices eraient iraient issante issants issions ivement amment ateurs ations atrice ements emment erions irions issais issait issant issent issiez issons itions ables aient ances antes ateur ation ement ences erais erait eriez erons eront euses ibles iques " +
    "irais irait irent iriez irons iront isses issez istes ition able ages ance ante ants ence erai eras erez euse ible ions ique irai iras irez isse iste ites ives age ais ait ant ees ent era ers eux ies iez ifs ira ite ive ons ues ai as ee " +
    "er es ez ie if ir is it ue us a e i s u x").split(" ");

  function radical(mot) {
    if (IRREGULIERS.has(mot)) return IRREGULIERS.get(mot);
    if (mot.length < 4 || !/^[a-z]+$/.test(mot)) return mot;
    const fin = TERMINAISONS.find((t) => mot.endsWith(t) && mot.length - t.length >= (t.length > 2 ? 4 : 3));
    if (fin) mot = mot.slice(0, -fin.length);
    return mot.replace(/([b-df-hj-np-qstv-z])\1$/, "$1");
  }

  function traits(texte, registre) {
    const propre = nettoyer(texte);
    const { suite: m, classes } = jetons(propre);
    const t = new Set(["r:" + registre, ...classes]);
    const r = m.map(radical);
    for (let i = 0; i < m.length; i++) {
      t.add("m:" + m[i]);
      t.add("s:" + r[i]);
      if (i + 1 < m.length) t.add("p:" + r[i] + "_" + r[i + 1]);
      if (i + 2 < m.length) t.add("w:" + m[i] + "_" + m[i + 1] + "_" + m[i + 2]);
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

  // Liste d'injures portée par le modèle : copie de entrainement/injures.py.
  const CHIFFRES = { 0: "o", 1: "i", 3: "e", 4: "a", 5: "s", 7: "t" };
  const RE_BRUT = /[a-z0-9]+(?:[*#@$.]+[a-z0-9]+)*[*#@$]*/g;
  const RE_MASQUE = /[*#@$.]/;
  const cles = (texte) => new Set(texte.split(" ").map(cle));
  const CADRE = cles("espece de bande t tes tu es vous etes un une des quel quelle quels quelles sale sales gros grosse grosses petit petite " +
    "petits petites pauvre pauvres vieux vieil vieille grand grande trop vraiment si tellement tres juste mais toi eh he et hey wesh putain oh ah " +
    "ptit ptite ptits ptites pti gro gros pov pauv");
  const ARTICLES = cles("un une des"), COLLES = cles("tes t");
  const FIN = cles("va toi vous la mec vraiment alors quoi koi hein ou");
  const ADRESSES = ["espece de", "bande de", "espece d", "bande d", "t es", "tu es", "vous etes"].map(suiteDe);
  const lexiquesPrets = new WeakMap();

  function cle(mot) {
    if (mot.length >= 4 && /[sx]$/.test(mot)) mot = mot.slice(0, -1);
    return mot.length >= 6 ? mot.replace(/(.)\1/g, "$1") : mot;
  }

  const SONS = [[/ph/g, "f"], [/ch/g, "X"], [/h/g, ""], [/[ae]i(?=[nm](?:[^aeiouynm]|$))/g, "i"], [/eau|au/g, "o"], [/ei|ai/g, "e"],
    [/qu|q|c(?![eiy])/g, "k"], [/c/g, "s"], [/y/g, "i"], [/z/g, "s"], [/g(?=[ei])/g, "j"], [/e(?=[nm][^aeiouynm])/g, "a"], [/m(?=[bp])/g, "n"]];
  const SON_MINIMUM = 5;

  function son(mot) {
    for (const [a, b] of SONS) mot = mot.replace(a, b);
    return mot.replace(/(.)\1+/g, "$1").replace(/(?:e[rzst]?|[tdsx])$/, "");
  }

  function suiteDe(texte) {
    return (texte.match(/[a-z0-9]+/g) || []).map(cle);
  }

  function lexiquePret(lexique) {
    let pret = lexiquesPrets.get(lexique);
    if (!pret) {
      pret = { sauf: lexique.sauf.map(suiteDe) };
      for (const code of ["A2", "H2"]) {
        const l = lexique[code];
        pret[code] = { forts: new Set(l.forts.map(cle)), formes: l.forts.concat(l.masques), sales: new Set(l.sales.map(cle)) };
        for (const n of ["expressions", "seuls", "adresses", "entiers"]) pret[code][n] = l[n].map(suiteDe);
      }
      pret.connus = new Set(lexique.sauf_sons.map(cle));
      for (const m of pret.H2.forts) pret.connus.add(m);
      for (const code of ["A2", "H2"]) for (const n of ["expressions", "seuls", "adresses", "entiers"]) for (const s of pret[code][n]) for (const m of s) pret.connus.add(m);
      pret.sons = new Map(lexique.A2.forts.filter((m) => m.length >= SON_MINIMUM).reverse().map((m) => [son(m), cle(m)]));
      lexiquesPrets.set(lexique, pret);
    }
    return pret;
  }

  function masque(mot, formes) {
    if (mot.length < (mot.includes(".") ? 5 : 3) || !/^[a-z]/.test(mot)) return false;
    const motif = new RegExp("^" + Array.from(mot, (c) => (RE_MASQUE.test(c) ? "[a-z]" : c)).join("") + "$");
    return formes.some((f) => motif.test(f) || motif.test(f + "s"));
  }

  function reperer(texte, lexique) {
    const lex = lexiquePret(lexique), masques = new Set(), suite = [];
    const propre = nettoyer(texte).replace(RE_LETTRES, (m) => (RE_ROMAIN.test(m) ? m : m.replace(RE_REPETEES, "$1")));
    // « b o u f f o n » : quatre lettres isolées ou plus sont recollées.
    const recolle = plier(propre).replace(/\b[a-z](?: [a-z]){3,}\b/g, (m) => m.replace(/ /g, ""));
    for (const b of recolle.match(RE_BRUT) || []) {
      if (RE_MASQUE.test(b) && (masque(b, lex.A2.formes) || masque(b, lex.H2.formes))) {
        masques.add(b);
        suite.push(b);
        continue;
      }
      // « b@tard » : hors des mots masqués connus, @ et $ valent a et s entre deux lettres.
      const lu = b.replace(/([a-z])([@$])(?=[a-z])/g, (_, a, c) => a + (c === "@" ? "a" : "s"));
      for (const brut of lu.match(/[a-z0-9]+/g)) {
        const m = /[a-z]/.test(brut) && /[0-9]/.test(brut) ? brut.replace(/[013457]/g, (c) => CHIFFRES[c]) : brut;
        const c = cle(m);
        suite.push(m.length >= SON_MINIMUM && !lex.connus.has(c) && !lex.A2.forts.has(c) ? lex.sons.get(son(m)) || c : c);
      }
    }
    const la = (l, i, s) => s.every((m, k) => l[i + k] === m);
    const mots = [];
    for (let i = 0; i < suite.length;) {
      const s = lex.sauf.find((x) => la(suite, i, x));
      mots.push(s ? "" : suite[i]);
      i += s ? s.length : 1;
    }
    const rapporte = (i) => i >= 2 && ((mots[i - 2] === "pour" && ARTICLES.has(mots[i - 1])) ||
      ((mots[i - 1] === "de" || mots[i - 1] === "d") && mots.slice(Math.max(0, i - 4), i - 1).some((m) => m.startsWith("trait"))));
    let debut = 0;
    while (debut < mots.length && CADRE.has(mots[debut])) debut++;
    const codes = [];
    for (const code of ["A2", "H2"]) {
      const l = lex[code];
      let vu = mots.some((m, i) => (l.forts.has(m) || (masques.has(m) && masque(m, l.formes))) && !rapporte(i)) ||
        mots.some((_, i) => l.expressions.some((s) => la(mots, i, s)));
      for (let d = 0; d <= debut && !vu; d++) {
        const avant = mots.slice(0, d);
        const commence = (suites) => suites.some((s) => la(mots, d, s));
        const finit = (suites) => suites.some((s) => la(mots, d, s) && mots.slice(d + s.length).every((m) => FIN.has(m)));
        const adresse = ADRESSES.some((a) => avant.some((_, k) => la(avant, k, a)));
        const colle = avant.some((m) => COLLES.has(m)), article = avant.some((m) => ARTICLES.has(m));
        vu = (adresse && (commence(l.seuls) || commence(l.adresses))) || (colle && (finit(l.seuls) || finit(l.adresses))) ||
          (!article && finit(l.seuls)) || (!article && !adresse && finit(l.entiers)) ||
          (d > 0 && avant[d - 1] === "sale" && d < mots.length && l.sales.has(mots[d]));
      }
      if (vu) codes.push(code);
    }
    return codes;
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

  // `langue` : notes du petit modèle de langue et ses réglages (langue/client.js), quand elles sont connues.
  // Avec `part`, il affine la couleur donnée par le sac de mots, et ses raisons si `raisons` leur donne un seuil ; avec `seule`, il répond à tout sans lui.
  function probabilites(modele, texte, registre, langue) {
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
    if (langue) {
      if (langue.seule) Object.assign(z, langue.notes);
      else for (const nom of Object.keys(z)) if (nom === "rouge" || langue.raisons && colore(nom)) z[nom] = langue.notes[nom] + langue.part * z[nom];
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

  // Une tête peut avoir un seuil propre au destinataire non précisé.
  function seuilDe(tete, registre) {
    return registre === "non_precise" && "seuil_non_precise" in tete ? tete.seuil_non_precise : tete.seuil;
  }

  // Compliments courts et sincères : copie de entrainement/eloges.py.
  const cachesEloges = new WeakMap();
  const SIGNES_ELOGES = ['"', "..."];
  const SUJETS_ELOGES = ["tu es", "tu est", "tu et", "t es", "t est", "vous etes"];

  function cleEloge(m) {
    if (m.length > 3 && "sx".includes(m[m.length - 1])) m = m.slice(0, -1);
    return m.length > 4 && m[m.length - 1] === "e" ? m.slice(0, -1) : m;
  }

  function elogieuse(texte, modele) {
    const lexique = modele.eloges, propre = nettoyer(texte), question = propre.includes("?");
    if (SIGNES_ELOGES.some((s) => propre.includes(s)) || emojis(texte).some((e) => !lexique.emojis.includes(e))) return false;
    let lex = cachesEloges.get(lexique);
    if (!lex) {
      lex = { expressions: lexique.expressions.map((x) => x.split(" ")), images: (lexique.images || []).map((x) => x.split(" ").map(cleEloge)) };
      for (const n of ["francs", "ambigus", "bloqueurs", "neutres", "renforts"]) lex[n] = new Set((lexique[n] || "").split(" ").map(cleEloge));
      cachesEloges.set(lexique, lex);
    }
    const m = mots(texte).map((w) => w.replace(/'+$/, "")).filter(Boolean);
    if (!m.length || m.length > lexique.longueur) return false;
    const pris = new Set();
    m.forEach((_, i) => {
      for (const x of lex.expressions) if (x.every((w, k) => m[i + k] === w)) x.forEach((_, k) => pris.add(i + k));
    });
    const cles = m.map(cleEloge);
    let imagee = false;
    cles.forEach((_, i) => {
      for (const x of lex.images) if (x.every((c, k) => cles[i + k] === c)) { imagee = true; x.forEach((_, k) => pris.add(i + k)); }
    });
    // Une question ne passe que si elle dit seulement « tu es (image) ? » ; « quel puits de science » est souvent ironique.
    if (question && !(imagee && m.some((w, i) => SUJETS_ELOGES.includes(w + " " + m[i + 1])))) return false;
    if (imagee && cles.some((c) => c === "quel" || c === cleEloge("quelle"))) return false;
    const reste = m.map((w, i) => [i, w, cleEloge(w)]).filter(([i]) => !pris.has(i));
    if (reste.some(([, , c]) => lex.bloqueurs.has(c))) return false;
    // « t'es plus belle » nie, « la plus belle » non ; « si » en tête pose une condition.
    if (reste.some(([i, w]) => (w === "plus" && (i === 0 || !["la", "le", "les"].includes(m[i - 1]))) || (w === "si" && i === 0))) return false;
    // « le charme d'une porte de prison » se moque : une comparaison ne passe que si elle est élogieuse (« d'une reine »).
    if (reste.some(([i, , c]) => i > 1 && m[i - 2] === "d" && ["un", "une"].includes(m[i - 1]) && !lex.francs.has(c) && !lex.ambigus.has(c) && !lex.neutres.has(c))) return false;
    if (!pris.size && !reste.some(([, , c]) => lex.francs.has(c))) return false;
    const { index, inverse } = preparer(modele);
    const autres = reste.filter(([, , c]) => !lex.neutres.has(c) && !lex.francs.has(c) && !lex.ambigus.has(c) && !(imagee && lex.renforts.has(c)));
    return autres.length <= (question ? 0 : lexique.autres) && autres.every(([, w]) => {
      const connus = ["m:" + w, "s:" + radical(w)].filter((t) => index.has(t));
      const somme = connus.reduce((s, t) => s + ((inverse.get(index.get(t)) || []).find(([nom]) => nom === "rouge") || [0, 0])[1], 0);
      return connus.length > 0 && somme <= lexique.poids;
    });
  }

  function analyser(modele, texte, registre, langue) {
    texte = sansCitations(texte);
    if (!RE_LETTRE_OU_CHIFFRE.test(texte)) {
      return { criteres: {}, atouts: {}, familles: [], score: 0.0, teinte: "aucune", rouge: 0.0 };
    }
    const p = probabilites(modele, texte, registre, langue);
    const ensemble = new Set(Object.keys(p).filter((n) => p[n] >= seuilDe(langue && n === "rouge" ? langue : langue && langue.raisons && (langue.seule || colore(n)) ? { seuil: langue.raisons } : modele.tetes[n], registre)));
    // Rien n'est coloré si la tête rouge dit non ; la famille G et les atouts n'en dépendent pas.
    if (!ensemble.has("rouge")) {
      for (const nom of Array.from(ensemble)) if (colore(nom)) ensemble.delete(nom);
    }
    if (modele.injures) {
      const injures = reperer(texte, modele.injures);
      for (const c of injures) for (const n of [c, "fam:" + c[0], "rouge"]) ensemble.add(n);
      if (modele.eloges && !injures.length && ensemble.has("rouge") && elogieuse(texte, modele)) {
        for (const nom of Array.from(ensemble)) if (nom === "rouge" || colore(nom)) ensemble.delete(nom);
      }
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
    PRETRAITEMENT_VERSION, nettoyer, mots, emojis, radical, traits, decouper, sansCitations, reperer, elogieuse, probabilites, contributions, score, teinte, seuilDe, analyser,
  };
})(typeof window !== "undefined" ? window : globalThis);
