# Base de test de référence

Demandée par le porteur le 24 décembre 2026. Écrit avant la rédaction des phrases.

## Pourquoi

Les quatre jeux de mesure (615 phrases à problème, 245 anodines) ont été écrits pour vérifier des corrections précises. Cinq classes y pèsent 39 %, d'autres sont absentes ou presque (D5, C5, B5 : 0 ; C4, D4 : 2). Trois viennent des campagnes qui ont nourri le modèle en ligne, le quatrième de celle des nouveaux modèles. L'ancienne règle refusait un modèle pour une phrase d'écart.

## Construction

- **2 560 cases**, tirées par programme avant la rédaction (`outils/reference.py`) : 40 phrases pour chacun des 32 critères, 640 anodines voisines d'un critère (20 par critère) et 640 anodines ordinaires (actes de parole variés).
- **Sous-cas** : ceux de la rubrique « Inclut » de la taxonomie, à parts égales dans chaque critère.
- **Croisements** tirés indépendamment de la classe, à parts égales : registre, domaine de vie, longueur, style d'écriture, forme de phrase, profil de l'auteur.
- **Vocabulaire** : huit mots proposés par case, au moins un employé. Ils viennent de la liste de fréquence de fastText, pas de nos données ; chacun n'est proposé qu'une fois, au hasard de la classe.
- **Indépendance** : les rédacteurs (trois LLM différents) ne lisent que la taxonomie, leurs cases et les consignes. Une phrase proche d'une phrase déjà connue (80 % de mots communs) est écartée.
- **Étiquettes** : deux annotateurs à l'aveugle, de deux modèles différents, sur toutes les phrases. Le statut est celui qu'ils donnent tous les deux ; sinon la phrase est écartée. Un critère est retenu si deux des trois avis (intention, deux annotateurs) le donnent.
- **Complément** : un seul, pour les classes tombées sous 25 phrases et les zones mal couvertes.
- **Usage** : jamais apprise, jamais employée pour régler un seuil. Elle sert à décider ; chaque usage est noté ici.
- **Lot 06 absent.** Son rédacteur a été arrêté par les protections du modèle (motif affiché : `[bio]`). Ses 256 cases ne sont pas réécrites. Il en reste 2 304 : 34 à 40 par critère, et les 136 sous-cas gardent chacun au moins 4 cases.

## Vérifier la couverture

Avant de lire le moindre résultat de modèle, face aux phrases existantes (base, corpus de 2021, ajouts) :
- vecteurs de phrase (moyenne pondérée des vecteurs fastText) puis t-SNE, pour voir ;
- mesure dans l'espace d'origine, car t-SNE déforme les distances : part des groupes de phrases existantes (k-means) que la base de test atteint, comparée à un tirage au hasard de même taille et aux quatre anciens jeux ;
- vocabulaire : mots distincts à taille égale, part de mots inconnus des modèles.

Limite : ces vecteurs voient surtout le sujet et les mots, peu l'intention. L'équilibre des intentions vient du plan.

### Première mesure et complément

2 304 phrases annotées deux fois : accord de 98,1 % sur la présence d'un problème (kappa 0,96), 51 désaccords écartés, au moins 29 phrases retenues par critère. Aucune classe n'est donc à compléter.

Couverture : 181 groupes sur 200 atteints (90,5 %), contre 80,5 % pour les anciens jeux et 99,8 % pour un tirage au hasard de même taille. À nombre égal (860), la base n'en atteint que 77,9 % : elle couvre plus parce qu'elle est plus grosse. Les 19 groupes manqués parlent surtout de salutations et de noms, de remerciements, d'émotions dites à la première personne et de traits de caractère.

Le complément unique, fixé avant tout résultat de modèle : 192 cases (3 problèmes par critère, 48 voisines, 48 ordinaires) sur 14 sujets tirés de ces groupes, avec des mots jamais proposés, deux rédacteurs et la même double annotation. Comme il vise ces groupes, la couverture mesurée ensuite est en partie acquise d'avance.

