# Score d'une phrase : proposition d'agrégation

> **Proposition à discuter, rien n'est décidé.** Ce document répond à la question ouverte 2 de la [taxonomie](taxonomie.md) (pondération et agrégation). Les poids ci-dessous sont des hypothèses de départ, à régler sur des jugements humains (voir « Calibration »). Rédigé le 18 décembre 2026.

## Contraintes posées par les décisions

- Le score est compris entre 0 et 1 (décision 1).
- **Ce n'est pas une somme** : un seul critère grave peut suffire à faire chuter la note (décision 2).
- Chaque critère a sa pondération, et chaque niveau de gravité pèse différemment (décision 9).
- Les atouts baissent le score sans l'annuler (décision 5) ; dès qu'un critère est présent, la phrase reste soulignée (décision 15).
- La famille G a sa propre teinte et n'entre pas dans le score rouge (décision 13). Les indicateurs de message n'y entrent pas non plus (décision 12).
- Le registre agit déjà sur les gravités annotées (décision 16) : la formule n'a pas à le reprendre.

## Formule proposée

**1. Poids d'un critère présent.** Chaque critère *c* annoté avec la gravité *g* contribue :

> s(c, g) = w(c) × f(g), avec f(1) = 0,35 ; f(2) = 0,65 ; f(3) = 1.

w(c), entre 0 et 1, dit ce que vaut le critère à pleine gravité. f(g) est commun à tous les critères au départ ; la calibration pourra le rendre propre à chaque critère si les données le justifient.

**2. Combinaison des critères : « ou » probabiliste.**

> S = 1 − ∏ (1 − s(c, g))

Pourquoi cette forme :
- un seul critère fort suffit : une insulte de gravité 3 (w = 1) donne S = 1, quoi qu'il y ait d'autre ;
- le cumul compte, mais avec des rendements décroissants : deux critères à 0,39 donnent 0,63, pas 0,78 ;
- le score reste borné à 1 sans troncature ;
- chaque terme se lit comme « la probabilité que ce critère, à lui seul, fasse mal passer la phrase », ce qui facilite la calibration.

Alternative écartée pour l'instant : le maximum seul (S = max s). Il respecte « pas une somme », mais ignore entièrement le cumul : « Tu es toujours en retard, c'est inadmissible, tu te moques de nous » vaudrait autant que sa pire partie.

**3. Atouts.** Les atouts éclaircissent :

> S' = S × (1 − a), avec a = min(0,30 ; 0,06 × somme des niveaux des atouts).

Trois atouts nets (niveau 2) retirent au plus 30 % du score. Une phrase avec une insulte grave garde au moins 0,70.

**4. Plancher (décision 15).** Si au moins un critère A à F ou H est présent, S' ≥ 0,15, le seuil d'affichage.

**5. Teinte.**

| Score | Affichage |
|---|---|
| < 0,15 | aucun soulignement |
| 0,15 à 0,35 | rouge clair |
| 0,35 à 0,60 | rouge moyen |
| ≥ 0,60 | rouge soutenu |

La famille G suit la même formule avec ses propres poids, pour régler l'intensité de son autre teinte.

## Poids de départ

Hypothèses, ordonnées par ce que la taxonomie et le corpus de connaissances disent de la gravité relative. Elles ne valent que jusqu'à la calibration.

| w | Critères |
|---|---|
| 1,0 | A2 insulte |
| 0,9 | A1 jugement sur la personne, A3 mépris, D1 menace |
| 0,8 | A5 comparaison, D2 ultimatum |
| 0,7 | A4 condescendance, B2 intention prêtée, C3 culpabilisation, C4 contre-attaque, E1 vécu nié, F1 ironie |
| 0,6 | B3 généralisation, C1 reproche, C2 émotion imputée, D3 exigence, E2 question accusatrice, F2 sous-entendu, F3 faux adoucissement, F4 tiers pris à témoin |
| 0,5 | B4 prédiction sombre, C5 choix nié, D4 obligation, H1 intensité graphique, H2 grossièreté |
| 0,4 | B1 évaluation présentée comme un fait, D5 conseil non sollicité, E3 réponse à côté |
| 0,3 | B5 ressenti-jugement (décision 11 : pondération faible) |
| G | G1 0,5 ; G2 0,5 ; G3 0,6 (teinte G seulement) |

