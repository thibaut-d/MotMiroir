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
