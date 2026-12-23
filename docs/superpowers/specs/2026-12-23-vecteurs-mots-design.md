# Aider le sac de mots avec un petit dictionnaire de vecteurs

Demande du porteur, 23 décembre 2026 : le sac de mots ne rapproche pas les mots de sens voisin. Ajouter une moyenne de vecteurs de mots, sans gros modèle. Règle écrite avant toute mesure.

## Constat de départ

Sur les deux jeux de mesure, environ 6 % des mots sont inconnus. Les phrases à problème qui en contiennent ne sont pas moins bien repérées (89 % contre 85 %), mais les anodines sont plus souvent colorées à tort (30 % contre 16 %, sur 119 phrases, sans tenir compte de leur longueur). 70 % du vocabulaire annoté apparaît moins de cinq fois.

## Source

Vecteurs français de fastText (`cc.fr.300`, Common Crawl et Wikipédia, CC BY-SA 3.0), 200 000 premiers mots, gardés dans `archives-locales/`. Un dictionnaire réduit mis en ligne devra citer la source et garder la même licence. Les mots prennent la forme du prétraitement (minuscules, sans accents) ; en cas de doublon, le plus fréquent l'emporte.

## Variantes

Même apprentissage et même élagage que le modèle en ligne.

- **V1 et V2, moyenne :** 25 000 mots (15 000 laissaient dehors « menteur » et « égoïste », vu avant toute mesure), vecteurs centrés, réduits à 48 nombres, arrondis à 4 bits. La phrase reçoit la moyenne de ses mots, les plus courants pesant moins (a / (a + p), a = 0,001). Le vecteur moyen a une norme typique de 1 (V1) ou de 3 (V2), ce qui règle son influence face aux mots.
- **V3, voisins :** un mot vu moins de 5 fois dans l'apprentissage du pli, ou jamais, active en plus ses 2 plus proches voisins vus au moins 5 fois, si leur cosinus atteint 0,5. Dictionnaire de 40 000 mots.

## Règle

Face au modèle en ligne (`N+llm+ajout-g-livre`) :

1. un gain réel sur les 25 plis : la borne basse de l'écart d'objectif est au-dessus de 0, ou la borne haute de l'écart de fausses alertes est sous 0 ;
2. objectif, −0,01 au plus bas ; fausses alertes, +1 point au plus ;
3. par type de phrase, 2 points de perte au plus (5 pour les petits groupes), face au modèle en ligne et à la version 2 ;
4. sur les deux jeux de mesure : pas moins de phrases à problème repérées au total, pas plus d'anodines colorées, et aucun type ne perd plus d'une phrase ;
5. contrôle neuf `recours/controle.jsonl`, encore fermé, ouvert une fois pour la seule variante retenue (la meilleure en objectif parmi celles qui remplissent 1 à 4), avec les exigences de la condition 4 ;
6. modèle et dictionnaire : 1,5 Mo compressés au plus.

Si tout est rempli, l'adoption est proposée au porteur. Sinon le modèle en ligne reste.

## Résultat : trois variantes refusées, contrôle toujours fermé

Écarts avec le modèle en ligne ; entre crochets, l'intervalle à 90 %.

| | V1, moyenne faible | V2, moyenne forte | V3, voisins |
|---|---|---|---|
| Objectif, plis | +0,008 [−0,001 ; +0,018] | **+0,010 [0,000 ; +0,021]** | 0,000 |
| Phrases à problème repérées, plis (77,7 % en ligne) | +2,2 points | **+2,8 points** | +0,1 |
| Fausses alertes, plis (4,4 % en ligne) | −0,1 point | 0,0 | −0,2 |
| Pire type (hors H1, petit groupe) | −0,3 point | −1,0 | −1,3 |
| Ancien jeu, problèmes sur 237 (207 en ligne) | **198** | **194** | 209 |
| Nouveau jeu, problèmes sur 142 (124 en ligne) | **119** | **115** | 123 |
| Anodines colorées, deux jeux sur 119 (27 en ligne) | 24 | 21 | 27 |
| Conditions manquées | 1, 4 | 4 | 1, 3, 4 |

V2 remplit les conditions 1 à 3 et échoue à la 4 : elle repère 22 phrases à problème de moins sur les deux jeux, pour 6 anodines colorées de moins. V3 ne change presque rien.

