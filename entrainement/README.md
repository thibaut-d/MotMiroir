# Modèle léger

30 décembre 2026, version 11. Le modèle est entraîné sur la [base v1](../donnees/v1/README.md), hors test gelé (540 messages), sur 696 variantes écrites par LLM, sur 9 844 phrases d'un corpus de 2021 gardé hors de Git, et sur 21 464 phrases écrites pour corriger ses erreurs. Conceptions : [nettoyage et augmentation](../docs/superpowers/specs/2026-12-21-nettoyage-augmentation-design.md), [corpus de 2021](../docs/superpowers/specs/2026-12-22-corpus-historique-design.md) , [complément de la base](../docs/superpowers/specs/2026-12-23-complement-base-design.md), [nommer le problème](../docs/superpowers/specs/2026-12-23-nommer-experience-propositions-design.md), [vocabulaire et classes](../docs/superpowers/specs/2026-12-23-vocabulaire-design.md), [base de test de référence](../docs/superpowers/specs/2026-12-24-base-reference-design.md), [diversité](../docs/superpowers/specs/2026-12-24-diversite-design.md), [phrases longues](../docs/superpowers/specs/2026-12-24-phrases-longues-design.md), [indices](../docs/superpowers/specs/2026-12-24-indices-design.md), [français parlé](../docs/superpowers/specs/2026-12-26-familier-design.md), [compliments](../docs/superpowers/specs/2026-12-26-compliments-design.md), [destinataire et jugements](../docs/superpowers/specs/2026-12-28-destinataire-jugements-design.md), [liste d'injures](../docs/superpowers/specs/2026-12-29-lexique-injures-design.md), [saisies courtes](../docs/superpowers/specs/2026-12-29-saisies-courtes-2-design.md), [seuil sans destinataire](../docs/superpowers/specs/2026-12-29-seuil-non-precise-design.md), [éloges](../docs/superpowers/specs/2026-12-29-eloges-design.md), [images](../docs/superpowers/specs/2026-12-30-images-apprises-design.md) et [constats](../docs/superpowers/specs/2026-12-30-constats-toujours-design.md). Les versions précédentes sont dans l'historique Git.

**En bref.** Un modèle de type sac de mots tourne dans le navigateur. Il pèse 1,6 Mo compressé et analyse une phrase en 0,5 ms. Ses sorties sont identiques en Python et en JavaScript. En validation croisée, le modèle repère 79 % des phrases à colorer et colore à tort 5 % des phrases des messages sans problème, contre 73 % et 8 % pour la version 2. Ce n'est pas encore un outil utilisable.

## Version 11 : images, « toujours » et « jamais » sans reproche

Variante **s7**, adoptée par exception le 30 décembre 2026, sur décision du porteur.

- **Apprentissage :** 936 phrases de plus. 599 images élogieuses ou négatives aux mêmes débuts de phrase, avec un poids multiplié par 4 ; 77 généralisations sans jugement et 260 constats, habitudes et phrases gentilles en « toujours » et « jamais », à poids normal.
- **Liste d'éloges :** elle contient aussi des images (« puits de science »), et tolère la question « tu es (image) ? ».
- **Réglages :** couleur 0,502, ou 0,40 quand le destinataire n'est pas précisé ; raisons 0,36.

| | Version 10 | Version 11 |
|---|---|---|
| **Contrôle neuf, sans destinataire** : constats sans reproche colorés | 24 sur 114 | **18 sur 114** |
| Éloges imagés colorés | 18 sur 68 | **10 sur 68** |
| Généralisations reprochées colorées | **60 sur 67** | 58 sur 67 |
| Images négatives colorées | 47 sur 64 | **51 sur 64** |
| **Base de référence, sans destinataire** : problèmes colorés | **946 sur 1 096** | 938 sur 1 096 |
| Problèmes bien nommés | **697 sur 1 096** | 684 sur 1 096 |
| Phrases anodines colorées | **188 sur 1 244** | 200 sur 1 244 |
| **Base de référence, destinataire donné** : problèmes colorés | **900 sur 1 096** | 884 sur 1 096 |
| Problèmes bien nommés | **685 sur 1 096** | 670 sur 1 096 |
| Phrases anodines colorées | 152 sur 1 244 | 152 sur 1 244 |
| **Phrases longues, sans destinataire** : problèmes colorés | **171 sur 228** | 164 sur 228 |

- **Ne passe pas la règle.** Condition 5 manquée dans un volet : phrases longues sans destinataire, 164 problèmes repérés pour 167 demandés.
- **Défauts gardés :** phrases gentilles en « à chaque fois » ou « toujours », images jamais apprises ; « l'enthousiasme d'une serpillière » est blanchi à tort par la liste d'éloges.
- **Essai précédent :** s6, sans les constats et avec les généralisations à poids fort, colorait « Le bus arrive toujours en retard. ». Adoption suspendue avant la mise en ligne.
- **Limite de la mesure :** saisies écrites et étiquetées par des LLM.

## Version 10 : compliments et rejets courts

Variante **s5**, adoptée par exception le 29 décembre 2026, sur décision du porteur.

