# Base v0 : premier lot de 300 messages

Constituée le 18 décembre 2026 avec la taxonomie du même jour (après les corrections des [lots 2 et 3](../../experiences/2026-12-17-pilote-annotation/README.md)).

## Fabrication

1. **Plan** ([plan.json](plan.json), `outils/plan_generation.py`, graine 2026) : 100 messages par registre ; relations et thèmes tirés d'une liste fixe (travail 74, couple 35, famille 33, amis 32, voisinage 28, administration 28, association 26, entreprise 24, inconnu 20) ; cibles : 105 sans problème, 45 légers, 90 nets, 30 forts, 30 sous-affirmations ; longueurs de 1 à 10 phrases.
2. **Rédaction** : trois rédacteurs Claude Sonnet, 100 messages chacun, sans accès à la taxonomie. Consigne : un message réaliste par emplacement, formulations variées, niveaux de langue mêlés, aucun propos haineux ni donnée personnelle réelle.
3. **Annotation** : chaque tranche annotée indépendamment par Claude Opus et Claude Sonnet, sur une copie sans `cible` ni `theme`, avec le guide complet.
4. **Fusion** : [base.jsonl](base.jsonl), par `outils/fusion_annotations.py`.

## Accord entre les deux annotateurs

| Mesure | Base v0 | Lot 3, pour mémoire |
|---|---|---|
| Phrase rouge ou non | 1 177/1 218 (96,6 %), kappa 0,93 | kappa 0,95 |
| Mêmes critères | 1 020/1 218 (84 %) | 91 % |
| Mêmes atouts | 1 063/1 218 (87 %) | — |
| Même gravité sur les critères communs | 489/602 ; écart d'au plus 1 : 602/602 | 44/49 ; 49/49 |
| Phrases à relire (critères ou atouts différents) | 322 | — |

Kappa par famille : A 0,81 ; B 0,88 ; C 0,73 ; D 0,89 ; E 0,79 ; F 0,69 ; G 0,95 ; H 0,86. Les familles C (reproche, culpabilisation) et F (indirect) restent les moins stables, comme dans les pilotes.

## Cohérence avec la cible du rédacteur

Selon le consensus des deux annotateurs, au niveau du message :

| Cible demandée | Au moins une phrase rouge | Sous-affirmation seule | Aucun critère |
|---|---|---|---|
| sans problème (105) | 1 | 0 | 104 |
| léger (45) | 29 | 2 | 14 |
| net (90) | 90 | 0 | 0 |
| fort (30) | 30 | 0 | 0 |
| sous-affirmation (30) | 0 | 30 | 0 |

Les annotateurs ne voyaient pas la cible. La concordance est presque parfaite, sauf pour les messages « légers » : un tiers d'entre eux ne porte aucun critère selon le consensus. C'est attendu, car le guide demande de prendre le niveau le plus bas en cas de doute, et ces maladresses discrètes sont souvent sous le seuil.

## Répartition

Teintes de la [proposition de score](../../docs/score.md), sur le consensus : aucune 832 phrases (y compris les sous-affirmations), clair 163, moyen 180, soutenu 43.

Critères du consensus, par nombre de phrases : G2 95, B3 75, C1 65, B1 56, D1 56, B2 33, A1 28, D3 25, E2 22, D4 20, F1 19, A3 18, F2 14, C3 10, D2 9, G1 9, A2 8, F4 7, B4 6, G3 6, H1 6, A4 3, F3 3, H2 3, C2 2, D5 2, C4 1, E3 1. Absents : A5, B5, C5, E1.

**Le déséquilibre est la principale limite de cette version.** Une dizaine de critères ont moins de 5 occurrences, et quatre n'en ont aucune. Un classifieur ne pourra pas les apprendre. La version suivante doit cibler ces critères dans le plan de génération, plutôt que de tirer les situations au hasard.

## Hésitations des annotateurs

Les points où le guide a fait hésiter les annotateurs sont dans [hesitations.md](hesitations.md). Les plus fréquents :
- démarche légitime annoncée sèchement (tribunal, fourrière, direction) ;
- +1 de registre qui rend F1 3 fréquent ;
- stéréotype non haineux ;
- « je ne suis pas ta banque » ;
- étendue d'une « diffusion large ».

Ils seront traités à la prochaine révision de la taxonomie, avant la v1. Le guide n'a pas été modifié pendant l'annotation.

## Coût

Environ 0,3 million de jetons pour la rédaction (trois agents) et 1,3 million pour l'annotation (six agents, dont environ 40 000 par agent pour lire le guide). Une base de 3 000 messages coûterait donc de l'ordre de 15 millions de jetons avec ce protocole.
