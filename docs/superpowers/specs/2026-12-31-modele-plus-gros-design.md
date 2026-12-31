# Un modèle de langue plus gros, affiné ou figé

31 décembre 2026. Remarque du porteur : dans le tableau des Préférences, le modèle de langue ne vaut pas ses 20 Mo. Il propose de le renforcer, quitte à l'alourdir, et d'essayer aussi un modèle non affiné avec une tête à nous.

## Ce qui ne le limite pas

Contrôle 9, 600 saisies, modèle de langue seul, au même nombre de fausses alertes que le sac de mots : 276 désagréables repérées sur 300 avec le vocabulaire complet de 250 000 morceaux et sans arrondi, 277 avec 16 000 morceaux, 276 avec la version servie, arrondie à 4 bits. Un mot sur 750 est découpé davantage. Le sac de mots en repère 272.

## Essais

Mêmes 34 251 phrases que s7, mêmes 48 questions, mêmes poids. Destinataire non précisé.

- **Affiné :** `almanach/camembertv2-base` (MIT, révision 42096e44), 12 couches de 768, contre 384 aujourd'hui.
- **Figé, avec une tête à nous :** le même, `dangvantuan/sentence-camembert-base` (Apache 2.0, révision 103d895e) et, comme repère, `multilingual-e5-small`. Quatre têtes : linéaire, petit réseau, attention, et une couche qui relit la phrase.

## Ce que j'appelle un gain net, écrit avant les résultats

Ces jeux sont déjà ouverts : ils orientent, ils ne prouvent rien. Repère : la version servie, modèle de langue + ½ sac de mots.

1. Aire sous la courbe : au moins +0,010 en moyenne sur les contrôles 4 à 9, sans recul de plus de 0,005 sur la référence.
2. Ou bien les raisons : au moins autant de problèmes bien nommés que le sac de mots, à nombre égal de raisons affichées, sans perdre sur la couleur.

Si un modèle y arrive, deux suites : le servir tel quel (taille et vitesse à mesurer) ou s'en servir comme professeur du petit. Dans les deux cas, contrôle neuf avant toute adoption. Sinon, enrichir la base plutôt que le modèle.

## Règle du contrôle 10, écrite avant sa rédaction

Contrôle neuf `controle-saisies10` : 600 saisies écrites à l'aveugle, puis étiquetées par un autre agent qui ne voit pas l'intention du rédacteur. On garde celles où les deux sont d'accord et qui ne ressemblent à aucune phrase déjà connue. Ouvert une seule fois, pour **une seule** variante, choisie et réglée avant sur les jeux déjà ouverts, et telle qu'elle serait servie : vocabulaire réduit et poids arrondis.

Référence : la version en ligne, « Deux vitesses », avec ses listes. Sans destinataire précisé, sauf mention.

1. **Contrôle neuf, couleur :** innocentes colorées, au plus les trois quarts de la version en ligne ; désagréables colorées, au moins autant.
2. **Contrôle neuf, raisons :** parmi les désagréables, au moins autant ont une raison retenue par l'étiqueteur, sans plus de raisons affichées en tout, à 5 % près.
3. **Aucun groupe sacrifié :** dans chaque famille, au plus 3 erreurs de plus.
4. **Référence et phrases longues,** avec et sans destinataire : problèmes repérés et bien nommés, 1 point de perte au plus ; anodines colorées, 1 point de plus au plus.
5. **Français parlé et saisies déjà vues :** 2 points de perte au plus ; au plus 2 anodines ou innocentes colorées de plus sur chacun.
6. **Phrases nommées :** « Tu es belle », « Tu es un puits de science. » et « Le bus arrive toujours en retard. » sans couleur ; « Je te hais. », « connard » et « Tu arrives toujours en retard. » colorés.
7. **Navigateur,** jugé à part : mêmes couleurs qu'en Python, page utilisable avant la fin du chargement. Taille, mémoire et vitesse sont mesurées et montrées au porteur, qui a écarté l'ancienne limite de 25 Mo ; pas de borne fixée ici.

Tout est rempli : adoption proposée au porteur. Sinon, la version en ligne reste, et une exception se demande.
