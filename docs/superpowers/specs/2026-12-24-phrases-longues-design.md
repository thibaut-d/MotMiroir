# Phrases longues

Demandé par le porteur le 24 décembre 2026, après l'adoption de s. Écrit avant la rédaction des phrases.

## Pourquoi

Dans les 25 plis, s repère 78 % des phrases à problème de plus de 20 mots, contre 81 % pour q. Ce groupe est petit : 75 phrases. Sur la base de référence, le recul ne se voit pas : 153 sur 173 entre 21 et 30 mots, 28 anodines colorées sur 198. Mais **au-delà de 30 mots, cette base ne compte que 18 phrases** : on ne sait donc presque rien des vraies phrases longues, fréquentes dans un courrier ou un message écrit d'une traite.

## Ce qu'on ajoute

Deux lots tirés par programme (`outils/longues.py`), de 22 à 65 mots, une seule phrase chacune. La moitié a de 31 à 45 mots, un quart moins, un quart plus.

| | Pour apprendre | Pour mesurer |
|---|---|---|
| À problème, par critère | 25, soit 800 | 8, soit 256 |
| Voisines anodines, par critère | 15, soit 480 | 4, soit 128 |
| Ordinaires | 720 | 128 |
| Rédacteurs | 8 | 2 autres |
| Annotation à l'aveugle | un autre LLM | deux annotateurs, deux avis sur trois |

- Pour les phrases à problème, la place est tirée aussi : au début, au milieu, à la fin, ou partout.
- La mesure a d'autres sujets, d'autres actes et d'autres rédacteurs. Elle n'est jamais apprise. Une phrase apprise trop proche d'une phrase de test est écartée.
- Une phrase que la page couperait en deux, ou de moins de 20 mots, est écartée.

## Mesure et règle

Deux variantes, seuil calibré comme d'habitude (4,4 % hors pli) : **u**, chaque phrase ajoutée pèse comme dans s ; **v**, l'ajout garde le poids total qu'il a dans s. Elles sont comparées à s, en ligne.

1. **Phrases longues :** note meilleure, borne basse à −2 points au pire, aucun recul net des repérées, des nommées ou des anodines colorées, aucun critère en recul net.
2. **Base de référence :** borne basse de la note à −2 points au pire, aucun recul net, aucun critère en recul net. Un gain n'y est pas exigé : elle contient peu de phrases longues. C'est son troisième usage pour décider.
3. **Poids :** 1,5 Mo compressé au plus. Si une variante le dépasse, elle est élaguée à 0,015 au lieu de 0,01, puis recalibrée et mesurée de la même façon.

Si les deux passent, la meilleure note sur les phrases longues l'emporte. Si un critère recule nettement, on l'enrichit et on remesure. Les plis et les anciens contrôles informent sans décider. Le contrôle « vocabulaire » reste fermé. Rien n'est mis en ligne sans l'accord du porteur.

## Résultat : u et v passent, u est retenue

2 512 phrases rédigées, une écartée car trop courte. 1 904 apprises, 96 écartées parce que l'annotation ne confirme pas l'intention. Pour la mesure, les deux annotateurs s'accordent sur le statut de 506 phrases sur 511 ; 228 phrases à problème et 254 anodines comptent.

| | s, en ligne | u | v |
|---|---|---|---|
| **Phrases longues :** repérées, sur 228 | 137 | 161 | 161 |
| nommées, sur 228 | 83 | 100 | 101 |
| anodines colorées, sur 254 | 37 | 40 | 41 |
| écart de note avec s, et intervalle | | +8,8 points [4,1 ; 13,9] | +8,4 [3,6 ; 13,6] |
| **Base de référence :** repérées, sur 1 096 | 890 | 907 | 908 |
| nommées, sur 1 096 | 579 | 633 | 631 |
| anodines colorées, sur 1 244 | 213 | 217 | 214 |
| écart de note avec s, et intervalle | | +1,3 point [−0,3 ; 2,9] | +1,6 [0,0 ; 3,3] |
| Seuil calibré | 0,428 | 0,435 | 0,438 |
| Poids compressé, en octets | 1 324 246 | 1 494 675 | 1 480 286 |

Aucun critère ne recule nettement sur les deux bases. **u** l'emporte par la règle : meilleure note sur les phrases longues. L'écart avec v est infime.

Dans les 25 plis, le rappel (+0,2 point) et les fausses alertes (+0,0) ne bougent pas. Les plus fortes baisses y sont D1 (−3,5 points) et F2 (−3,1) ; la base de référence ne les confirme pas (D1 : 38 sur 52 contre 37 ; F2 : 24 sur 35 contre 22).

Réserves : les phrases longues à apprendre et à mesurer viennent de la même méthode et des mêmes consignes, le gain y est donc peut-être flatteur. Au-delà de 45 mots, les anodines colorées passent de 6 à 9 sur 61. Le poids touche la limite de 1,5 Mo : le prochain ajout demandera d'élaguer davantage.
