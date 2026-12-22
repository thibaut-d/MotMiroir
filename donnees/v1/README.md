# Base v1 : pilote ciblé sur les critères rares

Constituée le 19 décembre 2026 avec la taxonomie révisée le même jour (décisions 21 à 35). Conception : [spécification du pilote](../../docs/superpowers/specs/2026-12-19-base-v1-pilote-design.md).

600 messages, 2 486 phrases :
- **1 à 300** : les messages de la v0, réannotés avec le guide révisé. Leurs anciennes annotations restent dans [v0](../v0/README.md).
- **301 à 600** : 300 nouveaux messages. Parmi eux, 200 visent chacun un critère rare ; les 100 autres sont tirés comme en v0.

## Fabrication

1. **Plan** ([plan.json](plan.json), `python -m outils.plan_generation --cible 2027 301 donnees/v1/plan.json`) :
   - 22 critères visés, 9 ou 10 messages chacun : A2, A3, A4, A5, B4, B5, C2, C3, C4, C5, D2, D5, E1, E3, F1, F2, F3, F4, G1, G3, H1, H2 ;
   - registres répartis en tourniquet par critère ;
   - chaque emplacement ciblé reçoit une description du phénomène en langage courant (`phenomene`), sans code. **Défaut relevé en relecture** : plusieurs descriptions reprenaient des citations du guide (« sans vouloir te vexer », « je n'y peux rien »…), et 16 messages ciblés les reproduisent presque mot pour mot. Le test refuse désormais toute citation du guide et les descriptions ont été réécrites (commit 18221d5) ; `plan.json` garde les descriptions utilisées pour cette version ;
   - 100 emplacements libres avec les proportions de la v0.
2. **Rédaction** : trois rédacteurs Claude Sonnet, 100 messages chacun, sans accès au guide, avec la consigne de la v0. Pour les emplacements ciblés, ils ont reçu en plus : « le message contient ce phénomène une fois, naturellement, au milieu d'un message réaliste ». Les rédacteurs n'ont jamais vu `phenomene_code`, réinjecté ensuite depuis le plan.
3. **Annotation** : les 600 messages sont annotés indépendamment par Claude Opus et Claude Sonnet, en six tranches. Les annotateurs avaient le guide complet et une copie sans `cible`, `theme`, `phenomene` ni `phenomene_code` (`outils/copie_annotateurs.py`). Ils n'avaient pas accès aux annotations de la v0.
4. **Fusion** : `python -m outils.fusion_annotations donnees/v1 --splits donnees/v0/base.jsonl`. Les messages 1 à 300 gardent leur jeu de la v0, ce qui laisse le test gelé en place. Les nouveaux sont répartis entre eux (240 / 30 / 30).
5. **Mesures** : `python -m outils.mesures_base donnees/v1/base.jsonl --avant donnees/v0/base.jsonl`.

## Le ciblage fonctionne

Le consensus des deux annotateurs retrouve le critère visé dans **180 des 200 messages ciblés (90 %)**. Le seuil fixé était 70 %.

| Critère visé | Retrouvé |
|---|---|
| A2, A4, A5, B5, C2, C4, D2, D5, E1, F1, F3, F4, H1, H2 | tous |
| C5 | 8/9 |
| A3, B4, C3, G3 | 7/9 |
| E3 | 6/9 |
| F2, G1 | 5/9 |

Sur les 20 échecs, 14 ont été codés comme un critère voisin (demande floue chargée de reproche notée F2 au lieu de G1, fin de non-recevoir notée D2 au lieu de E3, fausse question notée F1 ou E2 au lieu de F2, « ça finira mal si vous continuez » noté D1 au lieu de B4) ; 6 n'ont reçu aucun critère commun. Le critère visé a été codé par un seul annotateur dans 4 cas, et mis seulement en `incertain` dans 7 autres. Ces frontières sont à préciser dans le guide.

**Situations neutralisées.** Dans 14 messages ciblés, la `situation` visible des annotateurs annonçait le comportement visé (« en le comparant à une autre bénévole »). Ces situations ont été neutralisées et les 14 messages réannotés par deux nouveaux agents : tous restent retrouvés.

Les messages libres restent cohérents avec leur cible :
- les 35 « sans problème » ne portent aucun critère ;
- les 30 « nets » et les 10 « forts » ont tous au moins une phrase rouge ;
- les 10 « sous-affirmations » ne portent que la famille G ;
- les 15 « légers » sont partagés : 7 rouges, 7 sans critère, 1 en famille G.

**Réserve.** Les messages ciblés sont souvent nets, parfois proches d'un exemple de manuel (« je sais que c'est difficile à comprendre pour toi »). C'est le risque que l'option A devait limiter. Il est atténué mais pas écarté. Dans 88 des 200 messages ciblés, le consensus ne porte que le critère visé. Un classifieur pourrait apprendre des formulations trop typées. Une relecture humaine d'un échantillon le dira.

## Accord entre les deux annotateurs

| Mesure | v1 entière | Nouveaux (301-600) | v0 réannotée | v0 d'origine |
|---|---|---|---|---|
| Kappa « phrase rouge ou non » | 0,927 | 0,926 | 0,928 | 0,93 |

Kappa par famille :