**Analyse faite après coup, sans valeur de décision.** Aire sous la courbe de la tête générale, qui ne dépend pas du seuil, sur les deux jeux réunis : 0,888 en ligne, 0,894 pour V1, 0,896 pour V2 (écart de V2 : −0,001 à +0,016). Au même nombre d'anodines colorées (27), V2 repérerait 338 phrases contre 341. Les vecteurs ne trient donc pas moins bien ; ils déplacent le point de réglage vers la prudence sur ces jeux.

## Second essai : dictionnaire complet, vecteurs entiers, seuil réglé

Remarques du porteur : un dictionnaire limité aux mots courants ne sert pas, puisque ces mots pourraient être dans la base ; et réduire les vecteurs est-il utile ? Vérifié avant l'essai : parmi les mots inconnus du sac de mots dans les deux jeux, 25 000 mots en couvrent 60 à 62 %, les 133 976 formes distinctes 90 %. Un entraînement à 300 nombres prend 63 s contre 48 s.

**Livraison.** Le modèle n'ayant qu'une couche, la contribution d'un mot aux 48 têtes se calcule d'avance : 48 nombres par mot, quelle que soit la longueur du vecteur. Arrondis à 4 bits, environ 3,2 Mo pour toutes les formes, plus la liste des mots (0,6 Mo). Les mesures utilisent ces contributions arrondies.

**Variantes** (moyenne, norme typique 3, 133 976 formes) : X1, 48 nombres ; X2, 300 nombres ; X3, comme X2 avec les 10 000 paires de mots les plus utiles (somme des carrés des poids × fréquence, sur l'apprentissage du pli), puis réapprentissage. Un essai rapide sur 10 plis avait montré que 10 000 paires suffisent sans vecteurs. Seul le pli 0 de X1 et X2, sans arrondi, a été vu avant d'écrire cette règle.

**Seuil** de la tête générale, choisi sur les 25 plis parmi 0,30 à 0,60 par pas de 0,05 : le plus bas dont les fausses alertes moyennes ne dépassent pas celles du modèle en ligne ; à défaut, la variante est refusée.

**Règle** : au seuil choisi, conditions 1 à 4 ci-dessus. Parmi les variantes qui les remplissent, la meilleure en objectif passe une seule fois le contrôle neuf (condition 5). Condition 6 remplacée : le modèle seul reste sous 1,5 Mo, et le dictionnaire serait chargé ensuite, sans bloquer la page ; ce second téléchargement demande l'accord du porteur. Si rien ne passe, le modèle en ligne reste.

### Résultat du second essai : trois variantes refusées, contrôle toujours fermé

| | En ligne | X1, 48 nombres | X2, 300 nombres | X3, 10 000 paires |
|---|---|---|---|---|
| Seuil choisi sur les plis | 0,50 | 0,50 | 0,55 | 0,55 |
| Problèmes repérés, plis | 77,7 % | 80,8 % | 79,9 % | 79,8 % |
| Fausses alertes, plis | 4,4 % | 4,2 % | 3,6 % | 3,7 % |
| Objectif, écart [90 %] | | +0,012 [0,000 ; +0,023] | +0,015 [+0,002 ; +0,028] | +0,014 [+0,002 ; +0,026] |
| Problèmes sur 379, deux jeux | 331 | **313** | **304** | **303** |
| Anodines colorées sur 119 | 27 | 21 | 18 | 18 |

Conditions 1 à 3 remplies par les trois, condition 4 manquée par les trois. Le dictionnaire complet ne fait guère mieux que celui de 25 000 mots (V2 : 80,5 %, 4,4 %), les vecteurs entiers guère mieux que les réduits.

**Lecture après coup, sans valeur de décision.** Sur les deux jeux, à nombre comparable d'anodines colorées, vecteurs et modèle en ligne se valent : 342 problèmes pour 27 anodines (X2 à 0,35), 344 pour 28 (en ligne à 0,45). Le gain des plis ne s'y retrouve pas. Ces phrases contiennent peu de mots inconnus (5 à 6 %) et sont écrites par des LLM : elles ne disent pas ce que vaudrait le dictionnaire sur de vrais messages.

Pendant la mesure, le comptage des deux jeux reconstruisait le modèle à chaque phrase ; corrigé pour la vitesse seulement, les plis déjà enregistrés ont été repris.