## Règle de décision

Modèle en ligne (seuil 0,5), q (0,446) et r (0,452), seuils déjà fixés. Écarts appariés, intervalles à 95 % par rééchantillonnage des phrases, dans chaque classe.

- **Note** : moyenne par critère des phrases à problème colorées, moins la part d'anodines colorées. La famille G n'est pas « à problème » au sens de la couleur : elle est comptée à part.

Un nouveau modèle remplace le modèle en ligne si :
1. sa note est meilleure, et la borne basse de l'écart ne descend pas sous −2 points ;
2. ni les phrases repérées, ni les phrases bien nommées, ni les anodines colorées ne reculent nettement (intervalle entièrement du mauvais côté) ;
3. aucun critère ne recule nettement (test apparié exact, 5 %, corrigé de Holm sur les critères) ;
4. il pèse au plus 1,5 Mo compressé.

S'il y en a deux, la meilleure note l'emporte. Les anciens jeux et les plis ne décident plus ; ils restent affichés. Le contrôle « vocabulaire » reste fermé.

**Limites.** Phrases écrites et annotées par des LLM : la base mesure la largeur, pas la ressemblance avec de vrais messages. Avec 40 phrases, seule une forte chute d'un critère se voit. Les proportions sont égales entre classes, pas réalistes.

## Résultat : q et r acceptés, q retenu

**Base finale.** 2 496 phrases rédigées, 55 désaccords écartés, 2 441 retenues : 1 096 à problème, 1 244 anodines, 101 effacées (famille G seule). 31 à 90 phrases par critère.

**Couverture** (moyenne de cinq découpages en 200 groupes, figés sur les phrases existantes ; la première mesure n'était pas comparable d'un passage à l'autre et a été corrigée avant tout résultat de modèle) : 88,2 % sans le complément, 90,5 % avec, contre 76,2 % pour les anciens jeux et 99,7 % pour un tirage au hasard de même taille. À 860 phrases : 76,8 %, comme les anciens jeux. 6 188 mots distincts, 25,6 % absents de toutes les phrases existantes.

| | En ligne | q | r |
|---|---|---|---|
| Repérées, sur 1 096 | 874 | 886 | 874 |
| Bien nommées, sur 1 096 | 432 | 496 | 497 |
| Anodines colorées, sur 1 244 | 304 | 253 | 256 |
| Écart de note, points (95 %) | | +5,6 (3,6 à 7,7) | +4,2 (2,2 à 6,1) |
| Écart d'anodines colorées, points | | −4,1 (−5,5 à −2,7) | −3,9 (−5,2 à −2,5) |
| Critères en recul net | | aucun | aucun |
| Ko compressés | 854 | 1 210 | 1 167 |

Les quatre conditions sont remplies par q et r ; q a la meilleure note. H1 reste en baisse sans que l'écart dépasse le hasard (29, puis 26 et 27 sur 39).

**À retenir.** Environ une anodine sur cinq reste colorée ici, contre 4,4 % hors pli : les phrases anodines de cette base sont plus variées, et la moitié ressemblent exprès à un problème. Le plafond du calibrage ne dit donc rien du taux sur des phrases vraiment nouvelles.

## Adoption de q (24 décembre 2026)

Le porteur a accepté l'adoption. Le modèle livré est refait par `entrainement.mesure_vocabulaire --adopter` ; ses poids et son seuil (0,446) sont ceux du q mesuré ici. Le site cite désormais la base de référence (`entrainement/mesure-livre.json`).

Mesurés après la décision, pour information, les anciens contrôles déjà ouverts montrent un échange : 414 problèmes colorés sur 444 contre 398, mais 76 anodines colorées sur 297 contre 63. C'est l'inverse du gain mesuré ici sur les anodines, et il est publié sur la page Méthode.
