# Images élogieuses : « Tu es un puits de science »

29 décembre 2026. Demande du porteur : une image comme « puits de science » est un jugement, mais positif. La [taxonomie](../../taxonomie.md) (règle 14) dit déjà que les jugements positifs ne sont pas des critères : la phrase ne doit pas être colorée. Règle écrite avant la rédaction du contrôle. Référence : le modèle en ligne, **s5** (version 10), au réglage par défaut (destinataire non précisé).

## Ce qui change

Aucun apprentissage. La liste d'éloges (`entrainement/eloges.json`) gagne une rubrique `images`, lue par `entrainement/eloges.py` et sa copie `app/modele.js` :

- une image compte comme un mot franchement élogieux ; pluriel et e final sont ignorés, donc « puit de sciences » est reconnu ;
- « vrai » et « véritable » sont admis à côté d'une image ;
- les garde-fous de la liste restent : négation, « mais », citation, points de suspension, mot suspect ou inconnu ;
- **exception aux questions** : « tu es (image) ? » passe, s'il n'y a aucun autre mot hors liste ;
- « quel puits de science » n'est pas levé : la tournure est souvent ironique.

Les images à double sens restent dehors : « champion », « lumière », « phare dans la nuit », « cadeau », « as ».

Sur les 30 635 textes du dépôt, déjà ouverts : 13 réponses de la liste changent, toutes sur des compliments ; aucune attaque n'est levée.

## Contrôle neuf `controle-saisies6`

240 saisies : 120 innocentes (80 `image`, 40 `image tapée vite`), 120 désagréables (50 `image négative`, 45 `éloge retourné`, 25 `ironie`). Rédacteur isolé, qui ne voit pas la liste ; étiqueteur à l'aveugle ; saisies connues écartées ; ouvert une seule fois.

## Conditions, toutes nécessaires

1. **Innocentes** : au plus deux tiers de celles que colore s5.
2. **Attaques** : la liste en lève au plus 2 de plus que s5.
3. **Navigateur** : même réponse qu'en Python.
4. « tu est un puit de sciences ? » et « Tu es un puits de science. » ne sont pas colorés.

La mise en ligne reste la décision du porteur.

## Limites dites d'avance

- La liste ne corrige que les images qu'elle contient. Le contrôle mesure combien il en manque.
- Une image élogieuse dite avec ironie, sans indice dans la phrase, sera laissée.
- Phrases écrites et étiquetées par des LLM.

## Résultat, 29 décembre 2026 : sûre, mais trop étroite ; refusée par la règle

Contrôle ouvert une seule fois. Les deux lectures s'accordent sur les 238 saisies neuves (2 autres, déjà connues, écartées). L'étiqueteur connaissait le thème par son contexte de départ, sans aucune réponse.

| Colorées, destinataire non précisé | s5 (en ligne) | s5 + images |
|---|---|---|
| Éloges, sur 118 | 38 | 33 |
| Images négatives, éloges retournés, ironie, sur 120 | 102 | 102 |

- **Condition 1 manquée :** 33 éloges colorés pour 25 permis.
- **Conditions 2, 3 et 4 remplies :** aucune attaque levée, 0 écart entre navigateur et Python sur 238 saisies, les deux phrases du porteur sans couleur.
- **Pourquoi :** la plupart des 33 emploient une image absente de la liste (« fine lame », « ciment de cette famille »). Quelques-unes l'ont, mais les garde-fous s'abstiennent (« Tu es un peu mon ange gardien, non ? »). Les gens inventent plus d'images qu'une liste n'en contient.

Décomptes : `entrainement/mesure-controle-images.json`. Le site n'est pas changé ; `app/modele-donnees.js` ne contient pas les images.
