# Français parlé, deuxième lot, et indices sans limite de poids

Demandé par le porteur le 26 décembre 2026, après l'étude des indices. Écrit avant la rédaction des phrases.

## Pourquoi

La version **y** (radicaux, paires de radicaux et triples, sans morceaux de lettres) fait mieux que le modèle en ligne sur la base de référence, mais nomme moins bien le français parlé : 151 problèmes sur 254 contre 161, dont les menaces, 14 sur 39 contre 21. Dans les plis, D3, H1 et D1 baissent aussi. On enrichit ces classes.

**Le porteur ne fixe pas de limite de poids** : 3 ou 4 secondes de chargement sont acceptables. La limite de 1,5 Mo des règles précédentes est abandonnée. Le poids est indiqué pour information.

## Ce qu'on ajoute

1 500 phrases tirées par programme (`outils/familier.py`), 60 % entre proches, en français parlé ou relâché pour cinq sur six.

| | À problème | Voisines anodines |
|---|---|---|
| D1 menace, D2 ultimatum, D3 exigence, A2 insulte | 120 chacune | 90 chacune |
| H1 cris | 60 | 60 |
| Ordinaires | | 540 |

Six rédacteurs, puis quatre annotateurs à l'aveugle. Une phrase dont l'annotation ne confirme pas l'intention, ou trop proche d'une phrase connue ou d'une phrase de test, est écartée.

## Choix des indices

Données de u plus ce lot. Validation croisée en 5 plis, comme dans l'étude des indices, avec mots, radicaux, et :

| Paires de radicaux | Triples |
|---|---|
| 10 000 | 5 000 |
| 20 000 | 10 000 |
| toutes | 20 000 |
| toutes | tous |

La variante gardée a la meilleure somme « repérer » + « nommer ». À moins de 0,3 point de la meilleure, la moins chargée l'emporte.

## Règle

La variante gardée est réentraînée sur tout, calibrée (4,4 %, 25 plis) et comparée au modèle en ligne :

1. **Base de référence :** borne basse de la note à −2 points au pire ; aucun recul net des repérées, des nommées, des anodines colorées ni d'un critère.
2. **Phrases longues :** écart de note d'au moins −2 points ; mêmes absences de recul net. La borne basse n'est plus exigée ici : avec 228 phrases à problème, l'intervalle fait 5 points de chaque côté et même une version identique échouerait. Ce changement vient après avoir vu le résultat de y : il est signalé comme tel.
3. **Français parlé** (anciens jeux de mesure et de contrôle réunis) : au moins autant que le modèle en ligne, soit 315 problèmes nommés sur 512 et 40 menaces nommées sur 78 ; au plus 82 anodines colorées sur 208.

Précision ajoutée pendant la rédaction, avant toute mesure du lot : les chiffres de « Pourquoi » viennent du seul jeu de contrôle. Avec le jeu de mesure, y nomme 293 problèmes contre 315 et 32 menaces contre 40, et colore 72 anodines contre 82. La condition porte sur les deux jeux, plus fiables ensemble.

Si une classe recule, on l'enrichit et on remesure. C'est le cinquième usage de la base de référence pour décider et le troisième des phrases longues. Le contrôle « vocabulaire » reste fermé. Rien n'est mis en ligne sans l'accord du porteur.

## Résultat du premier essai : le français parlé manque encore

1 476 phrases gardées, 24 écartées par l'annotation. Quantités : de « 10 000 paires, 5 000 triples » à « tout garder », la somme ne gagne que 0,28 point ; la moins chargée est retenue. Détail : `entrainement/mesure-familier-quantites.json` et `mesure-familier.json`.

| | En ligne | w |
|---|---|---|
| Seuil calibré, poids en octets | 0,435, 1 494 705 | 0,438, 1 402 859 |
| **Référence :** repérées et nommées, sur 1 096 | 907 et 633 | 925 et 661 |
| anodines colorées, sur 1 244 | 217 | 186 |
| note, écart en points et intervalle | | +3,9 [1,6 ; 6,2] |
| **Phrases longues :** repérées et nommées, sur 228 | 161 et 100 | 163 et 114 |
| anodines colorées, sur 254 | 40 | 43 |
| note, écart en points et intervalle | | −0,6 [−5,7 ; 4,6] |
| **Français parlé :** repérées et nommées, sur 512 | 487 et 315 | 491 et 300 |
| menaces nommées, sur 78 | 40 | 36 |
| anodines colorées, sur 208 | 82 | 76 |

