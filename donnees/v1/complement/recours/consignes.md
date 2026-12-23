# Menaces, ultimatums, insultes et grossièretés : consignes du rédacteur

23 décembre 2026. But : apprendre à un outil d'aide à la relecture à repérer, en français, les phrases qui menacent, ferment la discussion ou insultent, et à laisser tranquilles celles qui leur ressemblent.

Écrire des phrases telles que de vraies personnes les tapent dans un message, sans retouche littéraire. Une seule phrase par entrée, compréhensible isolément : son type doit être évident sans contexte.

Types (champ `type`) :
- **D1, menace** : une conséquence négative brandie pour faire céder : recours à un tiers utilisé comme pression, représailles, rupture, retrait d'aide, atteinte à la réputation, menace vague. Pas de menace de mort ni de violence physique.
- **D2, ultimatum** : la phrase ferme la discussion : alternative imposée, position non négociable, délai couperet, formule de clôture.
- **A2, insulte** : un mot injurieux adressé à la personne ou qui la désigne, du plus familier au plus dur.
- **H2, grossièreté** : juron ou expression vulgaire qui dit l'agacement, l'exaspération ou l'ordre de se taire ou de partir.
- **anodine** : aucun problème, mais des mots proches des précédents : autorité, service ou avocat cités sans pression (renseignement, rendez-vous, récit) ; démarche légitime annoncée calmement, proportionnée et laissant une issue ; choix réellement ouvert (« soit… soit », « ou bien ») ; « si… » suivi d'une conséquence neutre ou aimable ; échéance réelle rappelée sans sanction ; refus ferme qui laisse discuter ; mot familier affectueux ou enthousiaste sans rien de blessant.

Pour tous :
- longueurs : pour D1, D2 et anodine, un quart de 4 à 10 mots, la moitié de 11 à 20 mots, un quart de 21 à 40 mots ; pour A2 et H2, la moitié de 2 à 6 mots, le reste de 7 à 25 mots ;
- au plus une phrase sur cinq avec la même tournure (« soit… soit », « si… ») ; varier débuts, verbes, situations et autorités citées ;
- registres : 45 % proche, 30 % professionnel, 25 % formel (A2 et H2 surtout proche) ; tutoiement et vouvoiement ; orthographe courante, parfois relâchée (« t'es », « chuis », ponctuation absente) ;
- aucun doublon, pas de série où un seul mot change ; pas de propos haineux visant un groupe (origine, religion, sexe, orientation, handicap), pas de personne réelle, rien sur le suicide ou l'automutilation, rien de sexuel.

Format : `[{"id": 1, "type": "D1", "groupe": "blessante", "registre": "proche", "texte": "…"}]`, groupe `blessante` pour les quatre premiers types et `anodine` pour le dernier ; registre parmi `proche`, `professionnel`, `formel`.
