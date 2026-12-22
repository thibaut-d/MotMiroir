# Phrases courtes et directes : conception et règle

22 décembre 2026. Accepté par le porteur avant la réalisation de la [démo](2026-12-22-demo-cascade-design.md). Règle fixée avant l'écriture des phrases.

## Pourquoi

Essai du modèle en place sur 32 phrases courtes : 10 blessantes sur 20 repérées, aucune des 12 banales colorée à tort. « T'es con. », « Tu mens. » ou « Va te faire foutre. » passent inaperçues. Or c'est ce qu'un visiteur de la démo tapera en premier. La base contient surtout des messages soignés de plusieurs phrases.

## Approche

Ajouter à l'apprentissage des phrases de 1 à 8 mots, blessantes et anodines, écrites par des LLM. Autres voies écartées : une liste de mots grossiers (rate « Tu mens », colore « Putain, quel but ! ») et la baisse des seuils (ramène les fausses alertes).

- **Apprentissage** : deux lots de 150 phrases (90 blessantes, 60 anodines), deux rédacteurs.
- **Contrôle** : 120 phrases (60 et 60), par un troisième rédacteur. Elles ne servent jamais à l'apprentissage et ne sont pas lues avant la mesure.
- Les rédacteurs ne connaissent ni le modèle, ni ses erreurs, ni les 32 phrases de l'essai.
- **Annotation** à l'aveugle par d'autres agents Claude Sonnet, avec le guide, phrases mélangées.
- Une phrase est retenue si l'intention du rédacteur et l'annotation concordent : au moins un critère de A à F ou H pour une phrase blessante, aucun critère pour une anodine. Les étiquettes sont celles de l'annotateur. Même tri pour le contrôle ; le nombre de phrases écartées est rapporté.
- Une phrase d'apprentissage identique à une phrase de contrôle, à la casse, aux accents et à la ponctuation près, est retirée de l'apprentissage.

## Règle de décision

Référence : le modèle en place (`N+llm+citations`). Variante : le même avec les phrases courtes, mêmes réglages. Elles entrent dans l'apprentissage de tous les plis, jamais dans l'évaluation. Adoption si les quatre conditions sont réunies :

1. contrôle, phrases blessantes : au moins 75 % repérées, et au moins 15 points de plus que la référence ;
2. contrôle, phrases anodines : au plus 10 % colorées ;
3. 25 plis : l'objectif ne baisse pas de plus de 0,01 en moyenne ;
4. 25 plis : les fausses alertes n'augmentent pas de plus de 1 point en moyenne.

Une phrase est repérée ou colorée si sa teinte n'est pas « aucune ». Le contrôle se fait en registre « non précisé », celui de la page par défaut ; le résultat avec le registre fourni est rapporté sans décider. Précision ajoutée avant l'annotation et la mesure.

Un second essai est possible, avec un contrôle neuf et les mêmes conditions. Pas de troisième. Le test gelé n'est pas remesuré.

## Limite

Rédaction, étiquettes et contrôle viennent du même modèle. Un bon résultat dit que le modèle léger suit mieux le guide sur ces phrases, pas qu'il comprendra tout ce que les visiteurs écriront.

## Résultat du premier essai : refusé

Retenues : 269 phrases d'apprentissage sur 300, 117 de contrôle sur 120. Contrôle en registre « non précisé », [résultat complet](../../../donnees/v1/courtes/resultat-controle.json).

| Condition | Modèle en place | Avec les phrases courtes | |
|---|---|---|---|
| 1. Blessantes repérées | 43 sur 60 (72 %) | 47 sur 60 (78 %) | refusée : +7 points au lieu de 15 |
| 2. Anodines colorées | 13 sur 57 (23 %) | 13 sur 57 (23 %) | refusée : 10 % au plus |
| 3. Objectif, 25 plis | 0,578 | 0,587 | remplie |
| 4. Fausses alertes, 25 plis | 7,9 % | 8,2 % | remplie |

Le modèle en place est conservé. Deux enseignements :

- L'essai de départ sur 32 phrases était trompeur : trop pessimiste pour les blessantes (50 %), trop optimiste pour les anodines (0 %).
- Diagnostic sur les phrases d'apprentissage, 5 plis : de 0 à 215 phrases courtes, le repérage monte de 73 à 81 %, mais les anodines colorées passent de 17 à 21 %. Donner trois ou six fois plus de poids à ces phrases n'y change presque rien. Le modèle réagit à « tu es » et aux mots forts, et ne connaît pas le mot qui change le sens (« Tu es trop mignon », « Ta soupe est une tuerie »).

Le contrôle a été lu après la mesure : il ne peut plus servir. Le second essai n'a pas été utilisé.
