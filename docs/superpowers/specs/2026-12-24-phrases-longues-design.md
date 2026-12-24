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
