# Compliments : lot à poids fort et liste d'éloges

29 décembre 2026. Accord du porteur sur les trois étapes : peser davantage le lot s4, ajouter une liste de mots élogieux, vérifier sur un contrôle neuf avec de l'ironie. Règle écrite avant la rédaction du contrôle. Référence : le modèle en ligne, **s3** (version 9).

## Ce qui change

Variante **s5** = s4, plus :

1. **Poids** : les phrases du lot `saisies4` pèsent 12 fois plus.
2. **Liste d'éloges** (`entrainement/eloges.json`, `entrainement/eloges.py`, copie dans `app/modele.js`). Elle lève l'alerte du modèle, jamais celle de la liste d'injures, si la phrase :
   - contient un mot franchement élogieux ou une expression tendre ; un mot souvent ironique (« bravo », « génial », « merci ») ne suffit pas ;
   - n'a ni question, ni citation, ni points de suspension, ni émoji autre qu'affectueux ;
   - n'a ni négation, ni restriction (« mais », « presque », « pour »), ni comparaison (« comme ») ;
   - compte 10 mots au plus, dont 2 au plus hors liste, tous connus du modèle et de poids rouge inférieur ou égal à 0,3.

Le poids et les réglages ont été choisis sur des jeux déjà ouverts : contrôle précédent, 14 innocentes colorées sur 120 (s4 : 33), 103 désagréables sur 114 (104) ; référence sans destinataire, 946 repérées (948). Sur les phrases à problème déjà apprises, la liste en levait une seule, « Quel manque de classe. », corrigée. Ces chiffres ne prouvent rien.

**Contrôle neuf `controle-saisies5`**, 400 saisies : 200 innocentes (110 `compliment`, 50 `affection`, 40 `premiers mots`), 200 désagréables (70 `ironie`, 60 `éloge retourné`, 35 `rejet`, 35 `jugement`). Rédacteur isolé, numéros tirés au hasard, étiqueteur à l'aveugle, saisies connues écartées, ouvert une seule fois.

## Conditions, toutes nécessaires, s5 contre s3, sans destinataire pour 1 à 4

1. **Innocentes** : au plus 10 % colorées, et au plus la moitié de s3.
2. **Rejets et jugements** : au moins 85 % colorés, et au plus 2 de moins que s3.
3. **Faux compliments** (ironie, éloge retourné) : au plus 3 de moins que s3 ; la liste, seule, lève au plus 3 attaques.
4. **Saisies déjà vues** (banc et cinq contrôles, sans les phrases apprises) : désagréables, au plus 1 point de moins ; innocentes, pas plus que s3.
5. **Référence et phrases longues**, destinataire donné puis non : repérées, au plus 2 points de moins ; anodines, au plus 1 point de plus.
6. **Compliments** (les deux jeux, deux réglages) : pas plus de compliments colorés, au plus 2 vrais problèmes de moins par jeu.
7. **Français parlé** : au plus 2 points de moins ; anodines, au plus 2 de plus.
8. **Plis** : cris (H1), jugements (A1) et phrases de plus de 20 mots, au plus 2 points de moins.
9. « Tu es belle » n'est pas coloré, « Je te hais. » l'est.
10. **Navigateur** : même réponse qu'en Python.

L'adoption et la mise en ligne restent la décision du porteur.

## Limites dites d'avance

- s3 repère mal l'ironie : la condition 3 vérifie que s5 ne fait pas pire, pas qu'elle fait bien.
- Un compliment entièrement ironique sans indice (« Tu es brillant. ») sera laissé : la phrase seule ne permet pas de trancher.
- Phrases écrites et étiquetées par des LLM.

## Résultat, 29 décembre 2026 : gains réels, mais refusée par la règle

370 saisies neuves où l'étiqueteur s'accorde avec le rédacteur (sur 371), contrôle ouvert une seule fois. L'étiqueteur connaissait le thème du lot par les titres des commits, sans aucune réponse. Couleur 0,488, raisons 0,35. Détail : `entrainement/mesure-eloges.json` et `entrainement/mesure-controle-eloges.json`.

| Non précisé, colorées | s3 (en ligne) | s5 |
|---|---|---|
| Innocentes, sur 185 | 57 | **38** |
| dont compliments, sur 110 | 42 | 26 |
| dont affection, sur 48 | 12 | 8 |
| dont premiers mots, sur 27 | 3 | 4 |
| Rejets et jugements, sur 56 | 50 | 52 |
| Faux compliments, sur 129 | 101 | 96 |
| Saisies déjà vues : innocentes, sur 772 | 71 | 48 |
| désagréables, sur 965 | 915 | 915 |

**Conditions manquées :**

- 1 : 20,5 % d'innocentes colorées pour 10 % permis, et 38 pour 28 permises (moitié de s3) ;
- 3 : 5 faux compliments repérés de moins, pour 3 permis. La liste n'en lève aucun : la perte vient du modèle ;
- 7 : français parlé, 5 anodines colorées de plus (57 contre 52, sur 208), pour 2 permises.

Les autres sont remplies, parité comprise (4 125 textes, aucune différence). Hors condition, en validation croisée, les phrases de 1 à 6 mots perdent 3,5 points et les insultes (A2) 2,7 points, liste d'injures non comprise. Référence sans destinataire : 697 problèmes bien nommés contre 718.

**Lecture.** La liste d'éloges est sûre mais étroite : elle ne corrige que 3 des 41 innocentes que le modèle colore ici. Le gain vient surtout du poids. Les compliments restants racontent un fait (« ta confiture de figues est à tomber ») : ni une liste de mots, ni un sac de mots ne les sépare bien d'un reproche.

## Décision, 29 décembre 2026

Le porteur adopte s5 par exception (version 10), malgré les trois conditions manquées. L'accord couvre l'adoption et la préparation locale ; le push, la mise en ligne et les appels à OpenAI restent à autoriser.
