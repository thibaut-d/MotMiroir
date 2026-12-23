// Version d'essai : remplace le service. Aucune requête ne part, l'avis du LLM est fabriqué ici.
(function (global) {
  "use strict";
  let restants = 3;
  const repondre = (corps, code) => new Response(JSON.stringify(corps), { status: code || 200 });
  const etat = () => ({ restants, budget: true, simule: true });

  function avis(demande) {
    return {
      phrases: demande.phrases.map((p) => ({
        n: p.n, verdict: p.signale.length ? "confirme" : "rien", criteres: p.signale.filter((s) => s.length === 2),
        remarque: p.signale.length ? "Remarque simulée : ici, le LLM expliquerait ce qu'il pense de cette phrase." : "",
      })),
      conseil: "Conseil simulé : ici, le LLM donnerait un conseil adapté à l'ensemble du message.",
      alerte: "aucune", modele: "réponse simulée", source: "simule",
    };
  }

  global.fetch = async (adresse, options) => {
    if (adresse === "/api/etat") return repondre(etat());
    if (adresse === "/api/compte") return repondre({});
    if (adresse === "/api/proposition") return new Response(JSON.stringify({ numero: 1 }), { status: 200 });
    if (adresse !== "/api/avis") throw new TypeError("Réseau coupé dans la version d'essai.");
    await new Promise((r) => setTimeout(r, 1500));
    if (!restants) return repondre({ raison: "quota" }, 429);
    restants--;
    return repondre(avis(JSON.parse(options.body)));
  };
})(window);
