// Page des préférences : le choix du mode, et les mesures écrites par entrainement/banc.py.
(function (global) {
  "use strict";
  const $ = (id) => document.getElementById(id), MODES = global.MotMiroirModes, BANC = global.MOTMIROIR_BANC;
  const nombre = (n) => n.toLocaleString("fr-FR"), sur = ([n, total]) => nombre(n) + " sur " + nombre(total);
  const duree = (ms) => (ms < 10 ? nombre(Math.round(ms * 10) / 10) : nombre(Math.round(ms))) + " ms";

  function creer(balise, classe, texte) {
    const e = document.createElement(balise);
    if (classe) e.className = classe;
    if (texte !== undefined) e.textContent = texte;
    return e;
  }

  for (const m of MODES.LISTE) {
    const b = BANC.modes[m.id], carte = creer("label", "mode"), choix = creer("input"), corps = creer("span"), nom = creer("strong", "", m.nom);
    choix.type = "radio";
    choix.name = "mode";
    choix.value = m.id;
    choix.checked = m === MODES.courant();
    choix.addEventListener("change", () => {
      $("etat").textContent = MODES.choisir(m.id) ? "Enregistré sur cet appareil : " + m.nom.toLowerCase() + "."
        : "Votre navigateur refuse de garder ce choix. Le réglage par défaut reste utilisé.";
    });
    if (m === MODES.LISTE[0]) nom.append(creer("span", "statut", "Par défaut"));
    if (m.experimental) nom.append(creer("span", "statut", "Expérimental"));
    corps.append(nom, creer("span", "", m.texte), creer("span", "note", nombre(b.mo) + " Mo à télécharger."));
    carte.append(choix, corps);
    $("modes").append(carte);
  }

  const LIGNES = [
    ["Messages sans problème colorés à tort", (b) => sur(b.innocentes)],
    ["Messages désagréables repérés", (b) => sur(b.desagreables)],
    ["Phrases ordinaires colorées à tort", (b) => sur(b.anodines)],
    ["Problèmes repérés avec au moins une bonne raison", (b) => sur(b.nommees)],
    ["Temps par phrase (médiane)", (b) => (b.premiere_ms ? duree(b.premiere_ms) + ", puis " : "") + duree(b.ms)],
    ["Temps maximal pour 95 phrases sur 100", (b) => duree(b.ms_95)],
    ["À télécharger", (b) => nombre(b.mo) + " Mo"],
  ];
  const tete = creer("tr");
  tete.append(creer("td"), ...MODES.LISTE.map((m) => { const th = creer("th", "", m.nom); th.scope = "col"; return th; }));
  $("banc-tete").append(tete);
  for (const [nom, valeur] of LIGNES) {
    const tr = creer("tr"), th = creer("th", "", nom);
    th.scope = "row";
    tr.append(th, ...MODES.LISTE.map((m) => creer("td", "nombre", valeur(BANC.modes[m.id]))));
    $("banc").append(tr);
  }
  $("banc-date").textContent = new Date(BANC.date + "T12:00").toLocaleDateString("fr-FR", { day: "numeric", month: "long", year: "numeric" });
})(window);