- **Apprentissage :** 398 phrases très courtes de plus, compliments et rejets, avec un poids multiplié par 12.
- **Liste d'éloges :** une règle appliquée après le modèle ([eloges.py](eloges.py), [eloges.json](eloges.json)). Elle lève l'alerte sur une phrase courte et élogieuse, jamais sur une injure de la liste.
- **Réglages :** couleur 0,488, ou 0,40 quand le destinataire n'est pas précisé ; raisons 0,35.

| | Version 9 | Version 10 |
|---|---|---|
| **Contrôle neuf, sans destinataire** : innocentes colorées | 57 sur 185 | **38 sur 185** |
| dont compliments | 42 sur 110 | **26 sur 110** |
| Rejets et jugements colorés | 50 sur 56 | **52 sur 56** |
| Faux compliments colorés | **101 sur 129** | 96 sur 129 |
| **Base de référence, sans destinataire** : problèmes colorés | 949 sur 1 096 | 946 sur 1 096 |
| Problèmes bien nommés | **718 sur 1 096** | 697 sur 1 096 |
| Phrases anodines colorées | 189 sur 1 244 | 188 sur 1 244 |
| **Base de référence, destinataire donné** : problèmes colorés | 910 sur 1 096 | 900 sur 1 096 |
| Problèmes bien nommés | 696 sur 1 096 | 685 sur 1 096 |
| Phrases anodines colorées | 147 sur 1 244 | 152 sur 1 244 |

