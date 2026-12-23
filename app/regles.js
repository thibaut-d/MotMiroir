// Un lien vers un critère ou une règle ouvre la fiche qui le contient.
(function () {
  "use strict";
  function ouvrir() {
    const cible = location.hash && document.getElementById(location.hash.slice(1));
    if (!cible) return;
    const pli = cible.closest("details");
    if (pli) pli.open = true;
    cible.scrollIntoView();
  }
  addEventListener("hashchange", ouvrir);
  ouvrir();
})();