Conditions 1 et 2 remplies, aucun critère en recul net. **Condition 3 manquée** : 15 problèmes nommés de moins, surtout des insultes (74 contre 82 sur 119) et des menaces.

## Pourquoi le français parlé recule

- Quand w ne nomme pas le bon critère, il n'en retient le plus souvent aucun : le seuil d'affichage d'une raison est resté à 0,5.
- **Baisser ce seuil est écarté :** hors pli, environ quatre raisons ajoutées sur cinq seraient fausses.
- w affiche moins de raisons, mais plus justes. Français parlé : 371 justes sur 478 affichées (78 %), contre 386 sur 521 (74 %) en ligne ; F1 60,4 contre 60,7. Référence : 781 sur 1 669 (47 %) contre 745 sur 1 708 (44 %) ; F1 50,7 contre 47,7.
- **Piste en cours :** sans morceaux de lettres, une phrase courte a moins d'indices et le modèle devient plus timide. Le réglage C = 0,3 date des anciens indices ; 0,3, 0,6, 1 et 2 sont comparés en 5 plis, sans les bases de test.

| C | Repérer | Nommer | Nommer, 8 mots au plus | Raisons justes, seuil 0,5 |
|---|---|---|---|---|
| 0,3 | 89,8 | 51,7 | 45,8 | 48,8 % |
| 0,6 | 90,1 | 52,8 | 46,9 | 53,0 % |
| 1 | 90,3 | 53,3 | 49,0 | 55,1 % |
| 2 | 90,3 | 53,4 | 49,5 | 57,9 % |

## Deuxième essai, règle fixée avant la mesure

- **C = 1** : 2 n'ajoute que 0,1 point.
- **Seuil des raisons calibré**, comme celui de couleur : le plus bas, sur les 25 plis, où les raisons affichées sont au moins aussi souvent justes que celles du modèle en ligne, réappris et jugé sur les mêmes plis.
- **Mêmes conditions 1 à 3** que le premier essai. S'y ajoute une **condition 4**, car abaisser un seuil fait monter les « nommées » sans mérite : la part de raisons justes ne baisse pas face au modèle en ligne, ni sur la base de référence (745 sur 1 708, 43,6 %) ni en français parlé (386 sur 521, 74,1 %).
- C'est le sixième usage de la base de référence pour décider et le quatrième des phrases longues.

## Résultat du deuxième essai : les quatre conditions sont remplies

Seuil de couleur 0,427, seuil des raisons 0,34. Sur les 25 plis, 45,3 % des raisons affichées sont justes, contre 44,9 % pour le modèle en ligne. Détail : `entrainement/mesure-familier-2.json`.

| | En ligne | w, deuxième essai |
|---|---|---|
| Poids compressé, en octets | 1 494 705 | 1 539 531 |
| **Référence :** repérées et nommées, sur 1 096 | 907 et 633 | 927 et 688 |
| anodines colorées, sur 1 244 | 217 | 179 |
| raisons justes, sur les raisons affichées | 745 sur 1 708 (43,6 %) | 813 sur 1 846 (44,0 %) |
| note, écart en points et intervalle | | +4,6 [2,1 ; 7,1] |
| **Phrases longues :** repérées et nommées, sur 228 | 161 et 100 | 162 et 119 |
| anodines colorées, sur 254 | 40 | 40 |
| note, écart en points et intervalle | | +0,1 [−5,4 ; 5,6] |
| **Français parlé :** repérées et nommées, sur 512 | 487 et 315 | 498 et 337 |
| menaces nommées, sur 78 | 40 | 45 |
| anodines colorées, sur 208 | 82 | 76 |
| raisons justes, sur les raisons affichées | 386 sur 521 (74 %) | 419 sur 537 (78 %) |

Aucun critère en recul net. Réserves : dans les 25 plis, les phrases de plus de 20 mots perdent 5,1 points, A1 4,3 et H1 3,7 ; les bases de test ne le confirment pas, sauf pour quelques phrases. Insultes en français parlé : 80 nommées contre 82. L'impératif D3 reste presque invisible dans les phrases longues (1 sur 8, comme avant).
