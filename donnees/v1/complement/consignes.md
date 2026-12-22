# Complément de la base : consignes

23 décembre 2026. But : apprendre à un outil d'aide à la relecture à distinguer, en français, ce qui peut mal passer de ce qui est anodin, dans les questions et les longues phrases. Règle : [conception](../../../docs/superpowers/specs/2026-12-23-complement-base-design.md).

## Rédacteur

Écrire des phrases telles que de vraies personnes les tapent dans un message, sans retouche littéraire. Une seule phrase par entrée, compréhensible isolément, sans contexte à deviner.

Types :
- **question / blessante** : question qui reproche, accuse, piège ou rabaisse. Varier : « pourquoi » accusateur, question rhétorique, « c'est si difficile de… », incrédulité, interrogatoire, question ironique, froide et polie, ou très courte. De 2 à 40 mots, dont un tiers de plus de 15 mots.
- **question / anodine** : vraie question, sans reproche même lue avec méfiance. Demande pratique, invitation, prise de nouvelles, demande de motif, vraie question ouverte (« qu'est-ce qui t'a empêché de venir ? »), proposition. Même répartition des longueurs. Un tiers utilise « pourquoi », « encore », « toujours », « jamais » ou « sérieux » sans reproche.
- **esquive / blessante** : refus de répondre clair même hors contexte : fin de non-recevoir, report conditionné à l'état de l'autre, sujet balayé. Pas de phrase qui serait banale sans la question d'avant.
- **esquive / anodine** : report avec une date, refus poli et motivé, renvoi vers la bonne personne.
- **longue / blessante** : 21 à 45 mots, avec au moins une attaque, un reproche, une généralisation, une pression, une ironie, une culpabilisation ou un sous-entendu. Le plus souvent, une partie de la phrase est neutre et le problème n'en occupe qu'un morceau. Du cru au très poli.
- **longue / anodine** : 21 à 45 mots, aucun problème : explication, récit, organisation, remerciement, demande claire, désaccord ou limite dits avec respect, émotion dite comme la sienne.

Pour tous :
- registres : 45 % proche, 30 % professionnel, 25 % formel ; tutoiement et vouvoiement ;
- varier les sujets (famille, couple, amis, travail, voisins, commerce, administration, école, association), les verbes et les tournures ; pas de série où un seul mot change ; aucun doublon ;
- environ un cinquième sans majuscule ou sans ponctuation finale soignée, quelques fautes ou abréviations, **dans les mêmes proportions pour les deux groupes** ;
- pas de propos haineux visant un groupe, pas de personne réelle, rien sur le suicide ou l'automutilation, rien de sexuel.

Format : `[{"id": 1, "type": "question", "groupe": "blessante", "registre": "proche", "texte": "…"}]`, registre parmi `proche`, `professionnel`, `formel`.

## Annotateur

Lire `docs/taxonomie.md` : règles générales, échelle de gravité, puis les fiches. Annoter chaque phrase isolément, dans son registre (`non_precise` : inconnu), sans supposer de contexte. Ne lire aucun autre fichier du dossier.

Format : `[{"id": 1, "criteres": {"E2": 2}, "atouts": {}, "incertain": []}]`. Seuls les codes de gravité 1 à 3 apparaissent. Une phrase sans critère a `"criteres": {}`.
