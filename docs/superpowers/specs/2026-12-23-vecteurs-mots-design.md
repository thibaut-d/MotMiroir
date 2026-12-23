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
