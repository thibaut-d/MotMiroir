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
