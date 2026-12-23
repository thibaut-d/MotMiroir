// Version d'essai : remplace le service. Aucune requête ne part, l'avis du LLM est fabriqué ici.
(function (global) {
  "use strict";
  let restants = 3, avisRecus = 0, phrases = [];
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
    if (adresse === "/api/proposition") return repondre({ numero: ++avisRecus });
    if (adresse === "/api/phrases") return repondre({ phrases: [] });
    if (adresse === "/api/suivi") return repondre({ phrases });
    if (adresse === "/api/phrase") {
      const { texte } = JSON.parse(options.body), numero = ++avisRecus;
      phrases = [{ numero, statut: "a_relire", texte, corrige: "", motif: "", recue_le: "" }, ...phrases];
      return repondre({ numero, statut: "a_relire" });
    }
    if (adresse === "/api/suivi/effacer") {
      const { numero } = JSON.parse(options.body);
      phrases = phrases.filter((p) => p.numero !== numero);
      return repondre({ numero });
    }
    if (adresse !== "/api/avis") throw new TypeError("Réseau coupé dans la version d'essai.");
    await new Promise((r) => setTimeout(r, 1500));
    if (!restants) return repondre({ raison: "quota" }, 429);
    restants--;
    return repondre(avis(JSON.parse(options.body)));
  };
})(window);
