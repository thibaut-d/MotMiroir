# Pilote d'annotation du 17 décembre 2026

Premier essai de la [taxonomie](../../docs/taxonomie.md) comme guide d'annotation par LLM.

## Protocole

- 37 messages inventés (44 phrases), répartis sur les trois registres : [messages.json](messages.json). Une phrase type par critère ou presque, des paires de fermeté, des « j'ai l'impression que… », un propos rapporté, de l'ironie et deux messages pour les indicateurs.
- Les critères principaux attendus par le concepteur du lot sont dans [attendu.json](attendu.json), sans gravité. Les annotateurs ne l'ont pas lu.
- Deux annotateurs indépendants, Claude Opus et Claude Sonnet. Chacun lit le guide en entier, annote, puis liste ses difficultés : [difficultes-opus.md](difficultes-opus.md), [difficultes-sonnet.md](difficultes-sonnet.md).
- Comparaison : [comparer.py](comparer.py), sortie dans [resultats.txt](resultats.txt).

## Résultats

| Mesure | Valeur |
|---|---|
| Phrases avec le même ensemble de critères chez les deux annotateurs | 41 / 44 |
| Jaccard moyen entre annotateurs | 0,97 |
| Même gravité sur les critères communs | 39 / 42 |
| Jaccard moyen avec les attentes | Opus 0,88, Sonnet 0,85 |
| Indicateurs attendus retrouvés (I1 msg 29, I2 msg 31) | 2 / 2 chez les deux |

## Limites

- Les deux annotateurs sont des modèles de la même famille : leur accord surestime celui de deux humains, ou d'un LLM et d'un humain.
- Les phrases ont été écrites par le concepteur de la taxonomie, souvent comme exemple type d'un critère. Le lot mesure la clarté du guide, pas sa tenue sur des messages réels, longs ou ambigus.
- 44 phrases : trop peu pour un accord par critère.

## Ce que le pilote montre

1. **Le guide pousse au cumul de codes.** Les écarts aux attentes sont surtout des codes ajoutés, identiques chez les deux annotateurs : D2 sur « ce soir, point », D1 et G1 dans un ultimatum, D3 sous une culpabilisation, D4 sous un sous-entendu, B3 sur « encore ». Il faut dire quand un code secondaire s'ajoute et quand le code principal suffit.
2. **Les ajustements par registre ne sont pas chiffrés.** Pour le même conseil non sollicité, Opus donne D5 2 en proche et en professionnel, Sonnet D5 1 en proche. Il faut une règle explicite, par exemple ±1 niveau.
3. **Contradictions et lacunes signalées par les deux annotateurs.**
   - I1 en formel : la fiche I1 cite l'absence de salutation à une administration, le tableau des registres dit que cela pèse peu.
   - Les intensifs (« vraiment », « absolument », « forcément ») ne sont pas listés, et l'ordre des ajustements (intensif, registre, formule d'impression, doute) n'est pas fixé.
   - La règle 16 (gravité 3 pour un cumul interne) et la règle 7 (gravité basse en cas de doute) tirent en sens inverse.
   - Frontières D3, D4 et consigne de travail légitime ; G1, G2 et G3 sur une demande très atténuée ; A3 et B1 sur « perte de temps ».
   - `propos_rapporte` quand F4 est annoté ; G1 dans une phrase de pression ; juron sans cible entre amis (H2) ; statut de « franchement ».
   - Échelle de P4 (demande fermée, ouverte, avec alternative) ; règle 7 appliquée ou non aux atouts.
   - Le format donné aux annotateurs dans la consigne du pilote omettait le champ `incertain` du message, que le guide prévoit : erreur de la consigne, pas du guide.

## Corrections apportées au guide

- **Règle 18, « un segment, un code ».** Un critère secondaire ne s'ajoute que s'il repose sur d'autres mots de la phrase. Exemples tirés du pilote : A3 seul pour « perte de temps », C4 seul pour « tu crois que tu es parfait ? », A4 seul pour « réexpliquer doucement », F seul quand un sous-entendu porte une leçon.
- **Règle 19.** Les familles D et G s'excluent dans une phrase : pas de G1 dans un ultimatum.
- **Registres chiffrés.** « Pèse plus » : +1 ; « pèse peu », « toléré », « complice » : −1 ; « normal », « légitime » : 0 possible. Ajout d'une ligne pour la grossièreté.
- **Ordre des ajustements et intensifs.** Descripteur de la fiche, puis intensif (+1), atténuateur ou formule d'impression (−1), registre, bornes 1-3, et en cas de doute le plus bas. Liste des intensifs ; les marqueurs propres à un critère (« toujours », « forcément », « point ») n'en sont pas ; « franchement » non plus. Les règles 7 et 16 ne se contredisent plus.
- **Frontières.** « Tu pourrais au moins + acte » : C1 ou C3, pas D3. Consigne de travail ordinaire : 0. « Tu dois » + action datée sans norme morale : D3 ou 0, pas D4. Demande noyée d'atténuateurs : G2 ou G1, G3 réservé aux critiques.
- **I1.** En formel, l'absence de formules seule vaut au plus 1. En proche, réponse d'un ou deux mots : 1, ou 2 si elle clôt l'échange.
- **F4.** `propos_rapporte` reste à `false` quand F4 est annoté.
- **P4.** Échelle redéfinie par la forme (injonctive, requête, requête avec invitation ou alternative) ; règle 7 étendue aux atouts.

## Lots suivants

- [Lot 2](lot2/README.md) : 45 messages réalistes écrits sans la taxonomie, kappa 0,95 sur « rouge ou non » ; dix points du guide corrigés.
- [Lot 3](lot3/README.md) : 36 messages ciblant les frontières corrigées, kappa 0,95 ; douze précisions ajoutées au guide.
- [Annotation humaine](../2026-12-18-annotation-humaine/README.md) : échantillon de 62 phrases à faire annoter par des personnes.
