# Nettoyage v2 et augmentation de données : conception

Rédigé le 21 décembre 2026. Les choix marqués *(choix de Claude)* sont des propositions que le porteur peut corriger. Les autres ont été décidés par lui dans la conversation.

## Intention

Le premier modèle léger ([entrainement/README.md](../../../entrainement/README.md)) est une base de comparaison. Avant de s'attaquer à ses défauts d'apprentissage, et notamment aux 28 % de fausses alertes, le porteur veut remettre l'amont en état. Il s'agit de deux choses :

- un **nettoyage du texte** modernisé, à partir de son article de 2021 ([Medium](https://thibaut-deveraux.medium.com/how-to-create-a-bag-of-words-embedding-in-r-e609095ebf53), code R dans [funnyr/cleaners.R](https://github.com/thibaut-d/funnyr/blob/master/cleaners.R)), adapté au français, aux phrases courtes et à la parité Python/JS ;
- une **augmentation de données** qui s'appuie sur ce que la recherche montre pour les modèles légers.

Les problèmes d'apprentissage seront traités ensuite, une fois l'amont fait correctement. Selon le porteur, l'augmentation aide les modèles légers, mais pas les LLM ni BERT.

### Ce que dit la recherche (synthèse du 21 décembre)

- Les gains d'EDA (Wei et Zou, 2019) et d'AEDA (Karimi et al., 2021) ont été mesurés sur des réseaux de neurones. Sur des modèles pré-entraînés, ils sont nuls (Longpre et al., 2020). Pour un sac de mots, les preuves directes sont faibles. Seules les opérations qui font entrer des mots nouveaux, comme les synonymes, peuvent jouer.
- Les **exemples contrefactuels**, c'est-à-dire des paires minimales qui changent l'étiquette en modifiant le moins possible le texte, réduisent la dépendance d'un sac de mots aux corrélations parasites (Kaushik et al., 2020). Ils n'aident que sur les indices réellement modifiés (Joshi et He, 2021).
- Un LLM ne dépasse les méthodes mécaniques qu'en dessous d'environ 20 exemples par étiquette (comparaison de 2024). La paraphrase libre et la rétro-traduction effacent l'indice qui porte l'étiquette.
- Il ne faut pas retirer les mots vides pour l'analyse d'opinion (Saif et al., 2014). Les n-grammes de lettres font double emploi avec la racinisation.
- Avec 60 messages de validation, un gain de quelques points ne se voit pas. Il faut une validation croisée répétée, découpée par message, et une comparaison appariée.

## Objectifs

1. **Prétraitement v2**, à l'identique en Python et en JavaScript (`PRETRAITEMENT_VERSION = 2`) :
   - lettres étirées : chaque suite de trois lettres identiques ou plus est ramenée à une seule lettre pour former le mot (« nooon » donne « non », « trèèès » donne « tres »). Le trait `t:etire` reste. *(choix de Claude : aucun mot français n'a trois lettres identiques de suite, mais certains mots en perdent une, comme « alllez » qui donne « alez » ; c'est accepté.)*
   - émojis et émoticônes : chacun devient un jeton de classe (`e:colere`, `e:tristesse`, `e:rire`, `e:sourire`, `e:agacement`, `e:affection`, `e:autre`), au lieu d'être supprimé. Les émoticônes courantes (`:)`, `:(`, `:/`, `;)`, `xD`, `^^`, `:-)`, `:'(`) sont couvertes ;
   - argot et abréviations : un petit lexique écrit pour le projet remplace la forme abrégée par la forme standard avant le découpage en mots. Il couvre par exemple tjrs, tjs, jms, pk, pq, bcp, stp, svp, tkt, jsp, slt, dsl, cad, qqn, qqch, rdv, mdr, ptdr et lol. Les rires deviennent le jeton `e:rire`. **« tjrs » doit donner « toujours » et « jms » doit donner « jamais »**, car ces mots sont des indices de critères ;
   - jetons de remplacement :
     - prénoms → `<prenom>` ;
     - nombres → `<nombre>` ;
     - heures (« 17 h », « 17h30 », « 8 heures ») → `<heure>` ;
     - dates (« 12/03 », « le 3 mars ») → `<date>` ;
     - sommes (« 20 € », « 20 euros ») → `<somme>`.
   - Le reste ne change pas : NFC, apostrophes, espaces explicites, minuscules et accents retirés pour les mots, élisions, traits typographiques, registre, bigrammes et trigrammes de lettres.
2. **Augmentation par règles**, pour l'entraînement seulement :
   - synonymes de mots neutres, tirés d'un dictionnaire écrit pour le projet ;
   - liste de mots protégés, jamais remplacés ni supprimés : les indices des critères, comme toujours, jamais, encore, tu es, je me sens, exprès, si tu ;
   - on garde la suppression aléatoire et les fautes de frappe, avec la protection actuelle de H1. Le changement de prénom disparaît, puisque les prénoms deviennent `<prenom>`.
3. **Augmentation par LLM**, pour l'entraînement seulement, selon l'option mixte choisie par le porteur :
   - **nouveaux positifs (étiquette conservée)**. Pour chaque phrase qui porte un critère rare, un rédacteur LLM écrit des variantes. La consigne est de garder l'élément problématique, de changer le contexte et les mots autour, et de rester dans le même registre. Le rédacteur renvoie aussi l'**indice** qu'il a gardé. Les étiquettes sont héritées de la phrase d'origine. Une règle vérifie que l'indice figure bien dans la variante ;
   - **paires minimales (étiquette changée)**. Le rédacteur modifie le moins possible une phrase pour faire disparaître un critère, en gardant si possible le mot piège (« Tu as encore oublié ! » devient « Tu as encore ma perceuse ? »). Il peut aussi faire l'inverse : rendre problématique une phrase anodine. Chaque phrase produite est **réannotée en double** par Claude Opus et Claude Sonnet avec le guide, comme la base v1, puis fusionnée par consensus.
4. **Mesure par validation croisée** : 5 plis × 5 répétitions, découpés par message, sur les messages d'entraînement et de validation réunis (540 messages). La comparaison est appariée : chaque variante est évaluée sur les mêmes plis que la référence.
5. **Rapport** dans `entrainement/README.md` : ce que chaque élément apporte, avec son intervalle, le modèle exporté, puis une seule mesure sur le test gelé à la fin.

## Non-objectifs

- Les fausses alertes, un trait « citation » pour les propos rapportés, le réglage des seuils et des hyperparamètres : on les traitera dans le chantier suivant.
- Les essais sur les traits : TF-IDF, normalisation L2, trigrammes de mots, n-grammes de lettres plus longs, pénalité L1, NB-SVM. Les traits restent ceux de la v1, seul le nettoyage change.
- La relecture humaine des variantes : elle est renvoyée à l'outil de relecture collaborative, comme pour la base.
- La démo (Web Worker, conseils) : seule la parité doit suivre.

## Anti-objectifs

- Envoyer au LLM un message du test gelé ou un brouillon d'utilisateur.
- Laisser une variante dans un autre pli que son message d'origine : le gain mesuré serait faux.
- Une paraphrase qui efface l'indice tout en gardant l'étiquette.
- Un prétraitement JavaScript qui diverge de Python sans qu'un test le voie.
- Garder une augmentation par défaut alors qu'elle ne fait pas mieux que la référence ([evaluation.md](../../evaluation.md) §2).
- Retirer les mots vides, raciniser, insérer de la ponctuation au hasard (AEDA) ou corriger l'orthographe à l'inférence.

## Approches envisagées

Pour l'étiquetage des phrases produites par le LLM :

1. **Étiquettes héritées de la consigne, contrôlées automatiquement** pour toutes les phrases. C'est peu coûteux, mais une paire minimale serait supposée anodine sans vérification selon le guide.
2. **Tout réannoter en double.** Les étiquettes sont aussi fiables que celles de la base, mais cela demande environ deux fois plus d'appels, et l'on paie la vérification là où le risque est faible.
3. **Mixte : héritage pour les variantes qui gardent l'indice, double annotation pour les paires minimales.** *Retenue par le porteur.* La vérification porte là où l'étiquette risque d'être fausse.

Pour la source des phrases, le porteur a retenu **les règles et le LLM, mesurés séparément**. Les règles servent de référence gratuite, et le LLM ne reste que s'il fait mieux. Il a aussi retenu la **validation croisée par message**.

## Ce qui est décidé

### Prétraitement v2

- Les lexiques (émojis, argot, prénoms) sont des fichiers de données partagés, lus par Python et intégrés au fichier JS. La parité porte aussi sur eux. *(choix de Claude)*
- **Prénoms** : une liste fermée de prénoms courants, tirée du fichier des prénoms de l'INSEE (Licence Ouverte), dont on retire les prénoms qui sont aussi des mots courants (Rose, Pierre, Claire, Marine, Victoire, Olive…). On ne cherche pas à reconnaître un prénom à sa majuscule. *(choix de Claude)*
- **Budget de taille** : le modèle et les lexiques réunis doivent rester sous 1 Mo compressé, la cible du cahier des charges. *(choix de Claude)*
- La page de parité gagne des cas pour chaque nouvelle règle : émojis, émoticônes, argot, étirements, prénoms, nombres, heures, dates, sommes, et leurs pièges (« 3 h » contre « 3 heureux », « Rose » en tête de phrase, « c » isolé non remplacé).

### Augmentation par règles

- Dictionnaire de synonymes et liste protégée écrits pour le projet, de quelques centaines d'entrées *(choix de Claude)*. Les listes sous droits (CNVC, FEEL, NRC) ne sont pas copiées.
- Les variantes sont produites à la volée, avec une graine fixe, comme le lot C actuel.
- **Volume** : on garde le schéma du lot C, c'est-à-dire une variante par phrase d'entraînement. Les phrases porteuses d'un critère rare reçoivent en plus **trois variantes**, autant que les nouveaux positifs LLM, pour que la comparaison entre règles et LLM porte sur la source et non sur le volume. La duplication du lot B n'est plus utilisée. *(choix de Claude)*

### Augmentation par LLM

- **Production** : des agents Claude Sonnet dans la session, comme pour la rédaction de la base v1 ; double annotation par Claude Opus et Claude Sonnet avec le guide complet, sur une copie sans les champs qui trahissent la consigne ([copie_annotateurs.py](../../../outils/copie_annotateurs.py)).
- **Sources** : uniquement les phrases des 540 messages d'entraînement et de validation. On les produit une fois pour toutes. À chaque pli, on n'utilise que les variantes des messages d'entraînement de ce pli.
- **Nouveaux positifs** : ils s'ajoutent aux phrases d'origine sans duplication. Ils visent les 18 critères qui ont moins de 30 occurrences hors test (C5, B5, E3, A5, F3, B4, C2, E1, D5, H2, C3, A2, C4, D4, E2, G1, H1, F4). Trois variantes par phrase porteuse *(choix de Claude)*. Chaque variante hérite de **toutes** les étiquettes de sa phrase d'origine, et la consigne demande de garder tous les éléments problématiques.
- **Paires minimales** : 400 phrases environ *(choix de Claude)*, réparties sur les critères et sur les mots pièges relevés dans le rapport du modèle v1 (encore, toujours, tu es, demandes simples, limites fermes). Pour l'annotation, la phrase modifiée est remise à sa place dans son message d'origine. Les annotateurs voient donc le registre, la relation et la situation, comme pour la base, et annotent tout le message dans le format habituel. On ne retient que l'annotation de la phrase modifiée. Les autres phrases servent de contrôle d'accord avec le consensus de la base. *(choix de Claude)* Après la double annotation, on garde toute phrase dont les deux annotateurs s'accordent, **avec les étiquettes du consensus, même si elles ne correspondent pas à celles visées**. On écarte les désaccords et les phrases à relire.
- **Pilote** : avant la production complète, un essai sur 3 critères rares et 50 paires. On s'arrête ensuite pour montrer au porteur des exemples et les taux de rejet. Il décide de la suite.
- **Contrôles automatiques**, avant de garder une phrase :
  - l'indice déclaré figure dans le texte (nouveaux positifs) ;
  - la phrase n'est pas un quasi-doublon de sa source ni d'une autre variante ;
  - elle n'est pas voisine d'une phrase du test, mesuré par la similarité des traits, sans utiliser les étiquettes du test ;
  - elle respecte le registre et la longueur d'une phrase.
- **Traçabilité**, dans `donnees/v1/augmentation/` : un JSONL par type. Chaque ligne indique le message et la phrase d'origine, le type, l'indice, le texte, les étiquettes, et pour les paires les annotations des deux annotateurs. Elle indique aussi le résultat des contrôles, le modèle, la version de la consigne et la date. Les consignes sont versionnées dans le dépôt. Le coût est noté quand il est connu, en tokens ou en nombre d'appels.

### Mesure

- 5 plis × 5 répétitions, découpés par message, avec les mêmes découpages pour toutes les variantes. Le test gelé n'en fait jamais partie.
- Mêmes réglages pour toutes les variantes : C = 0,3, fréquence minimale de 2, seuils fixés à 0,5 *(choix de Claude : on compare l'amont à apprentissage égal ; le réglage viendra au chantier suivant)*.
- Mesures par pli :
  - l'objectif actuel, moyenne du F1 rouge et du F1 macro des familles ;
  - le F1 de chaque critère rare ;
  - les fausses alertes sur les messages sans problème.
- Comparaison appariée avec la référence par le test t rééchantillonné corrigé de Nadeau et Bengio, et un intervalle à 90 %.
- Les têtes d'un pli sont choisies sur ses phrases **d'origine**, avant augmentation, avec le seuil actuel de 5 positifs. Toutes les variantes ont donc les mêmes têtes dans un pli donné. Le F1 d'un critère rare n'est rapporté que sur les plis où sa tête existe. *(choix de Claude)*
- Variantes comparées :
  - R0, prétraitement v1 sans augmentation (le lot A actuel) ;
  - N, prétraitement v2 ;
  - N + règles ;
  - N + positifs LLM ;
  - N + paires LLM ;
  - N + tout.
- N est comparé à R0. Chaque augmentation est comparée à N, une à la fois, puis N + tout est comparé à N. Si N est rejeté, les augmentations sont mesurées sur le prétraitement v1. *(choix de Claude)*
- **Règles de décision** :
  - le nettoyage v2 est gardé s'il n'est pas moins bon que R0, c'est-à-dire si la borne basse de l'intervalle est au-dessus de −0,01, parce qu'il vise d'abord la robustesse face à de vrais messages, absents de la base *(choix de Claude)* ;
  - chaque augmentation est jugée sur ce qu'elle vise, avec un intervalle entièrement du bon côté de zéro : le F1 moyen des critères rares pour les positifs LLM, les fausses alertes pour les paires minimales, l'objectif actuel pour les règles ;
  - garde-fou commun : l'objectif actuel ne doit pas baisser de plus de 0,01 ;
  - les critères pris un par un sont affichés, mais ne servent pas à décider.

### Fin du chantier

On réentraîne sur les 540 messages avec les éléments gardés, on exporte, on vérifie la parité, puis on fait une mesure unique sur le test gelé. Le rapport et le README racine sont mis à jour.

## Ce que les pilotes ont changé

Les essais du 21 décembre ([pilote](../../../donnees/v1/augmentation/pilote/consignes.md), [pilote 2](../../../donnees/v1/augmentation/pilote-2/consignes.md), [essai 3](../../../donnees/v1/augmentation/pilote-3/consignes.md)) modifient les points suivants. En cas de contradiction avec le reste du document, cette section l'emporte.

- **Annotation des phrases isolées.** Remettre la phrase modifiée dans son message poussait à la réécrire entièrement. Les phrases produites sont annotées seules, comme le modèle les voit.
- **Paires écrites à partir de l'anodin.** Rendre anodine une phrase à problème donnait un français bancal. Le rédacteur écrit d'abord une phrase anodine avec le mot piège, puis en change quelques mots. Au moins 60 % des mots sont conservés.
- **Second annotateur.** Un classifieur de sécurité a arrêté l'annotation par Opus lors du premier pilote. Les résultats des pilotes reposent sur Sonnet seul. Aucune paire n'est retenue sans un second avis.
- **Critères dépendants du contexte.** E3 (réponse à côté) n'existe que par rapport à la question posée. Ses variantes sont produites mais écartées de l'entraînement. Un contrôle à l'aveugle de 84 variantes a conduit à écarter aussi C4 (critère retrouvé 2 fois sur 6) et E2 (3 fois sur 6). Il reste 696 variantes pour 15 critères rares. Leurs étiquettes sont bruitées : le critère visé est retrouvé dans 65 cas sur 84, l'ensemble exact des critères dans 43.
- **Sources des positifs** : phrases d'au moins 8 mots.

## Paires minimales : règle du 22 décembre

Fixée avant la production des paires. Le porteur a abandonné le second avis humain : un avis personnel isolé ne valide pas une étiquette définie par un guide.

- Environ 200 paires, écrites à partir d'une phrase anodine et annotées à l'aveugle par Claude Sonnet avec le guide.
- Une paire est retenue si la phrase anodine ne porte aucun critère, si l'autre porte le critère visé, si aucune des deux n'est jugée peu naturelle et si elles ne sont voisines d'aucune phrase de la base. Les étiquettes sont celles de Sonnet.
- Les paires ne viennent d'aucun message de la base : elles entrent dans l'apprentissage de tous les plis, jamais dans l'évaluation.
- Référence : `N+llm`, le modèle en place. Variante : `N+llm+paires`, sur les mêmes 25 plis et avec les mêmes réglages.
- Les paires sont gardées si l'intervalle à 90 % de l'écart de fausses alertes est entièrement négatif et si l'objectif ne baisse pas de plus de 0,01 en moyenne.
- Le test gelé n'est pas remesuré dans cette étape : il a déjà servi pour la version 2.

## Confirmation par la tête rouge : règle du 22 décembre

Les paires n'ont pas été retenues. Une analyse sur 5 des 25 plis montre que près de la moitié des fausses alertes viennent d'un critère ou d'une famille qui se déclenche alors que la tête rouge dit non. Le porteur préfère un outil discret à un outil complet, en acceptant une perte de rappel d'environ 8 points.

- Un critère ou une famille de A à F ou H n'est affiché que si la tête rouge atteint son seuil. La famille G, qui a sa propre teinte, et les atouts ne changent pas.
- Mesure sur les 25 plis, avec le même modèle `N+llm`. La règle est adoptée si l'intervalle à 90 % de l'écart de fausses alertes est entièrement négatif et si le rappel rouge ne perd pas plus de 0,10 en moyenne.
- L'objectif et le F1 des critères rares sont rapportés, sans servir à décider.
- Le modèle n'est pas réentraîné et le test gelé n'est pas remesuré.

## Citations : règle du 22 décembre

La taxonomie (règle 4) n'attribue pas à l'auteur un propos rapporté. La base ne contient presque pas de cas : 3 phrases marquées sur 2 247 hors test, dont aucune avec guillemets. On écrit donc une règle, sans apprentissage.

- **Portée** : le texte entre guillemets est retiré de l'analyse quand un verbe de parole l'introduit ou le suit, sauf si c'est l'auteur qui parle (« je te dis : « … » »). Le reste de la phrase est analysé normalement.
- **Hors portée** : le discours indirect (« il dit que je suis nul »), les guillemets d'ironie ou de distance, une citation coupée en plusieurs phrases.
- **Vérification** : 50 phrases écrites par un agent qui ne connaît pas la règle, lues après son écriture : 20 citations blessantes dans une phrase anodine, 20 pièges où l'auteur est lui-même problématique malgré des guillemets, 10 cas de discours indirect pour information.
- **Premier essai, refusé** : de 18 à 11 citations colorées à tort, au lieu de 9 au plus. La liste de verbes était trop courte.
- **Seconde version** : une citation d'au moins 4 mots est retirée, avec ou sans verbe de parole, sauf si c'est l'auteur qui parle. Une citation plus courte n'est retirée qu'avec un verbe de parole, car les guillemets d'ironie sont presque toujours courts. Mêmes critères, sur 50 phrases nouvelles.
- **Adoption** : les fausses alertes sur les 20 citations sont au moins divisées par deux, au plus une détection est perdue sur les 20 pièges, et sur les 25 plis l'objectif ne baisse pas de plus de 0,005 en moyenne et les fausses alertes n'augmentent pas.

## Ce qui est laissé au réalisateur

- Le contenu exact des lexiques, du dictionnaire de synonymes et de la liste protégée, en respectant les principes ci-dessus.
- La formulation des consignes de rédaction, le découpage en lots d'agents et la mise en page du rapport.
- Les seuils des contrôles automatiques (quasi-doublon, voisinage du test, longueur).
- L'organisation du code, en gardant la bibliothèque standard pour le prétraitement, l'augmentation et l'inférence.
