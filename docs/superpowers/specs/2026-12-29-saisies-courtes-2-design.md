# Second lot de saisies courtes : renvois, mépris de bureau, insultes déformées

29 décembre 2026. Le porteur préfère améliorer encore la base plutôt que d'adopter s1 par exception. Règle écrite avant la rédaction du lot, celle du contrôle et toute mesure. Référence : le modèle en ligne, **y** (version 8). Suite de [s1](2026-12-29-saisies-courtes-design.md).

## Constat sur s1 (jeux déjà ouverts)

- Manqués par le modèle : renvois et ordres secs, menaces familières, rejet ou moquerie du physique sans gros mot, mépris de bureau. Beaucoup sont proches du seuil (0,37 à 0,46 pour 0,466), d'autres très loin.
- Manqués par la liste : écriture phonétique, lettres espacées, « ptit », « pov ».
- Innocentes encore colorées : questions et compliments courts avec « tu », quelques phrases au sens propre.
- 45 des 68 phrases longues manquées par s1 le sont aussi par y.

## Ce qui change

**Liste.** Une clé de prononciation rapproche une insulte mal écrite de la bonne (« cretain », « enfoirrer »). Un mot courant qui se prononce comme une insulte est exclu : la liste des exclus est tirée du vocabulaire des textes du projet. Lettres espacées recollées. « ptit », « pov », « gro » entrent dans le cadre.

**Lot `complement/saisies2`**, 1 000 phrases, deux rédacteurs, variante **s2** = s1 + ce lot + liste.

| Rédacteur | Famille | Nombre |
|---|---|---|
| 1 | Renvoi : faire taire, faire partir, congédier avec mépris | 100 |
| 1 | Menace familière | 60 |
| 1 | Rejet : haine, physique, intelligence, valeur, sans gros mot | 90 |
| 1 | Innocentes voisines : mêmes tournures, sens aimable ou neutre | 250 |
| 2 | Mépris de bureau | 150 |
| 2 | Bureau innocent : critique correcte, refus, consigne nette | 120 |
| 2 | Sens propre d'un mot qui sert aussi d'insulte | 60 |
| 2 | Jurons joyeux | 40 |
| 2 | Cris (H1) avec un vrai grief | 60 |
| 2 | Problèmes en plus de 20 mots | 70 |

Autant de phrases à problème (530) que d'innocentes (470) : s1 avait surtout reçu des innocentes, ce qui a pu rendre le modèle timide.

**Contrôle neuf `controle-saisies2`**, 400 saisies : 200 désagréables, 200 innocentes. Même méthode : rédacteur isolé, étiqueteur à l'aveugle, saisies déjà connues écartées.

## Conditions, toutes nécessaires, s2 contre y

Celles de s1, sans assouplissement :

1. **Contrôle neuf, non précisé**, ouvert une seule fois : au moins 85 % des désagréables colorées et pas moins que y ; au moins 70 % des A2 ou H2 nommées ; au plus 5 % des innocentes colorées et pas plus que y.
2. **Jeux déjà vus** : au moins 90 % des désagréables colorées au banc et au contrôle du lexique, avec au plus 3 innocentes sur 65 et 8 sur 160. Pour le contrôle de s1, ajouté ici : au moins 85 %, et au plus 5 innocentes sur 117.
3. **Règle du 28 décembre**, conditions 1, 2, 3 et 6, mesurées avec la liste sur les jeux et sans elle dans les plis.
4. **Contrôle des jugements**, déjà vu : conditions 4 et 5 du 28 décembre, A1 à tort « pas plus que y ».
5. **Liste** : au plus 2 anodines colorées de plus par jeu.
6. **Navigateur** : même réponse qu'en Python.

L'adoption et la mise en ligne restent la décision du porteur.

## Limites dites d'avance

- Le lot vise les types d'erreurs vus au contrôle de s1 : les résultats sur ce contrôle seront flattés. Les phrases manquées ne sont pas montrées aux rédacteurs.
- La condition sur les cris (plis, H1) repose sur très peu de phrases distinctes ; elle est gardée pour ne pas changer la règle après deux échecs.
- Écarter les saisies connues retire les insultes les plus courantes : le contrôle reste plus sévère qu'un vrai premier essai. Le taux sur les 400 saisies, connues comprises, sera donné pour information.
- Phrases écrites et étiquetées par des LLM.
