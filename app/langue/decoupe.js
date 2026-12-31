// Découpage en morceaux du petit modèle de langue : copie de ce que fait la bibliothèque « tokenizers » avec jetons.json.
// tests/test_langue_js.py compare les deux sur les phrases du projet.
(function (global) {
  "use strict";
  const LONGUEUR = 96, DEBUT = 0, FIN = 2, INCONNU = 3, MALUS_INCONNU = 10;

  // Table de normalisation : un arbre compact (« double array »), puis les textes de remplacement séparés par des zéros.
  function table(base64) {
    const octets = Uint8Array.from(atob(base64), (c) => c.charCodeAt(0));
    const vue = new DataView(octets.buffer), taille = vue.getUint32(0, true);
    const arbre = new Uint32Array(taille / 4);
    for (let i = 0; i < arbre.length; i++) arbre[i] = vue.getUint32(4 + i * 4, true);
    return { arbre, textes: octets.subarray(4 + taille) };
  }

  const ecart = (u) => (u >>> 10) << ((u & 512) >>> 6);
  const encodeur = new TextEncoder(), decodeur = new TextDecoder();

  // Remplacement du plus court début connu de `octets`, ou null.
  function remplacer({ arbre, textes }, octets) {
    let place = ecart(arbre[0]);
    for (const o of octets) {
      if (o === 0) return null;
      place ^= o;
      const u = arbre[place];
      if (((u & 0x800000ff) >>> 0) !== o) return null;
      place ^= ecart(u);
      if ((u >>> 8) & 1) {
        const debut = arbre[place] & 0x7fffffff;
        return decodeur.decode(textes.subarray(debut, textes.indexOf(0, debut)));
      }
    }
    return null;
  }

  // Modèle français (CamemBERT v2) : le texte est coupé par des expressions régulières, puis chaque mot par le plus long morceau connu.
  // Écrit sans « (?i:…) » ni \b, que les navigateurs ne comprennent pas tous ou limitent aux lettres sans accent.
  function creerFrancais(jetons) {
    const { vocab, max_input_chars_per_word: MAX } = jetons.model;
    const [CLS, SEP, UNK] = ["[CLS]", "[SEP]", "[UNK]"].map((m) => vocab[m]);
    const vocabulaire = new Map(Object.entries(vocab));
    const lettre = String.raw`[\p{L}\p{M}\p{N}\p{Pc}]`;
    const coupes = [
      / {1,4}/gu,
      new RegExp(String.raw`(?:(?<!${lettre})[cmnjstdlCMNJSTDL]|[qQ][uU]|[pP][uU][iI][sS][qQ][uU]|[lL][oO][rR][sS][qQ][uU]|[qQ][uU][eE][lL][qQ][uU]|[pP][rR][eE][sS][qQ][uU]|[qQ][uU][oO][iI][qQ][uU]|[jJ][uU][sS][qQ][uU])['´’]` +
        String.raw`|['´’](?:[sdmtSDMT]|[lL][lL]|[vV][eE]|[rR][eE])(?!${lettre})|\p{P}{1,4}|[^\p{L}\p{N}\p{Z}]`, "gu"),
      new RegExp(jetons.pre_tokenizer.pretokenizers[3].pattern.Regex, "gu"),
    ];

    function couper(bouts, regle) {
      const sortie = [];
      for (const b of bouts) {
        let fin = 0;
        for (const m of b.matchAll(regle)) {
          if (m.index > fin) sortie.push(b.slice(fin, m.index));
          sortie.push(m[0]);
          fin = m.index + m[0].length;
        }
        if (fin < b.length) sortie.push(b.slice(fin));
      }
      return sortie;
    }

    function morceler(mot) {
      const c = Array.from(mot), ids = [];
      if (c.length > MAX) return [UNK];
      for (let i = 0; i < c.length;) {
        let j = c.length, id;
        for (; j > i; j--) if ((id = vocabulaire.get((i ? "##" : "") + c.slice(i, j).join(""))) !== undefined) break;
        if (j === i) return [UNK];
        ids.push(id);
        i = j;
      }
      return ids;
    }

    return function decouper(texte) {
      const s = texte.replace(/\p{Z}/gu, " ").replace(/[\x00-\x08\x0b\x0c\x0e-\x1f\x7f-\x9f\uFE0F]|\p{Cf}|\p{Co}|\p{Cs}/gu, "");
      let bouts = couper(s ? [s] : [], coupes[0]).filter((b) => b !== " ");
      for (const regle of coupes.slice(1)) bouts = couper(bouts, regle);
      const ids = bouts.flatMap(morceler);
      return [CLS, ...ids.slice(0, LONGUEUR - 2), SEP];
    };
  }

  function creer(jetons) {
    if (jetons.model.type === "WordPiece") return creerFrancais(jetons);
    const t = table(jetons.normalizer.normalizers[0].precompiled_charsmap);
    const graphemes = new Intl.Segmenter("fr", { granularity: "grapheme" });
    const vocabulaire = new Map(jetons.model.vocab.map(([mot, note], i) => [mot, [i, note]]));
    let pire = Infinity, long = 0;
    for (const [mot, note] of jetons.model.vocab) {
      pire = Math.min(pire, note);
      long = Math.max(long, Array.from(mot).length);
    }

    function normaliser(texte) {
      let sortie = "";
      for (const { segment } of graphemes.segment(texte)) {
        const octets = encodeur.encode(segment);
        const entier = octets.length < 6 ? remplacer(t, octets) : null;
        if (entier !== null) { sortie += entier; continue; }
        for (const c of segment) sortie += remplacer(t, encodeur.encode(c)) ?? c;
      }
      return sortie.replace(/ {2,}/g, " ");
    }

    // Meilleure suite de morceaux pour un mot : la somme des notes la plus haute.
    function morceler(mot) {
      const c = Array.from(mot), n = c.length;
      const mieux = [{ note: 0 }];
      for (let i = 0; i < n; i++) {
        const ici = mieux[i].note;
        let seul = false, bout = "";
        for (let j = i; j < n && j - i < long; j++) {
          bout += c[j];
          const v = vocabulaire.get(bout);
          if (!v) continue;
          if (j === i) seul = true;
          if (!mieux[j + 1] || ici + v[1] > mieux[j + 1].note) mieux[j + 1] = { note: ici + v[1], id: v[0], de: i };
        }
        const inconnu = ici + pire - MALUS_INCONNU;
        if (!seul && (!mieux[i + 1] || inconnu > mieux[i + 1].note)) mieux[i + 1] = { note: inconnu, id: INCONNU, de: i };
      }
      const ids = [];
      for (let i = n; i > 0; i = mieux[i].de) {
        if (mieux[i].id !== INCONNU || ids[ids.length - 1] !== INCONNU) ids.push(mieux[i].id);
      }
      return ids.reverse();
    }

    return function decouper(texte) {
      let s = normaliser(texte).replace(/ /g, "▁");
      if (!s) return [DEBUT, FIN];
      if (!s.startsWith("▁")) s = "▁" + s;
      const ids = [];
      for (const mot of s.match(/▁?[^▁]+|▁/g)) ids.push(...morceler(mot));
      return [DEBUT, ...ids.slice(0, LONGUEUR - 2), FIN];
    };
  }

  global.MotMiroirDecoupe = { creer };
})(globalThis);
