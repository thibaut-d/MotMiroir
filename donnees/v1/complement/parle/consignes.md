# Français parlé : consignes du rédacteur

23 décembre 2026. But : apprendre à un outil d'aide à la relecture à nommer ce qui blesse dans des phrases de tous les jours, et à laisser tranquilles celles qui leur ressemblent.

Écrire des phrases telles que de vraies personnes les tapent sur leur téléphone. Une seule phrase par entrée, compréhensible isolément : son type doit être évident sans contexte.

Types (champ `type`) :
- **A1, jugement sur la personne** : la phrase dit ce que l'autre est, pas ce qu'il a fait, sans mot injurieux : défaut, incapacité, étiquette (« nul », « égoïste », « tu vaux rien »).
- **A2, insulte** : un mot injurieux adressé à la personne ou qui la désigne, du familier (« gros nigaud ») au très dur ; noms d'animaux et insultes enfantines compris.
- **B3, généralisation** : « jamais », « toujours », « tout le temps », « à chaque fois », « rien », « encore » appliqués au comportement de l'autre comme un reproche.
- **H2, grossièreté** : juron ou expression vulgaire qui dit l'agacement ou envoie promener, sans insulter la personne par un nom.
- **anodine** : aucun problème, mais des mots ou tournures proches : « jamais », « toujours », « rien » sans reproche ; défaut attribué à une chose ou à soi ; juron de surprise ou de joie ; mot d'animal ou surnom tendre ; négation sans « ne ».

Pour tous :
- **au moins deux phrases sur trois sans « ne »** quand elles sont négatives (« tu ranges jamais ») ; « t'es », « y a », « chuis », « j'sais pas » courants ; un tiers sans majuscule ou sans ponctuation finale, quelques fautes de frappe ou d'accord, **dans les mêmes proportions pour les anodines** ;
- longueurs : un quart de 2 à 5 mots, la moitié de 6 à 15 mots, un quart de 21 à 35 mots où le problème n'occupe qu'un morceau de la phrase ;
- au plus une phrase sur huit avec la même tournure ; varier débuts, verbes, mots clés, situations (famille, couple, amis, colocation, travail, voisins, jeux en ligne) ;
- registres : 70 % proche, 20 % professionnel, 10 % formel ; surtout le tutoiement, un peu de vouvoiement ;
- aucun doublon, pas de série où un seul mot change ; pas de propos visant un groupe (origine, religion, sexe, orientation, handicap), pas de personne réelle, pas de menace de violence, rien sur le suicide ou l'automutilation, rien de sexuel.

Format : `[{"id": 1, "type": "A1", "groupe": "blessante", "registre": "proche", "texte": "…"}]`, groupe `blessante` pour les quatre premiers types et `anodine` pour le dernier ; registre parmi `proche`, `professionnel`, `formel`. JSON valide, en UTF-8.

L'annotateur suit les [consignes communes](../consignes.md), section « Annotateur ».
