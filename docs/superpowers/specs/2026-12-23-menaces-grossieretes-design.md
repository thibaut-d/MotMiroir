# Menaces, ultimatums et grossièretés : enrichissement de la base

23 décembre 2026. Demandé par le porteur. Écrit avant la rédaction des phrases.

## Constat

Le modèle en ligne (`N+llm+ajout-g-livre`) ne colore pas « Soit vous le faites taire, soit j'appelle la mairie. » : il reconnaît la menace (D1 0,84) mais la tête générale reste à 0,30, pour 0,50 demandés. Le précédent la colorait de peu (0,52). « Si vous continuez, j'appelle la police. », « Tu me saoules. » et « Ferme-la. » passent aussi, et passaient déjà.

## Données

- **Apprentissage** : trois rédacteurs, 200 phrases chacun : menace (D1) 40, ultimatum (D2) 40, insulte (A2) 25, grossièreté (H2) 35, anodines voisines 60.
- **Jeu de mesure** et **contrôle neuf** : deux autres rédacteurs, 210 phrases chacun : D1 40, D2 40, A2 30, H2 40, anodines 60. Aucune n'entre dans l'apprentissage. Le contrôle n'est ouvert qu'une fois, pour une seule variante.
- [Consignes](../../../donnees/v1/complement/recours/consignes.md). Les rédacteurs ne reçoivent pas les quatre phrases du constat : elles servent de témoins, affichées mais sans valeur de décision.
- **Tri** : celui du quatrième essai. 40 phrases par type annotées à l'aveugle, jeu de mesure et contrôle annotés en entier. Statut confirmé à moins de 90 % : type écarté. Critère retrouvé à moins de 60 % : statut seul.

## Variantes

Celle en ligne plus ces phrases, réunies à l'ajout, de même poids par phrase. Mesurées telles qu'elles seraient livrées (poids sous 0,01 retirés, trois décimales).

| Variante | Poids total du corpus de 2021 | Poids total de l'ajout |
|---|---|---|
| `N+llm+ajout-i` | 0,5 fois la base | 1 fois la base |
| `N+llm+ajout-j` | 0,5 fois la base | 1,5 fois la base |

## Règle

Face au modèle en ligne :

1. objectif : moyenne sur les 25 plis d'au moins −0,01 ;
2. fausses alertes : +1 point au plus sur les plis ;
3. aucun groupe d'au moins 40 phrases ne perd plus de 2 points, aucun groupe de 20 à 39 phrases plus de 5. **La même limite vaut face à la version 2** (`N+llm+citations`), pour que de petites pertes ne s'additionnent pas d'une version à l'autre ;
4. ancien jeu de mesure (C3, F1, F2, D3, B3) : aucun type moins bien repéré, pas plus d'anodines colorées ;
5. nouveau jeu de mesure : D1 et D2 réunis gagnent au moins 15 points, A2 et H2 ne reculent pas, pas plus d'anodines colorées ;
6. contrôle neuf, pour la meilleure en objectif parmi les variantes qui remplissent 1 à 5 : mêmes exigences qu'en 5 ;
7. 1,5 Mo compressé au plus.

Si tout est rempli, le modèle est proposé au porteur, qui décide de sa mise en ligne. Sinon, le modèle en ligne reste.

**Limite.** Les plis ont déjà servi à cinq essais ; leurs chiffres sont un peu optimistes. Le contrôle est neuf.
