// Avis du LLM : demande envoyée, prompt à copier, contrôle de la réponse.
// `controler` suit les mêmes règles que serveur/consigne.py ; tests/avis-cas.json les compare.
(function (global) {
  "use strict";
  const C = global.MOTMIROIR_CONSIGNE;
  const P = C.schema.properties.phrases.items.properties;
  const VERDICTS = P.verdict.enum, CODES = P.criteres.items.enum, ALERTES = C.schema.properties.alerte.enum;
  const REMARQUE_MAX = 300, CONSEIL_MAX = 700;
  const estObjet = (x) => x !== null && typeof x === "object" && !Array.isArray(x);

  function exiger(condition, message) {
    if (!condition) throw new Error("Réponse invalide : " + message);
  }

  // Ce que le petit modèle a trouvé : critères, puis familles sans critère, ou « rouge » seul.
  function signale(analyse) {
    const codes = Object.keys(analyse.criteres).sort();
    const familles = analyse.familles.filter((f) => !codes.some((c) => c[0] === f));
    const tout = codes.concat(familles);
    return tout.length ? tout : analyse.teinte !== "aucune" ? ["rouge"] : [];
  }

  function demande(phrases, analyses, registre) {
    return {
      registre,
      phrases: phrases.map((texte, i) => ({ n: i + 1, texte, signale: signale(analyses[i]) })),
    };
  }

  function prompt(d) {
    return C.systeme +
      "\n\nRéponds seulement avec un objet JSON conforme à ce schéma, sans rien écrire autour :\n" +
      JSON.stringify(C.schema) + "\n\nMessage à relire :\n" + JSON.stringify(d);
  }

  function couper(texte, limite) {
    const lettres = Array.from(texte.trim());
    return lettres.length <= limite ? lettres.join("") : lettres.slice(0, limite - 1).join("") + "…";
  }

  function accorder(verdict, signalee) {
    if (signalee) return verdict === "rien" ? "fausse_alerte" : verdict === "manque" ? "confirme" : verdict;
    return verdict === "confirme" ? "manque" : verdict === "fausse_alerte" ? "rien" : verdict;
  }

  function controler(reponse, d) {
    exiger(estObjet(reponse), "objet attendu");
    const { phrases, conseil, alerte } = reponse;
    exiger(Array.isArray(phrases) && phrases.every(estObjet), "phrases");
    exiger(typeof conseil === "string" && conseil.trim(), "conseil");
    exiger(ALERTES.includes(alerte), "alerte");
    const signales = new Map(d.phrases.map((p) => [p.n, p.signale.length > 0]));
    const vues = new Map();
    for (const p of phrases) {
      exiger(Number.isInteger(p.n) && signales.has(p.n) && !vues.has(p.n), "numéro");
      exiger(VERDICTS.includes(p.verdict), "verdict");
      exiger(Array.isArray(p.criteres), "critères");
      exiger(typeof p.remarque === "string", "remarque");
      const verdict = accorder(p.verdict, signales.get(p.n));
      const criteres = verdict === "rien" || verdict === "fausse_alerte" ? []
        : Array.from(new Set(p.criteres)).filter((c) => CODES.includes(c));
      vues.set(p.n, { n: p.n, verdict, criteres, remarque: couper(p.remarque, REMARQUE_MAX) });
    }
    exiger(vues.size === signales.size, "phrase oubliée");
    return {
      phrases: Array.from(vues.values()).sort((a, b) => a.n - b.n),
      conseil: couper(conseil, CONSEIL_MAX), alerte,
    };
  }

  // Fin de l'objet JSON qui commence à `debut`, ou -1. Les accolades dans les textes ne comptent pas.
  function finObjet(texte, debut) {
    let niveau = 0, dansTexte = false;
    for (let i = debut; i < texte.length; i++) {
      const c = texte[i];
      if (dansTexte) {
        if (c === "\\") i++;
        else if (c === '"') dansTexte = false;
      } else if (c === '"') dansTexte = true;
      else if (c === "{") niveau++;
      else if (c === "}" && --niveau === 0) return i + 1;
    }
    return -1;
  }

  // Retrouve l'avis dans ce que le visiteur a collé, même entouré de texte.
  function lireCollage(texte, d) {
    let erreur = new Error("Aucun avis trouvé dans le texte collé.");
    for (let i = texte.indexOf("{"), essais = 0; i >= 0 && essais < 50; i = texte.indexOf("{", i + 1), essais++) {
      const fin = finObjet(texte, i);
      if (fin < 0) continue;
      let objet;
      try { objet = JSON.parse(texte.slice(i, fin)); } catch (e) { continue; }
      try { return controler(objet, d); } catch (e) { if (objet.phrases) erreur = e; }
    }
    throw erreur;
  }

  global.MotMiroirAvis = { signale, demande, prompt, controler, lireCollage };
})(window);
