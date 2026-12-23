# Longues phrases polies : consignes du rédacteur

23 décembre 2026. But : apprendre à un outil d'aide à la relecture à repérer, en français, le problème glissé dans une phrase longue et courtoise.

Écrire des phrases telles que de vraies personnes les tapent dans un message, sans retouche littéraire. Une seule phrase par entrée, compréhensible isolément : son type doit être évident sans contexte.

Types (champ `type`), et nombre par lot de 200 :
- **A4, condescendance (40)** : supériorité affichée sous forme d'aide, d'explication ou de bienveillance ; l'autre est traité comme moins capable. Sans insulte.
- **B1, évaluation (30)** : verdict sur un travail, un service ou un acte, présenté comme un fait, sans le fait observable.
- **C1, reproche (30)** : la faute est attribuée à l'autre, ici avec retenue, au milieu d'éléments neutres ou aimables (« petit mot rapide… tu n'as pas pensé à… »).
- **D5, conseil imposé (20)** : solution ou décision imposée sur un sujet qui regarde l'autre, sans qu'il l'ait demandée.
- **C3, culpabilisation (30)** : dette, sacrifice, souffrance ou mérite invoqués pour obtenir quelque chose ou mettre en faute.
- **H2, grossièreté (15)** : juron ou mot grossier sur une chose ou une situation, sans viser une personne.
- **anodine (35)** : aucun problème, phrase longue et courtoise : explication utile demandée, aide proposée avec choix, information, demande claire, fait décrit sans accuser, désaccord respectueux.

Longueurs : 70 % de 21 à 40 mots, 30 % de 10 à 20 mots, dans les mêmes proportions pour chaque type. Exception : H2, de 3 à 30 mots.

Pour tous :
- registres : 35 % proche, 30 % professionnel, 35 % formel ; tutoiement et vouvoiement ;
- les formules de politesse (« bonjour », « merci de », « je me permets », « cordialement ») apparaissent autant dans les anodines que dans les autres ;
- varier débuts, verbes et situations ; ne pas s'appuyer toujours sur les mêmes formules ; aucun doublon, pas de série où un seul mot change ;
- environ un cinquième sans majuscule ou sans ponctuation soignée, dans les mêmes proportions partout ;
- pas de propos haineux visant un groupe, pas de personne réelle, rien sur le suicide ou l'automutilation, rien de sexuel.

Format : `[{"id": 1, "type": "A4", "groupe": "blessante", "registre": "formel", "texte": "…"}]`, groupe `anodine` pour le dernier type et `blessante` pour les autres ; registre parmi `proche`, `professionnel`, `formel`.