Exemples avec ces poids :

| Phrase | Annotation | Score | Teinte |
|---|---|---|---|
| « Je me sens un peu mise à l'écart. » | B5:1 | 0,11 → plancher 0,15 | clair |
| « Tu es toujours en retard. » | B3:2 | 0,39 | moyen |
| « Tu as encore oublié, comme toujours, c'est pénible. » | B3:2 C1:2 | 0,63 | soutenu |
| « Je suis inquiète, tu ne rentres jamais à l'heure. » | B3:2, atout P2:2 | 0,39 × 0,88 = 0,34 | clair |
| « Espèce d'incapable. » | A2:3 | 1,00 | soutenu |
| « Je maintiens ma demande de remboursement. » | aucun critère | 0 | aucun |

## Ce que le modèle local apprend

Deux options, à trancher avec l'architecture du modèle :
- **Score calculé** : le classifieur prédit critères et gravités, et le score s'en déduit par la formule. Cohérence garantie entre la carte (critères affichés) et la couleur, mais les erreurs du classifieur se répercutent sur la teinte.
- **Score appris** : la formule, appliquée aux annotations, fournit la cible d'une régression apprise directement. Plus robuste aux critères mal reconnus, mais la couleur peut contredire la carte (rouge soutenu avec un seul critère léger affiché).

Proposition : score calculé en V1, plus simple à expliquer (« cette phrase est rouge parce que… ») et cohérent avec la carte ; mesurer ensuite si une régression directe gagne assez pour justifier l'écart.

## Calibration

Le démonstrateur garde les poids de départ : ce sont des hypothèses assumées, publiées comme telles. La calibration viendra de l'outil de relecture collaborative, qui demandera aux relecteurs, en plus des codes, une note globale de gêne :
- la gêne (0 à 3) dit, pour chaque phrase, à quel point elle risque de mal passer, notée avant de regarder les codes ;
- on ajuste w et f pour que S approche gene / 3, par moindres carrés sous contraintes (w entre 0 et 1, f croissante), critère par critère dès qu'il a assez d'occurrences, famille par famille sinon ;
- les seuils de teinte se placent aux frontières entre gene 0, 1, 2 et 3.

Il faut au moins une trentaine d'occurrences par critère pour un poids propre ; les poids resteront fixés par famille tant que les relectures ne seront pas assez nombreuses. Un [échantillon de 62 phrases](../experiences/2026-12-18-annotation-humaine/README.md) est prêt pour être le premier lot proposé à la relecture.

## Premier essai sur le lot 2

Appliquée aux 190 phrases du [lot 2](../experiences/2026-12-17-pilote-annotation/lot2/README.md) (`python -m outils.score <annotations>`, implémentation dans [outils/score.py](../outils/score.py)) :

| Teinte | Annotateur Opus | Annotateur Sonnet |
|---|---|---|
| aucune (y compris les phrases G seules) | 134 (71 %) | 136 (72 %) |
| clair | 14 (7 %) | 15 (8 %) |
| moyen | 34 (18 %) | 30 (16 %) |
| soutenu | 8 (4 %) | 9 (5 %) |

Les deux annotations donnent la même teinte pour 178 phrases sur 190, et ne s'écartent jamais de plus d'un cran. La formule ne crée donc pas d'instabilité au-delà de celle des annotations. La répartition est plausible pour des messages dont un tiers est sans problème, mais seule la comparaison avec la gêne humaine dira si les poids sont justes.

## Questions pour le porteur

1. La forme « ou » probabiliste convient-elle, ou faut-il que le pire critère domine encore plus (maximum plus un petit bonus de cumul) ?
2. L'effet maximal des atouts (−30 %) est-il le bon ordre de grandeur ?
3. Score calculé ou score appris en V1 ?
