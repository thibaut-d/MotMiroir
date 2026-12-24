# Choisir les indices : paires, triples, morceaux de lettres, radicaux

Demandé par le porteur le 24 décembre 2026. Écrit avant les mesures.

## Questions

1. **Paires de mots :** combien en garder, si on les classe par utilité ?
2. **Triples de mots :** en ajouter une partie, les plus utiles, apporte-t-il quelque chose ?
3. **Morceaux de 3 lettres :** servent-ils en français, ou une recherche du radical fait-elle mieux ?

## Classement

Utilité d'un indice : somme, sur les têtes, de poids² × p(1 − p), où p est la part des phrases d'apprentissage qui le contiennent. C'est la part de variation des notes due à l'indice : un poids fort sur une paire vue deux fois compte peu. Le classement est refait dans chaque pli, sur ses seules phrases d'apprentissage. Les paires sont classées par le modèle actuel, les triples par un modèle qui reçoit toutes les paires et tous les triples.

## Radical

Deux recherches du radical, sans dictionnaire à télécharger :

- **règles :** terminaisons françaises retirées (pluriel, féminin, conjugaison, dérivation) et petite table des verbes irréguliers les plus courants (« suis », « es », « sont » donnent « etre ») ;
- **troncature :** les 5 premières lettres.

Une vraie lemmatisation demande un dictionnaire des formes. Elle n'est pas essayée ici : rien n'est téléchargé.

## Première étape : tri par validation croisée

5 plis. Chaque pli met de côté des messages de la base et un cinquième des phrases ajoutées annotées en entier (vocabulaire, classes, diversité, longues), par blocs de dix numéros. Mêmes données et mêmes réglages que u, sinon.

Mesures sans seuil, sur toutes les phrases mises de côté : précision moyenne de la tête « rouge », moyenne des précisions moyennes des critères colorés (nommer), rappel à 10 % de fausses alertes. Les mêmes sur les phrases qui contiennent un mot inconnu du modèle. Intervalles à 95 % par rééchantillonnage apparié des phrases.

Une variante est retenue pour la suite si la borne basse de ses deux premiers écarts avec le modèle actuel est d'au moins −1 point. Au plus trois finalistes, combinaisons des meilleurs choix comprises ; à qualité égale, la plus légère.

## Seconde étape : bases de test

Les finalistes sont réentraînés sur tout, calibrés (4,4 %, 25 plis) et comparés au modèle en ligne sur la base de référence et sur les phrases longues : borne basse de la note à −2 points au pire, aucun recul net des repérées, des nommées ou des anodines colorées, aucun critère en recul net, poids sous 1,5 Mo. Aucun gain n'est exigé, puisque le but est d'alléger. La plus légère qui passe l'emporte, sauf si une autre a une note nettement meilleure. C'est le quatrième usage de la base de référence pour décider, et le deuxième des phrases longues.

Rien n'est mis en ligne sans l'accord du porteur.

## Résultat du tri

10 896 phrases mises de côté, dont 3 140 avec un mot inconnu. Détail : `entrainement/mesure-indices.json` et `mesure-indices-combinaisons.json`.

| | Mo | Repérer | Nommer | Nommer, avec une faute de frappe |
|---|---|---|---|---|
| Actuel | 1,32 | 88,6 | 46,6 | 44,3 |
| Moitié des paires | 1,13 | 88,6 | 46,7 | |
| 10 000 paires | 0,95 | 88,5 | 46,6 | |
| 5 000 paires | 0,81 | 88,4 | 46,1 | |
| 2 000 paires | 0,69 | 88,1 | 45,3 | |
| Aucune paire | 0,58 | 86,6 | 41,1 | |
| 10 000 paires + 5 000 triples | 1,11 | 88,8 | 47,6 | |
| Sans lettres | 1,40 | 89,0 | 47,8 | 44,6 |
| Radicaux au lieu des lettres | 1,49 | 89,5 | 49,5 | |
| Troncature au lieu des lettres | 1,46 | 89,4 | 49,7 | |
| Lettres et radicaux | 1,45 | 88,9 | 47,6 | |
| Radicaux + 10 000 paires + 5 000 triples | 1,25 | 89,7 | 50,3 | 46,9 |
| Troncature + 10 000 paires + 5 000 triples | 1,22 | 89,6 | 50,5 | 47,4 |
| Radicaux + 10 000 paires de radicaux + 5 000 triples | 1,26 | 89,8 | 50,6 | 47,2 |

Les morceaux de 3 lettres nuisent : les retirer aide, les remplacer aide davantage, les garder à côté des radicaux efface presque tout le gain.

## Finalistes, fixés avant les bases de test

- **x :** mots, troncatures, 10 000 paires, 5 000 triples ;
- **y :** mots, radicaux, 10 000 paires de radicaux, 5 000 triples ;
- **z :** comme x, avec 5 000 paires.

Précision sur le classement : paires et triples sont désormais classés par un modèle qui reçoit tous les indices de la même famille que le finaliste, sans les morceaux de lettres. À qualité égale, x ou z passe avant y : couper un mot à 5 lettres est plus simple à refaire à l'identique dans le navigateur.
