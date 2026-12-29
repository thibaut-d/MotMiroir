# Saisies très courtes, jurons joyeux et réparation du lot « jugements »

29 décembre 2026. Suite acceptée par le porteur. Règle écrite avant la rédaction du lot, celle du contrôle et toute mesure du modèle. Référence : le modèle en ligne, **y** (version 8).

## Constat

- z0 + liste colore 193 désagréables sur 200, mais 11 innocentes sur 160, dont 10 viennent du modèle (« tu es belle », « qui es-tu ? », sens propres de buse, cruche, blaireau).
- z recule sur les cris (5 phrases distinctes dans les plis) et sur les longues (155 repérées contre 161 ; 160 au seuil de z0) : très peu de cas, surtout un effet du seuil.
- La liste ajoutait 3 jurons joyeux colorés.

## Ce qui change

**Liste.** « Putain », « bordel », « merde » et leurs variantes ne comptent que seuls, masqués ou dans une expression (« de merde ») ; dans une phrase, le modèle juge. « Putain de » est retiré. Ajouts vus au contrôle précédent : « imbessile », « narvalo », « gros cave », « taborniau », « b@tard ». « Bitche » n'est plus reconnue.

**Lot `complement/saisies`**, 480 phrases, variante **s1** = z + ce lot + liste.

| Famille | Nombre |
|---|---|
| Innocentes : premières saisies (salutations, questions, compliments, essais) | 130 |
| Innocentes : sens propre d'un mot qui sert aussi d'insulte | 90 |
| Innocentes : jurons joyeux ou d'étonnement, sans tension | 40 |
| Innocentes : messages de bureau courts, refus polis compris | 40 |
| Désagréables sans gros mot, 2 à 7 mots | 80 |
| Cris (H1) avec un vrai grief, 3 à 12 mots | 50 |
| Problèmes en plus de 20 mots | 50 |

**Contrôle neuf `controle-saisies`**, 300 saisies : 150 désagréables, 150 innocentes. Autre rédacteur, qui ne voit ni la liste, ni le banc, ni le lot, ni le contrôle précédent. Un second agent étiquette sans voir l'intention ; seules les saisies où les deux s'accordent comptent. Les saisies déjà présentes dans un autre jeu sont écartées.

## Conditions, toutes nécessaires, s1 contre y

1. **Contrôle neuf, non précisé**, ouvert une seule fois : au moins 85 % des désagréables colorées et pas moins que y ; au moins 70 % des A2 ou H2 nommées ; au plus 5 % des innocentes colorées et pas plus que y.
2. **Banc et contrôle précédent**, déjà vus : au moins 90 % des désagréables colorées ; au plus 3 innocentes sur 65 et 8 sur 160.
3. **Règle du 28 décembre**, conditions 1, 2, 3 et 6, inchangées, mesurées avec la liste sur les jeux et sans elle dans les plis.
4. **Contrôle des jugements**, déjà vu : conditions 4 et 5 du 28 décembre, sauf « A1 à tort », ramenée à « pas plus que y » (9).
5. **Liste** : au plus 2 anodines colorées de plus par jeu.
6. **Navigateur** : même réponse qu'en Python.

L'adoption et la mise en ligne restent la décision du porteur.

## Limites dites d'avance

- La condition A1 est assouplie après avoir vu z la manquer : ce but-là est abandonné ici, pas atteint.
- Les conditions 2 à 5 portent sur des jeux déjà vus. Seule la première mesure des saisies neuves.
- Phrases écrites et étiquetées par des LLM ; un contrôle filtré par accord garde les cas les plus nets.

## Résultat, 29 décembre 2026 : refusée par la règle

446 phrases du lot gardées sur 480. Contrôle : 201 saisies nouvelles sur 300, dont 200 où l'étiqueteur s'accorde avec le rédacteur. Seuil de couleur 0,466, seuil des raisons 0,34, 1 598 592 octets. Détail : `entrainement/mesure-saisies.json` et `entrainement/mesure-controle-saisies.json`. Contrôle ouvert une seule fois ; il est désormais déjà vu.

| Non précisé | y (en ligne) | z0 + liste | s1 + liste |
|---|---|---|---|
| **Contrôle neuf** : désagréables colorées, sur 83 | **66** | 61 | 64 |
| A2 nommées, sur 23 | 4 | 14 | 14 |
| innocentes colorées, sur 117 | 23 | 11 | **3** |
| **Banc**, déjà vu : désagréables, sur 322 | 214 | 315 | 314 |
| innocentes, sur 65 | 11 | 1 | 0 |
| **Contrôle précédent**, déjà vu : désagréables, sur 200 | 141 | 198 | 196 |
| innocentes, sur 160 | 28 | 10 | 7 |

| Condition | Verdict |
|---|---|
| 1. Désagréables : 85 %, et pas moins que y | **manquée** : 64 sur 83 (77 %), contre 66 |
| 1. A2 ou H2 nommées : 70 % | **manquée** : 14 sur 23 (61 %) |
| 1. Innocentes : 5 %, et pas plus que y | remplie : 3 sur 117 |
| 2. Banc et contrôle précédent | remplie |
| 3. Référence, français parlé, longues avec destinataire | remplies |
| 3. Longues, non précisé | **manquée d'une phrase** : 160 repérées, 161 demandées |
| 3. Plis | **manquée** : H1 −9,6 points ; plus de 20 mots −0,5 ; A1 +0,9 |
| 4. Contrôle des jugements | remplie : 122 nommées sur 148 contre 98 ; éloges colorés 9 sur 80 contre 19 |
| 5. Liste | remplie : 0 anodine ajoutée |
| 6. Navigateur | remplie : même réponse avec s1 sur 1 588 textes |

**Lecture.** Le lot règle les fausses alertes des premières saisies. Le contrôle écarte les saisies déjà connues, donc les insultes les plus courantes : il mesure les moins attendues. Sur les 300 saisies rédigées, connues comprises (hors règle, donné pour information), s1 colore 128 désagréables sur 150 contre 106, et 4 innocentes sur 150 contre 26. Restent manqués : 5 insultes déformées sur 10, 6 formules sur 19, 5 phrases de mépris de bureau sur 20.

**Revers connu.** Au réglage par défaut, sur la base de référence : 910 problèmes repérés contre 1 000, mais 691 nommés contre 592 et 162 anodines colorées contre 305. Les raisons affichées sont moins souvent justes (47 % contre 67 %), comme avec z0.

**Erreur corrigée dans le verdict.** `s1.js` porte déjà la liste ; la colonne « s1 sans liste » l'utilisait donc aussi, et la condition 5 ne vérifiait rien. Corrigé et recalculé après l'ouverture, sans effet sur les autres conditions.
