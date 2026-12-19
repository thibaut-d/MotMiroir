# Base v1, pilote ciblé — conception

Validé par le porteur le 19 décembre 2026.

## Pourquoi

La base v0 (300 messages) a deux limites (voir [donnees/v0/README.md](../../../donnees/v0/README.md)) :

1. **Déséquilibre.** Vingt-deux critères des familles A à H ont moins de 30 occurrences dans le consensus, dont quatre aucune (A5, B5, C5, E1). Un classifieur ne peut pas les apprendre, et [score.md](../../score.md) demande une trentaine d'occurrences par critère pour lui donner un poids propre.
2. **Guide révisé.** La v0 a été annotée avant les décisions 21 à 35 de la [taxonomie](../../taxonomie.md). La base ne doit pas mélanger deux versions du guide.

Le pilote vérifie, à petite échelle (environ 3 millions de jetons), qu'on sait faire apparaître les critères rares sans fausser la base, avant de passer à quelques milliers de messages.

## Objectifs

- Une base v1 de 600 messages annotés avec un seul guide : les 300 messages de la v0, réannotés, et 300 nouveaux.
- 200 nouveaux messages qui visent chacun un critère rare ; 100 tirés comme en v0.
- Mesurer si le ciblage fonctionne et si la révision du guide a amélioré l'accord.

## Non-objectifs

- Pas de passage à l'échelle dans ce pilote.
- Pas de ciblage des indicateurs de message (famille I) ni des atouts.
- Pas de variantes des cas difficiles pour l'entraînement (décision 18).
- Pas de modification du guide pendant l'annotation ; les nouvelles hésitations sont consignées pour la révision suivante.

## Anti-objectifs

- Des phrases « de manuel » : si les messages ciblés ressemblent aux exemples des fiches, le classifieur apprendrait le guide plutôt que la langue.
- Une base où chaque message porte un défaut : le modèle apprendrait à toujours colorer.
- Modifier la v0 publiée : elle reste figée dans `donnees/v0/`.

## Approches envisagées pour le ciblage

| Approche | Effet | Décision |
|---|---|---|
| **A. Phénomène décrit en langage courant dans le plan**, sans code ni fiche | Le rédacteur reste à l'écart du guide ; la cible n'est pas garantie | **Retenue** |
| B. Fiche du critère donnée au rédacteur | Cible garantie, mais phrases de manuel et faciles à annoter | Écartée |
| C. Deux ou trois phrases d'exemple au rédacteur | Compromis, avec un risque de recopie | Écartée |

## Ce qui est décidé

1. **Plan.** `outils/plan_generation.py` gagne un mode ciblé. Pour la v1 :
   - 200 emplacements ciblés, répartis également entre les 22 critères rares (A2, A3, A4, A5, B4, B5, C2, C3, C4, C5, D2, D5, E1, E3, F1, F2, F3, F4, G1, G3, H1, H2), soit 9 ou 10 chacun. Chaque emplacement reçoit un champ `phenomene` : une phrase en langage courant, sans code ni terme de la taxonomie, et un champ `phenomene_code` réservé au contrôle. Les registres sont répartis de façon équilibrée par critère.
   - 100 emplacements tirés comme en v0 (mêmes proportions de cibles).
   - Identifiants de 301 à 600, graine fixe.
2. **Rédaction.** Trois rédacteurs Sonnet, 100 messages chacun, avec la consigne de la v0, plus : « le message doit contenir ce phénomène une fois, naturellement, au milieu d'un message réaliste ; le reste du message peut être sans problème ». Le rédacteur ne lit pas la taxonomie.
3. **Annotation.** Opus et Sonnet annotent indépendamment, avec le guide révisé, une copie sans `cible`, `theme`, `phenomene` ni `phenomene_code`. Les 300 messages de la v0 sont réannotés de la même façon.
4. **Fusion.** `donnees/v1/base.jsonl` contient les 600 messages. La fusion conserve `phenomene` et `phenomene_code`. Les messages de la v0 gardent leur répartition (entraînement, validation, test) ; les nouveaux sont répartis entre eux, avec la même graine, pour ne pas déplacer un message du test gelé.
5. **Mesures** (dans `donnees/v1/README.md`) :
   - taux de réussite du ciblage : part des messages ciblés où le consensus porte le critère visé, par critère ;
   - accord entre annotateurs, global et par famille, comparé à la v0 ;
   - v0 avant et après révision : effectifs de D1, F1, C1 et accord sur ces critères ;
   - effectifs par critère dans la v1.
6. **Critère de réussite.** Ciblage trouvé par le consensus dans au moins 70 % des messages ciblés, et kappa « rouge ou non » au moins égal à celui de la v0 (0,93). Les critères sous 50 % sont listés avec la cause probable (consigne mal comprise, critère confondu avec un voisin, frontière du guide).

## Laissé au réalisateur

- La formulation exacte de chaque `phenomene` (plusieurs variantes par critère, pour éviter un message stéréotypé).
- Le découpage des tranches et le nombre d'agents, tant que chaque rédacteur ne voit qu'un tiers des emplacements et que les annotateurs sont indépendants.
- Les tests unitaires des outils modifiés.
