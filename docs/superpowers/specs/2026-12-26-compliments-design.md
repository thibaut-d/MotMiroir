# Compliments : règle écrite avant la rédaction

26 décembre 2026.

**Constat.** En préparant l'adoption de w, une phrase citée par le site a révélé un angle mort : « Tu es un ange. », adressé à un proche, devient rouge soutenu avec « insulte ». Sur 30 compliments écrits pour vérifier, le modèle en ligne (u) en colore 28 et y voit 7 insultes ; w en colore 26 et y voit 13 insultes. Les bases de test ne contiennent presque aucun compliment, donc aucune condition ne l'a vu. w remplissait ses conditions, mais n'est pas adopté en l'état : le porteur demande d'enrichir la base avant de publier un modèle dont on connaît un effet néfaste.

**Lot.** 600 phrases à apprendre : 420 compliments sincères, 180 problèmes de même forme (A1, A2, F1). **Test séparé :** 300 phrases, 200 et 100, écrites par d'autres rédacteurs avec d'autres qualités et images, annotées deux fois et jamais apprises. Les 30 phrases du constat ne servent à rien d'autre.

**Variante x.** w plus le lot, chaque phrase pesant comme les autres. Mêmes réglages : C = 1, 10 000 paires, 5 000 triples, les deux seuils calibrés.

**Conditions, toutes nécessaires, contre u :**

1. Référence, phrases longues et français parlé : les conditions du deuxième essai de `2026-12-26-familier-design.md`, inchangées.
2. Test des compliments : au plus la moitié des compliments que u colore à tort, et pas plus d'« insultes » affichées à tort que u.
3. Test des compliments : au moins autant de problèmes repérés que u, à 5 sur 100 près.

Si x échoue, noter le résultat et enrichir ce qui manque. Le test des compliments devient alors un jeu déjà vu, et il faudra le dire.

## Résultat de x : une condition manquée de peu

Seuil de couleur 0,418, seuil des raisons 0,34, 1 546 123 octets. Détail : `entrainement/mesure-compliments.json`.

| | En ligne (u) | x |
|---|---|---|
| **Compliments** colorés à tort, sur 200 | 133 | **73** (66 au plus demandés : manqué) |
| pris pour une insulte, sur 200 | 23 | 8 |
| problèmes de même forme repérés et nommés, sur 96 | 78 et 65 | 79 et 77 |
| **Référence** repérées et nommées, sur 1 096 | 907 et 633 | 932 et 693 |
| anodines colorées, sur 1 244 | 217 | 173 |
| raisons justes | 745 sur 1 708 (43,6 %) | 821 sur 1 807 (45,4 %) |
| **Longues** repérées et nommées, sur 228 | 161 et 100 | 167 et 121 |
| anodines colorées, sur 254 | 40 | 42 |
| **Français parlé** repérées et nommées, sur 512 | 487 et 315 | 501 et 345 |
| anodines colorées, sur 208 | 82 | 76 |

Aucun critère en recul net. Dans les plis, A1 perd 6,2 points, H1 5,9 et les phrases de plus de 20 mots 4,8. Conformément à la règle, x n'est pas adoptée.

## Second lot, règle écrite avant la rédaction

**Diagnostic**, sur le test des compliments, qui est donc désormais un jeu déjà vu : x colore encore 21 phrases sur 40 de 13 à 20 mots, 19 sur 34 en français courant, 10 superlatifs sur 17, et affiche surtout « ironie » (25) et « jugement » (24).

**Lot 2.** 900 phrases : 700 compliments, plus longs, plus courants, avec plus de superlatifs, de « toujours » élogieux et de félicitations ; 200 problèmes de même forme. **Contrôle neuf :** 200 phrases, 140 et 60, d'un autre rédacteur, avec des qualités absentes des autres jeux, annotées deux fois.

**Variante y.** x plus le lot 2, mêmes réglages. **Conditions :** les trois mêmes, les deux dernières jugées sur le contrôle neuf : au plus la moitié des compliments que u y colore, pas plus d'insultes à tort, et au moins autant de problèmes repérés, à 5 sur 100 près (3 sur 60).

## Résultat de y : refusée par la règle, à une phrase près

887 phrases du second lot gardées. Seuil de couleur 0,448, seuil des raisons 0,33, 1 560 103 octets. Détail : `entrainement/mesure-compliments-2.json`.

| | En ligne (u) | y |
|---|---|---|
| **Contrôle neuf** : compliments colorés, sur 140 | 108 | **45** (54 au plus : rempli) |
| pris pour une insulte, sur 140 | 21 | 0 (rempli) |
| problèmes repérés, sur 58 | 48 | **44** (45 au moins : manqué) |
| problèmes nommés, sur 58 | 40 | 43 |
| **Premier test**, déjà vu : compliments colorés, sur 200 | 133 | 44 |
| problèmes repérés et nommés, sur 96 | 78 et 65 | 77 et 74 |
| **Référence** : repérées et nommées, sur 1 096 | 907 et 633 | 907 et 684 |
| anodines colorées, sur 1 244 | 217 | 150 |
| raisons justes | 745 sur 1 708 | 813 sur 1 777 |
| **Longues** : repérées et nommées, sur 228 | 161 et 100 | 161 et 120 |
| anodines colorées, sur 254 | 40 | 38 |
| **Français parlé** : repérées et nommées, sur 512 | 487 et 315 | 497 et 343 |
| anodines colorées, sur 208 | 82 | 76 |

Sur le contrôle, 12 des 14 problèmes manqués sont de l'ironie, le plus souvent un remerciement ou un éloge suivi d'une mésaventure : le modèle en ligne en repère une partie parce qu'il colore presque tous les compliments. Les deux autres sont « t tellement bordélique » et « Vous êtes des branleurs. ». Dans les plis, les phrases de plus de 20 mots perdent 6,9 points, A1 6,5 et H1 4,4.

Le contrôle est désormais un jeu déjà vu.

## Décision et livraison

**y est adoptée le 26 décembre 2026, sur décision du porteur, malgré la phrase manquée.** Mesuré après cette décision, sans destinataire précisé (réglage par défaut du site), sur le contrôle : 66 compliments colorés sur 140 contre 123, aucun pris pour une insulte contre 7, et 52 vrais problèmes repérés sur 58 contre 50.