- **Ne passe pas la règle.** Trois conditions manquées : innocentes (20,5 % pour 10 % permis, et moins de la moitié de baisse), faux compliments (5 de moins pour 3 permis), français parlé (5 anodines colorées de plus sur 208, pour 2 permises).
- **Défauts gardés :** compliments qui racontent un fait, ironie, phrases de 1 à 6 mots (3,5 points de rappel en moins dans les plis, sans la liste d'injures).
- **Limite de la mesure :** saisies écrites et étiquetées par des LLM ; l'étiqueteur connaissait le thème. La liste n'a corrigé que 3 innocentes ; le reste du gain vient du poids.

## Version 9 : messages très courts, insultes et destinataire non précisé

Variante **s3**, adoptée par exception le 29 décembre 2026, sur décision du porteur.

- **Apprentissage :** chaque phrase est apprise avec et sans son destinataire. 2 419 phrases de plus : 996 sur les jugements, 1 423 saisies très courtes et leurs voisines.
- **Liste d'injures :** une règle appliquée après le modèle ([injures.py](injures.py), [injures.json](injures.json)).
- **Réglages :** couleur 0,467, ou 0,40 quand le destinataire n'est pas précisé ; raisons 0,35.

| | Version 8 | Version 9 |
|---|---|---|
| **Contrôle neuf, sans destinataire** : désagréables colorées | 138 sur 164 | **148 sur 164** |
| Insultes et jurons bien nommés | 12 sur 46 | **36 sur 46** |
| Innocentes colorées | 47 sur 213 | **16 sur 213** |
| **Base de référence, sans destinataire** : problèmes colorés | **1 000 sur 1 096** | 949 sur 1 096 |
| Problèmes bien nommés | 592 sur 1 096 | **718 sur 1 096** |
| Phrases anodines colorées | 305 sur 1 244 | **189 sur 1 244** |
| **Base de référence, destinataire donné** : problèmes colorés | 907 sur 1 096 | 910 sur 1 096 |
| Problèmes bien nommés | 684 sur 1 096 | 696 sur 1 096 |
| Phrases anodines colorées | 150 sur 1 244 | 147 sur 1 244 |
| Critères affichés retenus par l'annotation | 813 sur 1 777 (46 %) | 831 sur 1 758 (47 %) |
| Phrases longues : problèmes colorés, anodines colorées | 161 sur 228, 38 sur 254 | 161 sur 228, 34 sur 254 |

- **Ne passe pas la règle d'origine.** s2 est refusée : désagréables, innocentes, cris et jugements à tort. s3 remplit des conditions plus souples, écrites avant l'ouverture du contrôle ; l'ancienne limite de 5 % d'innocentes colorées est manquée (7,5 %).
- **Défauts gardés :** cris (H1) 3,7 points de moins dans les plis, jurons joyeux colorés 5 fois sur 30, jugements sur la personne ajoutés à tort, raisons affichées moins souvent justes sans destinataire.
- **Le contrôle est favorable à la liste et au lot :** mêmes consignes de rédaction que les précédents, écrites par LLM. Rien n'est mesuré sur de vrais messages.
- **Livraison :** `python -m entrainement.indices adopter DOSSIER`, qui ajoute la liste et le seuil, puis `python -m entrainement.mesure_reference --livre`.

## Version 8 : radicaux, français parlé et compliments

Trois changements :

- **Indices :** le radical des mots, trouvé par des règles, remplace les trigrammes de lettres ; seules les 10 000 paires de radicaux et les 5 000 triples de mots les plus utiles sont gardés.
- **Données :** 1 476 phrases de français parlé et 1 478 phrases sur les compliments, dont 1 112 sincères.
- **Réglages :** C = 1 au lieu de 0,3 ; seuil des raisons calibré à 0,33, comme celui de couleur (0,448).

| | Version 7 | Version 8 |
|---|---|---|
| Problèmes colorés, base de référence | 907 sur 1 096 | 907 sur 1 096 |
| Problèmes bien nommés | 633 sur 1 096 (58 %) | **684 sur 1 096 (62 %)** |
| Phrases anodines colorées | 217 sur 1 244 (17 %) | **150 sur 1 244 (12 %)** |
| Critères affichés retenus par l'annotation | 745 sur 1 708 (44 %) | 813 sur 1 777 (46 %) |
| Phrases longues : problèmes colorés et bien nommés | 161 et 100 sur 228 | 161 et **120** sur 228 |
| Phrases longues : anodines colorées | 40 sur 254 | 38 sur 254 |
| Français parlé : problèmes colorés et bien nommés | 487 et 315 sur 512 | **497** et **343** sur 512 |
| Français parlé : anodines colorées | 82 sur 208 | 76 sur 208 |
| Compliments du contrôle neuf colorés | 108 sur 140 | **45 sur 140** |
| Vrais problèmes de même forme colorés | **48 sur 58** | 44 sur 58 |
| Phrases à colorer repérées, 25 plis | 81,5 % | 80,6 % |
| Fausses alertes, 25 plis | 4,3 % | 4,6 % |
| Phrases de plus de 20 mots, repérées | 84,0 % | 77,1 % |

- **Adoptée malgré la règle, sur décision du porteur :** il fallait au moins 45 vrais problèmes colorés sur 58 dans le contrôle des compliments, il y en a 44. Douze des 14 manqués sont de l'ironie.
- **Destinataire non précisé, réglage par défaut du site :** mesuré après la décision, sur le même contrôle, 66 compliments colorés sur 140 contre 123, et 52 vrais problèmes sur 58 contre 50. « Tu es un ange. » y reste coloré en clair ; il ne l'est plus pour un proche.
- **Baisses dans les plis :** jugements sur la personne (A1) de 96,9 à 90,5 %, capitales et « !!! » (H1) de 61,5 à 57,0 %, et les phrases de plus de 20 mots. Les bases de test ne montrent pas de recul net.
- **Le gain peut être un peu flatteur.** La base de référence décide pour la huitième fois, et les phrases apprises suivent la même méthode que les jeux de test.
- **Anciens contrôles, déjà utilisés, pour information.** Anodines colorées : 26 sur 97 contre 32 pour les phrases de 2021, 39 sur 102 contre 43 pour le français parlé, 18 sur 98 contre 16 pour les questions et longues phrases.
- **Livraison :** `python -m entrainement.indices adopter DOSSIER`, puis `python -m entrainement.mesure_reference --livre`. La commande `finaliser` ci-dessous livre les anciennes variantes, pas celle-ci.

## Version 7 : des phrases longues

1 904 phrases de plus, de 20 à 60 mots, dont 1 191 sans problème. La base de référence ne compte que 18 phrases de plus de 30 mots : un [second jeu](../donnees/v1/reference-longues/), jamais appris, mesure donc les phrases longues. Le seuil de couleur est calibré à 0,435.

| | Version 6 | Version 7 |
|---|---|---|
| Phrases longues : problèmes colorés | 137 sur 228 (60 %) | **161 sur 228 (71 %)** |
| Phrases longues : problèmes bien nommés | 83 sur 228 (36 %) | **100 sur 228 (44 %)** |
| Phrases longues : anodines colorées | 37 sur 254 (15 %) | 40 sur 254 (16 %) |
| Problèmes colorés, base de référence | 890 sur 1 096 | **907 sur 1 096** |
| Problèmes bien nommés | 579 sur 1 096 (53 %) | **633 sur 1 096 (58 %)** |
| Phrases anodines colorées | 213 sur 1 244 (17 %) | 217 sur 1 244 (17 %) |
| Critères affichés retenus par l'annotation | 687 sur 1 687 (41 %) | 745 sur 1 708 (44 %) |
| Mots connus | 10 197 | 10 819 |
| Phrases à colorer repérées, 25 plis | 81,3 % | 81,5 % |
| Fausses alertes, 25 plis | 4,3 % | 4,3 % |
| Phrases de plus de 20 mots, repérées | 77,9 % | 84,0 % |

- **Le gain peut être un peu flatteur.** Les phrases apprises et celles du second jeu suivent les mêmes consignes, sur d'autres sujets. La base de référence décide pour la troisième fois.
- **Anciens contrôles, déjà utilisés, pour information.** Un peu plus de problèmes colorés : 426 sur 444, contre 423. Mais aussi plus d'anodines colorées : 43 sur 102 contre 37 pour le français parlé, 32 sur 97 contre 31 pour les phrases de 2021, 16 sur 98 contre 15 pour les questions et longues phrases.
- **Baisses dans les plis, non confirmées par la base de référence :** menace (D1) −3,5 points et F2 −3,1.
- **Poids :** 1,5 Mo compressé. Aucune limite n'est fixée : quelques secondes de chargement sont acceptables.
- **Livraison :** `python -m entrainement.mesure_vocabulaire --adopter`, puis `python -m entrainement.mesure_reference --livre`, qui écrit [mesure-livre.json](mesure-livre.json), cité par le site.

## Version 6 : des phrases ordinaires et variées

2 876 phrases de plus, dont 2 348 sans problème, sur des sujets et avec des mots tirés à part de ceux de la base de référence. Le seuil de couleur est calibré à 0,428.

| | Version 5 | Version 6 |
|---|---|---|
| Problèmes colorés, base de référence | 886 sur 1 096 | **890 sur 1 096** |
| Problèmes bien nommés | 496 sur 1 096 (45 %) | **579 sur 1 096 (53 %)** |
| Phrases anodines colorées | 253 sur 1 244 (20 %) | **213 sur 1 244 (17 %)** |
| Critères affichés retenus par l'annotation | 582 sur 1 654 (35 %) | 687 sur 1 687 (41 %) |
| Mots connus | 9 723 | 10 197 |
| Phrases à colorer repérées, 25 plis | 81,4 % | 81,3 % |
| Fausses alertes, 25 plis | 4,5 % | 4,3 % |
| Phrases de plus de 20 mots, repérées | 80,8 % | 77,9 % |

- **Le gain peut être un peu flatteur.** Ces phrases et la base de référence ont été écrites avec la même méthode, et cette base décide pour la deuxième fois.
- **Anciens contrôles, déjà utilisés, pour information.** Plus de problèmes colorés : 423 sur 444, contre 414. Mais aussi plus d'anodines colorées : 31 sur 97 contre 28 pour les phrases de 2021, 15 sur 98 contre 12 pour les questions et longues phrases, 37 sur 102 contre 36 pour le français parlé.
- **Baisses dans les plis, non confirmées par la base de référence :** culpabilisation (C3) −5,0 points, intention prêtée (B2) −4,3, et les phrases de plus de 20 mots.

## Version 5 : plus de vocabulaire, une vraie base de test

3 869 phrases de plus : 2 959 pour les mots qui manquaient, 910 pour les critères en recul. Le seuil de couleur est calibré (0,446). Le choix s'est fait sur une [base de référence](../donnees/v1/reference/consignes.md) de 2 441 phrases jamais apprises, équilibrée entre les 32 critères :

| | Version 4 | Version 5 |
|---|---|---|
| Problèmes colorés, base de référence | 874 sur 1 096 | **886 sur 1 096** |
| Problèmes bien nommés | 432 sur 1 096 (39 %) | **496 sur 1 096 (45 %)** |
| Phrases anodines colorées | 304 sur 1 244 (24 %) | **253 sur 1 244 (20 %)** |
| Critères affichés retenus par l'annotation | 513 sur 1 540 (33 %) | 582 sur 1 654 (35 %) |
| Mots connus | 6 279 | 9 723 |
| Phrases à colorer repérées, 25 plis | 78,5 % | 81,4 % |
| Fausses alertes, 25 plis | 4,4 % | 4,5 % |
| Phrases de plus de 20 mots, repérées | 74,9 % | 80,8 % |

- **Anciens contrôles, déjà utilisés, pour information.** Plus de problèmes colorés : 414 sur 444, contre 398. Mais aussi plus d'anodines colorées : 28 sur 97 contre 21 pour les phrases de 2021, 12 sur 98 contre 11 pour les questions et longues phrases, 36 sur 102 contre 31 pour le français parlé. Ce recul contredit en partie le gain mesuré sur la base de référence.
- **Un seul critère baisse visiblement :** H1 (capitales, « !!! »), 26 repérées sur 39 contre 29. L'écart ne dépasse pas le hasard.
- **Le gain de la validation croisée vient surtout du seuil**, plus bas.

## Version 4 : nommer le problème

1 122 phrases de plus, en français parlé : menaces, insultes, grossièretés, généralisations. Contrôle de 356 phrases, ouvert une seule fois :

| | Version 3 | Version 4 |
|---|---|---|
| Problèmes colorés | 214 sur 254 | **224 sur 254** |
| Problèmes bien nommés | 46 sur 254 (18 %) | **131 sur 254 (52 %)** |
| Insultes bien nommées | 9 sur 59 | **33 sur 59** |
| Critères affichés aussi notés par l'annotateur | 62 sur 135 (46 %) | **156 sur 222 (70 %)** |
| Phrases anodines colorées | 39 sur 102 | **31 sur 102** |
| Phrases à colorer repérées, 25 plis | 77,7 % | 78,5 % |
| Fausses alertes, 25 plis | 4,4 % | 4,4 % |
| Phrases de plus de 20 mots, repérées | 77,6 % | 74,9 % |

- **Une règle assouplie avant l'essai.** Elle permet 4 points de perte sur les grands groupes de phrases et 6 sur les petits, au lieu de 2 et 5. Le recul de 2,7 points sur les longues phrases aurait fait échouer l'ancienne.
- **Un amendement après les jeux de mesure, avant le contrôle.** Les deux premières variantes prenaient « Tu ranges jamais ta chambre. » pour une insulte : les phrases ajoutées ne disaient que « oui ». Elles disent maintenant aussi « non ».
- **Reculs connus.** « Tu es un ange. » passe pour une insulte. « Connard. », seul, n'est pas coloré.
- **Deux taux de fausses alertes.** Les 4,4 % portent sur les messages sans aucun problème. Sur toutes les phrases à ne pas colorer, y compris dans un message tendu, c'est 15 %.
- **Anciens contrôles**, déjà utilisés : 80 sur 90 et 21 sur 97 pour les phrases de 2021, 94 sur 100 et 11 sur 98 pour les questions et longues phrases.

## Après un changement du modèle

La page [cours.html](../app/cours.html) explique ce modèle et cite ses chiffres. Elle est fabriquée, jamais corrigée à la main.

1. `finaliser`, ou `mesure_vocabulaire --adopter` depuis la version 5, calibre le seuil de couleur, puis écrit [livre.json](livre.json) : ce que le modèle livré a appris, source par source, et son calibrage.
2. `python -m outils.extraire_cours` refait les chiffres et les schémas. La commande s'arrête si le texte affirme une chose devenue fausse.
3. Relire et corriger [cours-gabarit.html](../outils/cours-gabarit.html), puis ajouter `--relu`. La commande refuse un nouveau modèle dont la validation croisée ou le contrôle n'ont pas été refaits. La validation croisée reprend les plis déjà mesurés : retirer d'abord ceux de la variante si ses données ont changé.

Les tests échouent tant que ces étapes ne sont pas faites. Ils vérifient aussi les mesures et le schéma de « L'essentiel ». Les autres textes de cette page se relisent à la main.

## Version 3 : des milliers de phrases en plus

| | Version 2 | Version 3 |
|---|---|---|
| Phrases à colorer repérées, 25 plis | 73,2 % | **77,7 %** |
| Fausses alertes, 25 plis | 7,9 % | **4,4 %** |
| Phrases de 6 mots au plus, repérées | | +14 points |
| Phrases de plus de 20 mots, repérées | 79,5 % | 77,6 % |
| Contrôle, phrases de 2021 à problème | 72 sur 90 | **81 sur 90 (90 %)** |
| Contrôle, phrases de 2021 anodines colorées | 43 sur 97 | **23 sur 97 (24 %)** |
| Contrôle, questions et longues phrases à problème | 88 sur 100 | **95 sur 100** |
| Contrôle, questions et longues phrases anodines colorées | 44 sur 98 | **12 sur 98 (12 %)** |

- **Écart à la règle.** La règle demandait 15 % au plus d'anodines de 2021 colorées. Le modèle en colore 24 %. Le porteur l'a adopté quand même, après avoir vu ce résultat, parce qu'il progresse partout ailleurs sans recul au-delà de la tolérance.
- **Cinq essais** ont été comparés sur les mêmes plis, ce qui rend leurs chiffres un peu optimistes. Les contrôles, eux, étaient neufs. Ils ont servi et ne le sont plus.
- **Un recul connu** : « Soit vous le faites taire, soit j'appelle la mairie », coloré par la version 2, ne l'est plus.

Les sections qui suivent décrivent les choix de la version 2, toujours en place, et ses mesures.

## Fonctionnement

- **Prétraitement** ([pretraitement.py](pretraitement.py)) :
  - normalisation Unicode ;
  - apostrophes et guillemets unifiés ;
  - liste d'espaces explicite, commune à Python et à JS ;
  - minuscules et accents retirés pour les mots ;
  - élisions séparées (« l' » puis « autre ») ;
  - lettres étirées réduites (« nooon » donne « non »), sauf les nombres romains ;
  - argot développé (« tjrs » donne « toujours ») ;
  - émojis, émoticônes et rires rangés en sept classes ;
  - prénoms, nombres, heures, dates et sommes remplacés par un jeton.
- **Lexiques** ([lexiques.json](lexiques.json)) : écrits pour le projet, sauf 950 prénoms. Ceux-ci viennent du [fichier des prénoms de l'INSEE](https://www.insee.fr/fr/statistiques/8595130?sommaire=8595113) (naissances de 1900 à 2025, Licence Ouverte) : les 1 000 plus donnés depuis 1940, sans ceux qui sont aussi des mots courants, comme Rose, Pierre ou Marie (« marié »).
- **Traits binaires** :
  - mots, radicaux trouvés par des règles, paires de radicaux et triples de mots (les 10 000 et 5 000 plus utiles) ;
  - registre ;
  - signes typographiques :
    - capitales : un mot de 5 lettres ou plus, un mot courant comme « TU » ou « PAS », ou deux mots de suite (les sigles comme RH ou CAF ne comptent pas) ;
    - ponctuation : « !! », « ?? », « ?! », « ? », « ... » ;
    - lettres étirées, guillemets.
  - 32 838 traits sont retenus.
- **Têtes** : une régression logistique par sortie, pour un total de 48 têtes :
  - la tête « rouge » ;
  - les 8 familles ;
  - les 32 critères ;
  - les 7 atouts.
  - Chaque tête a été entraînée sur au moins 5 phrases positives, avec des poids équilibrés entre classes.
  - Deux seuils sont calibrés à chaque entraînement : celui de la tête « rouge » (0,448 dans le modèle livré) et celui des critères de A à F et H2 (0,33). Les autres valent 0,5.
- **Calibrage du seuil de couleur** ([calibrage.py](calibrage.py)) : après chaque entraînement, la commande de livraison réapprend sur les 25 plis et note chaque phrase de la base avec des modèles qui ne l'ont pas apprise. Il retient le seuil le plus bas qui colore au plus 4,4 % des phrases sans problème. Les jeux de mesure, le contrôle et le test gelé n'y participent pas.
- **Confirmation** : un critère ou une famille de A à F ou H n'est affiché que si la tête rouge atteint son seuil. La famille G, qui a sa propre teinte, et les atouts n'en dépendent pas.
- **Citations** ([citations.py](citations.py)) : un propos rapporté entre guillemets est retiré avant l'analyse. C'est le cas d'une citation d'au moins 4 mots, ou plus courte avec un verbe de parole, sauf si c'est l'auteur qui parle.
- **Score** : les critères retenus prennent leur gravité médiane observée à l'entraînement, puis la [formule du score](../docs/score.md) s'applique. Une phrase que la tête rouge signale sans critère précis reçoit le plancher : rouge clair.
- **H1 (intensité graphique)** : une règle typographique (capitales, ponctuation répétée, « ?! », lettres étirées) ajoute H1 à une phrase que la tête rouge signale déjà. La taxonomie le définit par la graphie. Les signes seuls ne suffisent pas : la taxonomie exclut l'enthousiasme (« Super, merci !! »), les noms et les sigles en capitales. Une phrase sans lettre ni chiffre reçoit toujours un score de 0.
- **Export** : les poids de valeur absolue inférieure à 0,01 sont retirés et les autres arrondis au millième. Les traits sont rangés en liste, leurs numéros en écarts successifs et les poids en millièmes entiers : le fichier pèse 5,4 Mo, soit 1 524 Ko une fois compressé, et 1 527 Ko avec les lexiques. Sans ce rangement, il ferait le double.

## Qu'apportent le nettoyage et l'augmentation ?

**Protocole.** Validation croisée répétée sur les 540 messages hors test : 5 plis, 5 répétitions, découpés par message. Une variante ne sert que si son message d'origine est dans l'apprentissage du pli. Les réglages sont les mêmes partout (C = 0,3, fréquence minimale de 2, seuils à 0,5). Les intervalles sont à 90 %, avec la correction de Nadeau et Bengio. Les règles de décision étaient écrites avant les mesures ([decision.py](decision.py)).

| Variante | Objectif | F1 rouge | F1 familles | F1 critères rares | Fausses alertes |
|---|---|---|---|---|---|
| R0 : nettoyage v1 | 0,575 | 0,718 | 0,433 | 0,273 | 11,7 % |
| N : nettoyage v2 | 0,575 | 0,718 | 0,432 | 0,264 | 12,1 % |
| N + règles | 0,577 | 0,720 | 0,435 | 0,279 | 11,5 % |
| **N + LLM** | 0,582 | 0,721 | 0,444 | **0,354** | 13,3 % |
| N + règles + LLM | 0,584 | 0,721 | 0,446 | 0,372 | 12,9 % |

L'objectif est la moyenne du F1 rouge et du F1 macro des familles. Les critères rares sont les 15 critères de moins de 30 occurrences pour lesquels des variantes ont été gardées.

| Élément | Jugé sur | Écart et intervalle | Décision |
|---|---|---|---|
| Nettoyage v2 | objectif, borne basse > −0,01 | −0,001 [−0,005 ; +0,004] | gardé |
| Règles : mots neutres remplacés, suppressions, fautes | objectif, borne basse > 0 | +0,003 [−0,008 ; +0,013] | écarté |
| Variantes LLM | F1 des critères rares, borne basse > 0 | **+0,090 [+0,027 ; +0,154]** | gardé |

- **Le gain du LLM se limite aux critères rares.** L'objectif global ne bouge pas de façon démontrée : +0,008 [−0,003 ; +0,018]. Les plus fortes hausses concernent A5 et C5. H1 baisse un peu.
- **Les fausses alertes ne baissent pas** : +1,3 point avec le LLM [−1,1 ; +3,7], une hausse ni établie ni exclue. Aucune règle de décision ne les surveillait.
- **Le nettoyage v2 vise de vrais messages**, écrits vite. La base contient très peu d'argot et d'émojis, elle ne peut donc pas en montrer l'intérêt.
- **Le lot C de la version 1 était mal mesuré.** Son vocabulaire venait des seules phrases d'origine : les mots nouveaux des variantes étaient ignorés. La fréquence d'un trait compte maintenant les phrases sources où il apparaît, variantes comprises.
- **Une correction après coup.** La relecture du code a trouvé des défauts de nettoyage (« marié » lu comme un prénom, entre autres). Ils ont été corrigés avant la mesure sur le test, et toute la validation croisée a été refaite avec les mêmes règles : décisions identiques, chiffres presque inchangés.

**Limites des variantes LLM.** Leurs étiquettes sont héritées de la phrase d'origine et bruitées : sur 84 variantes annotées à l'aveugle, le critère visé est retrouvé 65 fois et l'ensemble exact des critères 43 fois. Un seul annotateur, Claude Sonnet, a fait ce contrôle. Base et variantes sont des textes fictifs écrits par LLM.

## Les paires minimales réduisent-elles les fausses alertes ?

22 décembre 2026. 205 paires écrites par LLM à partir d'une phrase anodine (« Tu m'envoies toujours les plans avant le chantier… » / « … après le chantier… »), annotées à l'aveugle par Claude Sonnet, dont [139 retenues](../donnees/v1/augmentation/paires/consignes.md). Même protocole, règle écrite avant la production des paires.

| Écart avec le modèle en place (N + LLM) | Moyenne et intervalle à 90 % |
|---|---|
| Fausses alertes (règle : intervalle entièrement négatif) | −0,7 point [−3,2 ; +1,8] |
| Objectif | +0,003 [−0,006 ; +0,013] |
| F1 des critères rares | +0,022 [−0,003 ; +0,048] |

**Les paires ne sont pas retenues.** Tout va dans le bon sens, mais rien n'est démontré. Le modèle livré ne change pas et le test gelé n'a pas été remesuré.

**D'où viennent les fausses alertes ?** Analyse exploratoire sur une répétition de la validation croisée (524 phrases de messages sans problème, 68 colorées à tort) :
- les mots piégeux n'en expliquent qu'une petite partie : D1 apparaît 8 fois, souvent sur un simple « si », B3 5 fois ;
- **31 des 68 fausses alertes viennent d'un critère ou d'une famille qui se déclenche seul, alors que la tête « rouge » dit non**.

## Exiger la confirmation de la tête rouge

22 décembre 2026. Le porteur préfère un outil discret à un outil complet : trop de soulignements injustifiés feraient perdre confiance. La règle de décision était écrite avant la mesure sur les 25 plis. Le modèle est le même, seul l'affichage change.

| | Sans confirmation | Avec | Écart et intervalle à 90 % |
|---|---|---|---|
| Fausses alertes | 13,3 % | **7,9 %** | −5,5 points [−7,1 ; −3,9] |
| Précision rouge | 0,658 | 0,706 | +0,048 [+0,031 ; +0,064] |
| Rappel rouge | 0,799 | 0,732 | −0,067 [−0,082 ; −0,052] |
| F1 rouge | 0,721 | 0,718 | −0,003 [−0,016 ; +0,010] |
| F1 des critères rares | 0,354 | 0,344 | −0,010 [−0,037 ; +0,017] |

**La règle est adoptée.** Le modèle laisse passer environ 7 phrases problématiques de plus sur 100. Limite : l'idée vient d'une analyse de 5 des 25 plis, donc la confirmation n'est pas entièrement indépendante.

## Ignorer les propos rapportés

22 décembre 2026. La taxonomie n'attribue pas à l'auteur les propos qu'il rapporte. La base n'en contient presque pas (3 phrases marquées sur 2 247 hors test), donc le modèle ne peut pas l'apprendre : c'est une règle écrite à la main. Elle a été vérifiée sur des [phrases de contrôle](../donnees/v1/citations/consignes.md) écrites par un agent qui ne la connaissait pas, avec des critères fixés d'avance.

| | Citations blessantes colorées à tort (20) | Pièges encore détectés (20, l'auteur est blessant) | Décision |
|---|---|---|---|
| Première règle, lot 1 | 18 → 11 | 20 → 20 | refusée (9 au plus) |
| **Seconde règle, lot 2** (phrases nouvelles) | 18 → **9** | 18 → 18 | adoptée, tout juste |

Sur les 25 plis, rien ne bouge : objectif −0,0002, fausses alertes inchangées.

- **La règle retire bien 18 citations sur 20.** Dans 8 des 9 cas qui restent, c'est le reste de la phrase qui est coloré, par exemple « j'ai peur sans savoir quoi faire ». C'est une fausse alerte ordinaire du modèle.
- **Le discours indirect n'est pas traité** : « il dit que je suis nul » reste coloré dans 12 cas sur 20 (les deux lots).
- **Une citation coupée en plusieurs phrases** n'est pas reconnue non plus.
- Les lots sont petits et écrits par un LLM : 9 sur 20 est une indication, pas une mesure précise.

## Résultats sur le test gelé

Mesuré une seule fois, le 21 décembre, après avoir figé le modèle : 60 messages, 239 phrases. **Ces chiffres datent d'avant la confirmation par la tête rouge et la règle des citations.** Le test n'a pas été relu depuis, pour garder sa valeur : ils décrivent le même modèle avec l'ancien affichage.

| Mesure | Version 1 | Version 2 |
|---|---|---|
| F1 « phrase rouge » | 0,704 | **0,730** |
| Précision / rappel rouge | 0,60 / 0,86 | 0,63 / 0,86 |
| F1 macro des familles | 0,400 | **0,445** |
| F1 micro des critères | 0,379 | 0,391 |
| Teinte identique à celle des annotations | 60 % | 64 % |
| Phrases des messages sans problème colorées | 28 % (18 sur 64) | **20 %** (13 sur 64) |
| Cas fictifs justes ([tests/cas-fr.json](../tests/cas-fr.json)) | 3 sur 6 | 4 sur 6 |

**Ces écarts ne mesurent pas l'effet du nettoyage ni des variantes.** La version 2 apprend aussi sur 60 messages de plus et ses seuils sont fixés à 0,5, alors que ceux de la version 1 étaient réglés sur la validation. L'échantillon est petit : 5 phrases séparent 28 % de 20 %. La validation croisée, elle, ne montre aucune baisse des fausses alertes due au nettoyage ou aux variantes.

| Famille | A | B | C | D | E | F | G | H |
|---|---|---|---|---|---|---|---|---|
| Version 1 | 0,49 | 0,56 | 0,40 | 0,47 | 0,43 | 0,26 | 0,60 | 0,00 |
| Version 2 | 0,59 | 0,65 | 0,49 | 0,50 | 0,33 | 0,30 | 0,70 | 0,00 |

La plupart des critères rares n'ont qu'un ou deux exemples dans le test : leurs F1 n'y sont pas interprétables. A1, B2 et B3 y reculent.

### Où le modèle se trompe

| Phrase | Attendu | Modèle |
|---|---|---|
| Tu ignores toujours mes messages. | intervenir | moyen : B3, C1 ✓ |
| C'est évident que tu fais ça pour me vexer. | intervenir | clair : familles B et C ✓ |
| Je ne veux plus que tu viennes sans prévenir. | se taire (limite ferme) | rien ✓ |
| Je suis toujours disponible après 17 h. | se taire | rien ✓ |
| Il m'a écrit « tu ignores toujours mes messages ». | se taire (propos rapporté) | rien ✓ (B3 sans la règle des citations) |
| Pourrais-tu me répondre avant vendredi ? | se taire | rien ✓ (D3 sans la confirmation) |

Avec la confirmation par la tête rouge et la règle des citations, les 6 cas fictifs sont justes. Ils ont servi à orienter ces règles : ce n'est pas une mesure.

Le modèle réagit toujours à des mots sans en voir le contexte. C'est la limite attendue d'un sac de mots.

## Navigateur

- [app/modele.js](../app/modele.js) reproduit le prétraitement, l'inférence et le score sans dépendance. [app/modele-donnees.js](../app/modele-donnees.js) contient le modèle.
- **Parité** : [app/parite.html](../app/parite.html) compare JavaScript et Python sur des cas fictifs. Ils couvrent accents, élisions, capitales, espaces spéciales, émojis, texte vide, ponctuation seule et découpage en phrases. Tous passent. Les 2 943 phrases hors test (base et variantes LLM) ont aussi été comparées, sans écart.
  - Le test `tests/test_parite_js.py` lance la page dans Edge sans interface et lit le résultat dans le journal de la console, car Edge n'écrit pas le DOM sur la sortie standard sous Windows.
  - On a vérifié qu'il échoue quand le JS diverge.
- **Latence** : environ 0,5 ms par phrase en JavaScript, après 0,2 à 0,4 s de préparation à la première analyse (Edge sans interface, ordinateur portable) et 1 à 2 ms en Python. Il faudra la mesurer sur un téléphone modeste.
- **Démo** : [app/index.html](../app/index.html) s'ouvre directement ou via `python -m http.server 8765 --directory app`.
  - Elle découpe le texte, colore les phrases et liste les critères, ou la famille quand aucun critère n'est sûr.
  - Une politique de sécurité interdit tout appel réseau, et rien n'est conservé.
  - Ni conseils ni navigation au clavier aboutie : ce sera l'étape « démo locale ».

## Reproduire

```sh
python -m venv .venv
.venv/Scripts/python -m pip install -r entrainement/requirements.txt   # Linux, macOS : .venv/bin/python
.venv/Scripts/python -m entrainement.lexiques
.venv/Scripts/python -m entrainement.validation_croisee donnees/v1/base.jsonl donnees/v1/augmentation/positifs/positifs.jsonl entrainement/validation-croisee.json --processus 8
.venv/Scripts/python -m entrainement.finaliser donnees/v1/base.jsonl donnees/v1/augmentation/positifs/positifs.jsonl entrainement/validation-croisee.json app/modele-donnees.js
.venv/Scripts/python -m entrainement.parite app/modele-donnees.js app/parite-attendu.js
.venv/Scripts/python -m unittest discover -s tests
```

La validation croisée reprend les plis déjà mesurés : supprimer son fichier de sortie pour repartir de zéro. Avec 8 processus, elle prend environ 2 minutes. Seuls l'entraînement et la décision dépendent de scikit-learn et de scipy ; le prétraitement, l'augmentation et l'inférence n'utilisent que la bibliothèque standard. [resultats.json](resultats.json) contient les mesures de la version 1.

## Ce qui manque

- **Des phrases neutres ordinaires et variées** : beaucoup de fausses alertes portent sur des phrases banales, sans mot piégeux. Il manque aussi du discours indirect (« il dit que je suis nul »).
- **Des émojis.** La base n'en contient que 14 hors test. Les classes colère, tristesse, rire et affection n'ont donc aucun poids : 😡 ne change rien à l'analyse.
- **De vrais messages**, ou des relectures humaines.

## Prochaines étapes

1. **Régler l'apprentissage** par la même validation croisée : TF-IDF, pénalité L1, NB-SVM.
2. **Préparer la démo locale** : Web Worker, conseils, navigation au clavier, mesures sur téléphone.

Le modèle livré demande en plus le corpus de 2021, qui n'est pas publié. Ajouter aux deux commandes : `--historique archives-locales/complement/corpus.json --bilan donnees/v1/historique/bilan.json --complement donnees/v1/complement/apprentissage.jsonl --ajout donnees/v1/complement/ajout/apprentissage.jsonl --cible donnees/v1/complement/cible/apprentissage.jsonl --polies donnees/v1/complement/cible2/apprentissage.jsonl --recours donnees/v1/complement/recours/apprentissage.jsonl --parlees donnees/v1/complement/parle/apprentissage.jsonl`, et `--variante N+llm+ajout-n` pour `finaliser` : ces commandes refont la version 4. La version 5 se refait avec `python -m entrainement.mesure_vocabulaire --adopter`.
