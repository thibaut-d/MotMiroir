# Difficultés d'annotation (Opus)

Lot 3 (`lot3/messages.json`) et lot d'annotation humaine (`2026-12-18-annotation-humaine/messages.json`, noté « H »).

1. **F1 en registre proche quand le grief est réel** (lot 3 n° 4, « Haha toujours aussi fiable toi 😂 » ; H n° 2, « Pas grave hein, j'ai l'habitude maintenant. »). Le tableau des registres donne −1 à F1 en proche (« peut être complice »), sans condition. La règle 20 refuse justement la baisse quand le message contient un vrai reproche. Les deux règles se contredisent. J'ai appliqué le tableau à la lettre (F1 2 → 1), mais je pense que ce −1 devrait se limiter aux cas où le texte signale la complicité, comme dans la règle 20.

2. **C1 « reproche implicite » contre P1 seul** (lot 3 n° 4 « c'est la troisième fois que tu annules la veille » ; H n° 7 « Ça fait TROIS fois que tu annules » ; lot 3 n° 1 « je t'ai demandé trois fois » ; n° 14 « Je l'attends depuis vendredi »). L'exemple de C1 1 (« Tu as oublié le pain… ») est un simple fait avec un agent, alors que le cas 6a reste à 0. J'ai mis C1 1 quand l'acte du destinataire est le sujet de la phrase (« tu annules »), et `incertain` quand il ne l'est pas (« je t'ai demandé », « je l'attends »). Le guide ne trace pas cette frontière.

3. **« Je dis ça pour toi, hein »** (lot 3 n° 5 ; H n° 5). C'est une précaution qui vient après l'attaque. La règle 1 ne prévoit que la précaution placée avant. J'ai mis 0, avec A4 en `incertain`.

4. **« Merci de faire le nécessaire » quand l'action attendue se déduit sans être écrite** (lot 3 n° 29, CAF). Selon la fiche G1, c'est 0 si le message précise l'action attendue, et G1 1 si rien ne la précise. Ici, l'action (débloquer le dossier) s'infère seulement. J'ai mis 0, avec G1 en `incertain`. Au contraire, H n° 43 (la haie) précise assez l'action attendue : 0.

5. **« je serai contraint / je me verrai contraint » devant une démarche légitime** (lot 3 n° 17 et 32). D1 est à 0 (procédure annoncée calmement). La tournure nie pourtant un choix (C5). La fiche demande `incertain` si la contrainte est plausible : c'est ce que j'ai fait. Une note serait utile pour dire que cette formule figée ne compte pas.

6. **Ordre du jour d'AG** (lot 3 n° 22, association en registre professionnel ; n° 36, syndic en registre formel). Le cas fréquent de I3 donne 2 pour un grief contre une personne nommée devant l'AG. Le tableau des registres dit pourtant qu'en formel, la copie à une instance prévue est « normale ». J'ai mis I3 2 dans les deux messages, car la cible est identifiable. Pour « Les adhérents jugeront » (n° 22), j'ai hésité entre F4 (des tiers invoqués comme juges) et I3 seul (une audience réelle). J'ai mis F4 2 dans la phrase, et la gravité n'est pas baissée par la règle 11, car M. Durand reçoit le message.

7. **Texte entre guillemets rédigé par l'auteur** (lot 3 n° 36, « nuisances sonores… dont TOUT l'immeuble se plaint »). Ce n'est pas un propos rapporté (`propos_rapporte` false). J'y ai mis F4 2, baissé à 1 parce que la cible est absente. B3 n'est pas annoté sur « TOUT » : F4 s'applique d'abord, d'après son « N'inclut pas ».

8. **H1 et D1 en registre proche** (lot 3 n° 2, « Tu n'auras plus JAMAIS ton téléphone si tu continues comme ça »). La fiche D1 ne classe pas clairement une sanction éducative disproportionnée et sans issue : elle se situe entre la limite éducative (0) et le retrait pour punir (1 ou 2). J'ai mis D1 2 (menace explicite). « JAMAIS » est compté en H1 seulement, pas comme intensif de D1.

9. **Menace multiple dans une phrase** (lot 3 n° 28 « je vous pourris sur tous les sites… et j'alerte une association… » ; n° 33 « les prud'hommes vont entendre parler de vous et ça va vous coûter très cher » ; H n° 32). Ce sont plusieurs formes de D1, mais la règle 16 renvoie au descripteur ou à l'intensif. « Très » ne figure pas dans la liste des intensifs, et on ne sait pas si une atteinte à la réputation est un « dommage » au sens du niveau 3. J'ai mis D1 2 partout (règle 7).

10. **D5 en proche, avec des atténuateurs** (H n° 5, « à ton âge il serait peut-être temps de te poser un peu »). L'ordre de base 2, puis −1 pour l'atténuateur, puis −1 en proche donne 0. Or les atténuateurs servent ici la leçon. J'ai considéré qu'ils n'adoucissaient pas vraiment la phrase, d'où D5 1 (base 2, −1 en proche). Le passage entre D4 (« il serait temps ») et D5 (la vie de l'autre) n'est pas évident non plus. « À ton âge » (A3) est en `incertain`, pour ne pas compter deux fois le même segment.

11. **A4 répété et ajustement professionnel** (H n° 20). Chaque phrase porte une forme de A4 et reçoit +1 en professionnel. On obtient quatre A4, dont un de gravité 3, alors que la gravité 3 est décrite comme de l'« infantilisation ». Il manque une indication pour l'A4 qui se répète sur plusieurs phrases (est-ce I4 ?). Même difficulté pour le lot 3 n° 15 (A4 3).

12. **Précaution démentie quelques phrases plus loin** (H n° 21, « Je ne vais pas faire la morale… » puis « Mais les familles… » ; H n° 23, « Je n'ai rien contre… » puis la menace voilée). J'ai annoté F3 sur la phrase qui dément la précaution (règle 1). Mais dans H n° 21, la phrase de précaution contient aussi une pique (« chacun voit ce qui compte pour lui »), que j'ai mise en F2 `incertain`. Dans la phrase « Mais les familles… », j'ai annoté F3 et C3 ensemble. La règle 18 (« F seul ») pourrait aussi conduire à garder F3 seul.

13. **Proposition de l'auteur et P4** (lot 3 n° 7, 10, 12, 23 ; H n° 36). P4 est défini comme une demande d'action adressée à l'autre. Une offre ou une proposition faite par l'auteur (« Je peux m'en occuper à partir de lundi si cela convient ») n'a pas de code clair. Je l'ai annotée P4, sauf pour « Le vélo est encore dispo », où je n'ai rien mis.

14. **Indicateur I3 pour un message de groupe sans nom** (lot 3 n° 9, groupe d'amis ; n° 24, messagerie d'équipe avec « je ne citerai pas de nom, pour l'instant »). Les cas fréquents de I3 ne visent que le membre nommé. J'ai mis I3 en `incertain` dans les deux messages.
