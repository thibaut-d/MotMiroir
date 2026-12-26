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