| Famille | A | B | C | D | E | F | G | H |
|---|---|---|---|---|---|---|---|---|
| Nouveaux (301-600) | 0,93 | 0,91 | 0,84 | 0,89 | 0,87 | 0,88 | 0,90 | 0,97 |
| v0 réannotée | 0,84 | 0,86 | 0,79 | 0,87 | 0,82 | 0,76 | 0,95 | 0,82 |
| v0 d'origine | 0,81 | 0,88 | 0,73 | 0,89 | 0,79 | 0,69 | 0,95 | 0,86 |

Le kappa « rouge ou non » est de 0,927 : **juste sous le seuil de 0,93, qui n'est donc pas atteint à la lettre** (aucun intervalle de confiance n'a été calculé). À messages égaux, la révision du guide fait progresser les familles les moins stables : C de 0,73 à 0,79, F de 0,69 à 0,76. Les nouveaux messages, plus nets, s'annotent encore mieux.

## Effet de la révision du guide sur la v0

Mêmes 300 messages, annotés avec l'ancien puis avec le nouveau guide :

| Mesure | Avant | Après |
|---|---|---|
| Kappa rouge | 0,93 | 0,93 |
| Kappa famille C / E / F | 0,73 / 0,79 / 0,69 | 0,79 / 0,82 / 0,76 |
| D1 (phrases ; kappa) | 56 ; 0,94 | 51 ; 0,92 |
| F1 (phrases ; kappa) | 19 ; 0,77 | 20 ; 0,76 |
| F1 de gravité 3 en formel et professionnel (annotations) | 6 | 0 |
| C1 (phrases ; kappa) | 65 ; 0,72 | 70 ; 0,79 |
| D1 mis en `incertain` | 15 | 21 |

- **Décision 22 (ironie)** : l'effet est net, le « sarcasme méprisant » automatique a disparu.
- **Décision 21 (démarches)** : D1 baisse un peu, mais les annotateurs hésitent davantage. La police, la plainte sur un simple soupçon et les RH ne sont pas citées.
- **Décision 28 (« toujours pas »)** : plus aucun C1 ne repose sur une relance factuelle. La hausse de C1 vient d'autres phrases et s'accompagne d'un meilleur accord.

## Effectifs

Critères du consensus, par nombre de phrases : B3 137, C1 124, G2 113, B1 92, D1 90, A1 68, F1 55, B2 43, D3 42, A3 40, F2 37, D2 37, G3 35, A4 30, E2 29, F4 29, H1 28, G1 27, C4 27, D4 25, A2 24, B4 23, H2 21, C3 21, D5 20, C2 17, E1 17, A5 13, E3 12, F3 12, B5 11, C5 10.

Plus aucun critère n'est absent : A5, B5, C5 et E1 passent de 0 à 10 à 17 phrases. **Dix-huit critères restent toutefois sous la trentaine d'occurrences** que demande [score.md](../../docs/score.md) pour un poids propre. Il manque 174 phrases au total pour les porter tous à 30. Avec un rendement observé d'environ une phrase par message ciblé, cela représente quelque 200 messages ciblés de plus, en donnant plus de poids à C5, B5, F3, E3 et A5.

## Hésitations

Les points où le guide révisé a fait hésiter les douze annotateurs sont dans [hesitations.md](hesitations.md). Les plus fréquents :
- la décision 35 attribue I4 (disproportion) à des messages d'une ou deux phrases faits de précautions : il faut un plancher de longueur ;
- on ne sait pas si la gravité fixée par une décision (F1 1 pour « je suppose que ») s'entend avant ou après l'ajustement de registre ;
- le +1 de registre porte A4 et D5 à 3 trop facilement, comme F1 avant la décision 22 ;
- la décision 24 (cumul) est appliquée de façon inégale aux listes : sacrifices, précautions empilées, minimisations ;
- I1 en professionnel : une seule formule manquante n'a pas de règle ;
- les démarches non citées (police, plainte sur soupçon, RH) ;
- la frontière entre G1, G2 et G3 quand l'auteur minimise une plainte.

## Coût

Environ 3,2 millions de jetons :
- 0,39 million pour la rédaction (trois agents) ;
- 2,82 millions pour l'annotation (douze agents, environ 235 000 chacun, dont la lecture du guide).

Par message annoté, le coût est un peu plus élevé qu'en v0 : le guide s'est allongé.

## Variantes pour l'entraînement

Le dossier [augmentation](augmentation/) contient des phrases écrites par Claude Sonnet à partir de messages hors test gelé. Elles ne font pas partie de la base et ne servent jamais à évaluer.
- [positifs](augmentation/positifs/consignes.md) : 861 variantes de phrases à critère rare, dont 696 utilisées. Celles qui portent C4, E2 ou E3 sont écartées, car leurs étiquettes tiennent mal sur une phrase isolée.
- [pilote](augmentation/pilote/consignes.md), [pilote 2](augmentation/pilote-2/consignes.md) et [essai 3](augmentation/pilote-3/consignes.md) : essais de paires minimales.
- [paires](augmentation/paires/consignes.md) : 205 paires, dont 139 retenues au tri. Elles n'ont pas réduit les fausses alertes de façon démontrée et ne servent pas au modèle livré.

## Phrases de contrôle pour les citations

Le dossier [citations](citations/consignes.md) contient deux lots de 50 phrases écrites par Claude Sonnet pour vérifier la règle des propos rapportés. Elles ne servent jamais à l'entraînement. Les deux lots ont été lus : une nouvelle version de la règle demanderait des phrases nouvelles.
