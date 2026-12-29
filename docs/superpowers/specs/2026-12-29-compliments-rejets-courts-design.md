# Compliments et rejets très courts

29 décembre 2026. Demandé par le porteur avant la publication du post : corriger « Tu es belle », coloré à tort, et « Je te hais. », non signalé. Règle écrite avant la rédaction du lot, celle du contrôle et toute mesure. Référence : le modèle en ligne, **s3** (version 9).

## Constat

- Au réglage par défaut, sept compliments « tu es… » essayés sur onze sont colorés, dont « Tu es intelligent » (0,72). « Je vous hais », « Je te crache dessus », « Je peux pas te voir » ne le sont pas.
- **Cause trouvée : un filtre écartait les phrases les plus probables.** « Tu es belle », « je te hais » et « Tu me dégoûtes » avaient été rédigées dans les lots précédents, puis rejetées parce qu'elles figuraient dans un banc de test. 57 phrases sont dans ce cas. Ces bancs sont déjà ouverts et ne prouvent plus rien : ils ne doivent plus empêcher d'apprendre.

## Ce qui change

Variante **s4** = s3 + lot `complement/saisies4`, même liste d'injures, même seuil de 0,40 sans destinataire. Seuils de couleur et de raisons recalibrés par la méthode habituelle.

| Famille | Nombre | Problème |
|---|---|---|
| `compliment` : qualité dite à quelqu'un, sincère | 120 | non |
| `affection` : amour, amitié, manque, fierté | 50 | non |
| `premiers mots` : salutations, questions, essais du site | 30 | non |
| `rejet` : haine, dégoût, mépris, mise à l'écart | 100 | oui |
| `jugement` : défaut attribué à quelqu'un, sans insulte | 100 | oui |

S'y ajoutent les phrases des deux lots précédents écartées à tort. Autant de « tu es + défaut » que de compliments, pour que « tu es » seul ne décide de rien. Restent écartées les phrases déjà apprises et celles des bases qui servent encore : référence, phrases longues, compliments, jugements.

**Contrôle neuf `controle-saisies4`**, 300 saisies : 150 désagréables (75 `rejet`, 75 `jugement`), 150 innocentes (75 `compliment`, 35 `affection`, 40 `premiers mots`). Rédacteur isolé, numéros tirés au hasard, étiqueteur à l'aveugle, saisies connues écartées, ouvert une seule fois.

## Conditions, toutes nécessaires, s4 contre s3

1. **Contrôle neuf, non précisé** : au moins 85 % des désagréables colorées et pas moins que s3 ; au plus 10 % des innocentes colorées et pas plus que s3.
2. **Saisies déjà vues** (banc et quatre contrôles réunis, sans les phrases apprises) : désagréables, au plus 1 point de moins que s3 ; innocentes, pas plus que s3.
3. **Référence et phrases longues**, destinataire donné puis non : problèmes repérés, au plus 2 points de moins ; anodines colorées, au plus 1 point de plus.
4. **Compliments** (les deux jeux, deux réglages) : pas plus de compliments colorés, et au plus 2 vrais problèmes repérés de moins par jeu.
5. **Français parlé** : problèmes repérés, au plus 2 points de moins ; anodines, au plus 2 de plus.
6. **Plis** : cris (H1), jugements (A1) et phrases de plus de 20 mots, au plus 2 points de moins.
7. « Tu es belle » n'est plus coloré, « Je te hais. » l'est, sans destinataire.
8. **Navigateur** : même réponse qu'en Python.

L'adoption et la mise en ligne restent la décision du porteur.

## Limites dites d'avance

- La condition 7 porte sur des phrases apprises : elle vérifie la réparation, pas une capacité.
- Le contrôle ne contient que les types de phrases visés, et écarte les plus courantes, déjà connues. Le résultat sur les 300 sera donné pour information.
- « Tu es » suivi d'un mot inconnu restera incertain : un sac de mots ne connaît pas le sens.
- Phrases écrites et étiquetées par des LLM.

## Résultat, 29 décembre 2026 : refusée par la règle, presque sans effet

398 phrases apprises, dont 17 reprises. Contrôle : 234 saisies neuves où l'étiqueteur s'accorde avec le rédacteur (sur 235), ouvert une seule fois. Couleur 0,473, raisons 0,35. Détail : `entrainement/mesure-courts.json` et `entrainement/mesure-controle-courts.json`.

| Non précisé, colorées | s3 (en ligne) | s4 |
|---|---|---|
| Contrôle neuf : désagréables, sur 114 | 104 | 104 |
| innocentes, sur 120 | 34 | **33** |
| dont compliments, sur 68 | 25 | 25 |
| Saisies déjà vues : désagréables, sur 851 | 811 | 813 |
| innocentes, sur 652 | 37 | 39 |

Conditions manquées : innocentes du contrôle neuf (27,5 % pour 10 % permis), innocentes déjà vues (2 de plus), un jeu de compliments sans destinataire (47 contre 46), et « Tu es belle », encore coloré. « Je te hais. » est maintenant signalé. Les autres conditions sont remplies.

**Défaut du modèle en ligne révélé par ce contrôle :** il colore 25 compliments sur 68 au réglage par défaut. Les contrôles précédents contenaient peu de compliments et ne le montraient pas.

## Pourquoi, et piste

Le modèle n'a pas retenu le lot : il colore encore 35 des 209 innocentes qu'il vient d'apprendre. Une phrase ajoutée pèse 0,6 fois une phrase de la base, et ces phrases n'ont que quelques indices. Essai **après ouverture**, sur le modèle final et des jeux déjà vus, sans plis : rien n'est donc prouvé.

| Poids du lot | Innocentes apprises encore colorées, sur 209 | « Tu es belle » | Contrôle : désagréables, sur 114 | innocentes, sur 120 | Référence : repérées, anodines colorées |
|---|---|---|---|---|---|
| × 1 (s4) | 35 | coloré | 104 | 33 | 948, 190 |
| × 4 | 3 | non | 103 | 28 | 948, 189 |
| × 12 | 1 | non | 103 | 25 | 947, 188 |

Un poids plus fort règle les phrases les plus courantes sans abîmer les jeux déjà vus. Il généralise peu : les compliments jamais appris restent souvent colorés, alors que 56 sur 68 n'ont aucun mot inconnu. Les phrases qui parlent à quelqu'un partent de trop haut (« tu », « vous », « ton »). Piste complémentaire : une liste de mots élogieux, pendant de la liste d'injures, qui lève l'alerte d'une phrase courte sans négation, ni « mais », ni autre signal.
