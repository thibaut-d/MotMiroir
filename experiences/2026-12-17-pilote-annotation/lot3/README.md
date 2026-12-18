# Lot 3 : vérification des corrections du lot 2

## Protocole

- 36 messages (85 phrases), 12 par registre, dont 15 en contexte de travail, écrits par un agent qui n'a pas lu la taxonomie : [messages.json](messages.json). Le rédacteur a ciblé les zones corrigées après le lot 2 : conséquences annoncées entre proches et en formel, taquinerie, précautions démenties, politesse ironique, absolus, effacement, majuscules, copies et messages de groupe, excuses anticipées. Son diagnostic, message par message : [redacteur.md](redacteur.md) ; il juge 15 messages sans problème.
- Guide : [taxonomie](../../../docs/taxonomie.md) après les dix corrections du lot 2 (dont la règle 20).
- Deux annotateurs indépendants, Claude Opus et Claude Sonnet. Difficultés : [difficultes-opus.md](difficultes-opus.md), [difficultes-sonnet.md](difficultes-sonnet.md).
- Comparaison : [comparer.py](comparer.py), sortie dans [resultats.txt](resultats.txt).

## Résultats

| Mesure | Lot 3 | Lot 2, pour mémoire |
|---|---|---|
| Phrase colorée en rouge ou non | accord 83/85, kappa 0,95 | 186/190, kappa 0,95 |
| Même ensemble de critères | 77/85 (91 %) | 176/190 (93 %) |
| Même gravité sur les critères communs | 44/49 ; écart d'au plus 1 : 49/49 | 67/78 ; 78/78 |
| Messages jugés sans problème par le rédacteur, sans rouge | Opus 15/15, Sonnet 14/15 | 16/16 chez les deux |
| Messages problématiques selon le rédacteur sans aucun critère | aucun | 4 (G seuls) |

Kappa par famille : A 0,66 ; B 0,86 ; C 0,85 ; D 1,00 ; F 0,95 ; G 0,94 ; H 0,94. Le seul message « sans problème » coloré par Sonnet (18, livraison non arrivée : « personne ne nous a prévenus ») porte un B3 de gravité 1 discutable.

Le lot 3 est plus difficile que le lot 2 : il vise exprès les frontières. L'accord s'y maintient au même niveau, ce qui indique que les corrections tiennent. Les désaccords restants (8 phrases) portent sur des frontières fines : A1 ou B1 pour « tu cuisines comme un pied », D2 ajouté à une menace avec délai, « merci de faire le nécessaire », reproche implicite d'un constat daté.

Avec la [proposition de score](../../../docs/score.md), la répartition des teintes est identique chez les deux annotateurs pour « aucune » (54) et « soutenu » (12) ; « clair » et « moyen » échangent deux phrases.

## Corrections apportées au guide après ce lot

1. **F1 en proche** : la baisse du tableau des registres ne s'applique qu'aux conditions de la règle 20 (les deux annotateurs avaient lu la contradiction différemment).
2. **C1 et fait compté** : un fait daté ou compté sur un acte du destinataire, sans mot de faute ni marqueur de reproche, est P1 seul.
3. **« Je dis ça pour toi »** après une critique : A4 gravité 1.
4. **« Merci de faire le nécessaire »** : 0 aussi quand la solution du problème décrit va de soi.
5. **« Je me verrai contraint de »** devant une démarche légitime : formule figée, ni D1 ni C5.
6. **D1** : menace de quitter la relation ou d'en retirer les enfants, 3 ; sanction éducative sans issue, 2 ; plusieurs sanctions distinctes dans une phrase, 3 ; un délai court suivi d'une sanction est D1 seul, D2 demandant d'autres mots qui ferment la discussion.
7. **I3** : message de groupe sans nom mais visant des membres identifiables, 1 ; menace de diffusion sur plusieurs plateformes, 3 ; les cas fréquents l'emportent sur le tableau des registres.
8. **P4** : l'offre de l'auteur soumise à l'accord de l'autre vaut P4 niveau 2.
9. **A1 et B1** : une activité habituelle jugée globalement vise une compétence (A1) ; un résultat précis jugé reste B1.
10. **G2 et P4** peuvent coexister ; excuses qui occupent l'essentiel du message : I4 gravité 1.
11. **Urgence réelle** : un logement privé de chauffage ou d'eau chaude depuis plusieurs jours en est une (P4, pas D3).
12. **Règle 4** : un texte entre guillemets écrit par l'auteur lui-même (question à inscrire à un ordre du jour) n'est pas un propos rapporté.

Restent sans règle, faute d'occurrences suffisantes : la condescendance répétée sur plusieurs phrases (une gravité par phrase, rien au niveau du message), et le choix entre F3 seul ou F3 et C3 quand une précaution annonce une culpabilisation.

## Suite

L'accord entre deux modèles Claude est désormais stable autour de 0,95 sur la décision principale. Le guide est assez stable pour annoter la base du démonstrateur. La mesure de l'accord avec des personnes viendra de l'outil de relecture collaborative ; un [échantillon](../../2026-12-18-annotation-humaine/README.md) est prêt pour en être le premier lot.
