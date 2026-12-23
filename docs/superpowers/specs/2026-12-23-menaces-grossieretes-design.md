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

## Résultat : les deux variantes sont refusées, contrôle non ouvert

561 phrases d'apprentissage retenues ; 198 intentions confirmées sur 200.

| | En ligne | i | j |
|---|---|---|---|
| Objectif, écart sur les plis | | +0,001 | −0,001 |
| Fausses alertes, écart sur les plis | | +0,3 point | +0,2 point |
| 21 mots et plus, écart avec le modèle en ligne (2 permis) | | **−2,9** | **−2,7** |
| 21 mots et plus, écart avec la version 2 (2 permis) | | **−4,8** | **−4,5** |
| Ancien jeu de mesure | | **B3 39 contre 40** | **F2 29 contre 31** |
| Nouveau jeu, D1 et D2 | 68 sur 76 | 70 | 69 |
| Nouveau jeu, A2 et H2 | 27 sur 30, 29 sur 36 | 29, 29 | 29, 29 |
| Nouveau jeu, anodines colorées | 12 sur 59 | 11 | 11 |

**Règle mal posée.** Le modèle en ligne repère déjà 68 menaces et ultimatums sur 76 : un gain de 15 points était impossible. Cela ne change pas le verdict, manqué aussi aux conditions 3 et 4.

**Cause réelle.** Des quatre témoins, seul « Tu me saoules. » est gagné. Pour « j'appelle la mairie » et « j'appelle la police », D1 est à 0,84 et 0,91, mais la tête générale, à 0,30, interdit de colorer. Plus d'exemples n'y changent rien : c'est la règle de confirmation qui bloque.

## Second essai : un critère très probable se passe de confirmation

Écrit avant la mesure. Même modèle que celui en ligne, sans réapprentissage. Si la tête générale dit non mais qu'un critère A à F ou H atteint un seuil de certitude, la phrase est tout de même colorée. Les familles ne suffisent pas. Deux seuils : 0,8 et 0,7. Le témoin du voisin est à 0,84 : le premier a été choisi en le sachant.

Adoption proposée si, face au modèle en ligne :

1. sur les 25 plis : phrases à problème repérées, au moins +1 point ; fausses alertes, +1 point au plus ; objectif, −0,01 au plus bas ;
2. sur les deux jeux de mesure : pas une anodine colorée de plus ;
3. contrôle neuf, ouvert une fois pour le seul seuil retenu (le meilleur en objectif) : pas une anodine colorée de plus, aucun type moins bien repéré.

Aucune phrase aujourd'hui colorée ne peut cesser de l'être : il n'y a donc pas de recul possible par type.

### Second essai : refusé, contrôle toujours fermé

| | En ligne | Seuil 0,8 | Seuil 0,7 |
|---|---|---|---|
| Phrases à problème repérées, plis | 77,7 % | 80,7 % | 82,3 % |
| Fausses alertes, plis (+1 point permis) | 4,4 % | **6,5 %** | **7,9 %** |
| Objectif, écart | | +0,003 | +0,002 |
| Anodines colorées, ancien jeu (sur 60) | 15 | **16** | **18** |
| Anodines colorées, nouveau jeu (sur 59) | 12 | **14** | **15** |

Le seuil 0,8 colorerait le témoin du voisin, mais échange 3 points de repérage contre 2 points de fausses alertes. Le modèle et sa règle d'affichage restent inchangés. L'option `certitude` existe en Python, éteinte par défaut ; la page ne l'a pas.

## Piste discrète, sans couleur

Accord du porteur le 23 décembre 2026, pour la version d'essai privée seulement. Quand la règle au seuil 0,8 aurait coloré une phrase, la page affiche « Piste à vérifier » avec le critère, son score et son conseil, sans couleur. La piste disparaît quand le LLM juge la phrase sans problème. Le modèle et les couleurs ne changent pas. Limite : le score dépend du registre ; le témoin du voisin est à 0,84 en « vouvoiement » mais à 0,57 en « non précisé », sans piste dans ce cas.
