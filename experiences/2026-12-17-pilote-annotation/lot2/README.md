# Lot 2 : messages réalistes, guide corrigé

## Protocole

- 45 messages (190 phrases), 15 par registre, écrits par un agent qui n'a pas lu la taxonomie : [messages.json](messages.json). Chaque message a une `situation` neutre. Le rédacteur juge 16 messages sans problème.
- Guide : [taxonomie](../../../docs/taxonomie.md) après les corrections du premier lot (règles 18 et 19, registres chiffrés, ordre des ajustements).
- Deux annotateurs indépendants, Claude Opus et Claude Sonnet. Difficultés : [difficultes-opus.md](difficultes-opus.md), [difficultes-sonnet.md](difficultes-sonnet.md).
- Comparaison : [comparer.py](comparer.py), sortie dans [resultats.txt](resultats.txt).

## Résultats

| Mesure | Valeur |
|---|---|
| Phrase colorée en rouge ou non (critère A à F ou H) | accord 186/190, kappa 0,95 |
| Même ensemble de critères | 176/190 |
| Même gravité sur les critères communs | 67/78 ; écart d'au plus 1 niveau : 78/78 |
| Kappa par famille | A 0,95 ; B 0,89 ; C 0,72 ; D 0,96 ; E 1,00 ; F 0,94 ; G 1,00 ; H 0,85 |
| Messages sans rouge | 20 chez chacun, les mêmes |
| Messages jugés sans problème par le rédacteur | 16/16 sans rouge chez les deux annotateurs |

Les 4 messages sans rouge que le rédacteur jugeait problématiques (3, 17, 27, 37) relèvent tous de la sous-affirmation (famille G) : ils seraient soulignés dans l'autre teinte, conformément à la décision 13.

Critères les moins stables : C3 (kappa 0,50), D2 et H2 (0, sur 2 occurrences chacun), B1 (0,66). Indicateurs : 6 messages sur 9 identiques, désaccords sur I1 et I3.

## Limites

Les deux annotateurs sont des modèles Claude : leur accord, très élevé, ne dit rien de l'accord avec des personnes. Le guide est désormais assez clair pour un LLM ; la prochaine mesure utile est une annotation humaine d'un échantillon.

## Points du guide à corriger (relevés par les deux annotateurs)

1. **D1 en registre proche.** Le +1 du tableau parle d'une « démarche annoncée » ; il ne dit rien d'un retrait ou d'une privation (« je vais arrêter de te proposer des sorties », console confisquée).
2. **Démarche légitime mêlée de pression en formel.** « Je ne voudrais pas en arriver à des démarches officielles », « sinon fourrière », « je résilie et je fais tourner l'histoire » : le tableau dit 0 pour une démarche calme, la fiche D1 exige aussi une issue.
3. **Humour complice hors F1.** La taquinerie entre proches touche aussi B3, C1 et H1 (« t'es toujours en retard 😅 »).
4. **F3 sur deux phrases.** La précaution et son démenti sont parfois dans deux phrases ; la règle 1 interdit d'emprunter à une autre phrase.
5. **Atténuateur ironique.** « Peut-être pourriez-vous demander à quelqu'un qui sait lire un relevé » : l'atténuateur fait baisser une phrase méprisante.
6. **Plancher et registre.** « Souvent toléré » (−1) ne peut pas faire tomber à 0 selon l'étape 4 : à confirmer ou à changer.
7. **Gravités de base incohérentes.** G2 « je suis nulle » vaut 1 dans les cas difficiles et 2 dans la fiche ; H1 majuscules + « !!! » : 2 selon la fiche, 3 selon la règle 16.
8. **I3.** Les descripteurs intègrent déjà le contexte (groupe familial = 2), le registre ajoute +1 ; cas non couverts : assemblée générale, association de consommateurs, publication dans un groupe.
9. **Frontières.** P4 1 et D3 1 (« merci de … immédiatement ») ; A3 et A4 (indices en double) ; B3 sur un absolu peut-être exact (« à chaque appel ») ; « merci de faire le nécessaire » (P4 ou G1).
10. **Propos prêté par avance.** « Ne me fais pas le coup du "j'avais pas vu" » : la règle 4 ne le couvre pas.

## Corrections apportées au guide (18 décembre 2026)

1. **D1 en proche** : une limite éducative proportionnée, annoncée avec son issue, est de la fermeté (0) ; le retrait d'une relation ou d'une aide pour punir vaut D1 gravité 1, ou 2 s'il est dit en représaille. Le +1 du registre proche ne vise que les démarches extérieures (avocat, police, plainte).
2. **Démarche légitime mêlée de pression** : en formel, une démarche prévue par une procédure et annoncée calmement vaut 0, même sans issue explicite ; la représaille ou l'exposition ajoutée s'annote seule ; une démarche évoquée sans être nommée reste D1 gravité 1.
3. **Taquinerie complice** : nouvelle règle 20. En proche, sans grief réel, A3, B3, C1, F1 et H1 baissent d'un niveau, et une gravité 1 tombe à 0.
4. **F3 sur deux phrases** : on annote la phrase qui dément la précaution (règle 1).
5. **Atténuateur ironique** : une politesse qui sert l'attaque ne baisse pas la gravité.
6. **Plancher et registre** : « pèse peu », « souvent toléré », « peut être complice » peuvent faire tomber une gravité 1 à 0.
7. **Gravités de base** : G2 de gravité 1 pour une autodévalorisation idiomatique qui accompagne une excuse, 2 quand elle disqualifie sa propre demande ; H1 de gravité 3 réservé au cri de toute la phrase, la fiche l'emportant sur la règle 16.
8. **I3** : plus d'ajustement en proche, les descripteurs intègrent déjà l'audience ; cas ajoutés (assemblée générale, association de consommateurs, avis public, message de groupe).
9. **Frontières** : « merci de … immédiatement » sans urgence réelle est D3 gravité 1 ; « c'est simple pourtant » est A3, sauf s'il précède une explication imposée (A4) ; absolu borné à une série précise : 0, absolu non borné sur un service : B3 gravité 1 ; « merci de faire le nécessaire » : 0 si l'action est dite ailleurs, sinon G1 gravité 1.
10. **Propos prêté par avance** : nouveau cas de la règle 4, annoté B2 gravité 2.

Ces corrections sont vérifiées sur un [lot 3](../lot3/README.md) écrit pour l'occasion.
