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

## Résultats sur les jeux déjà ouverts, et variante choisie avant l'ouverture

Aire de la couleur (référence, puis moyenne des contrôles 4 à 9) et problèmes bien nommés sur 1 092, à 1 753 raisons affichées. Une seule graine par essai.

| | Seul | Avec ½ sac de mots | Bien nommés, avec ½ sac |
|---|---|---|---|
| Sac de mots | 0,918 ; 0,883 | | 714 |
| Modèle en ligne (e5-small affiné) | 0,946 ; 0,929 | 0,956 ; 0,938 | 608 |
| CamemBERT v2 affiné | 0,973 ; 0,967 | 0,977 ; 0,970 | 783 |
| CamemBERT v2 figé, tête à attention, couches 4, 8, 12 | 0,969 ; 0,965 | 0,973 ; 0,966 | 772 |
| **Le même, couches 3, 5, 8 : le modèle s'arrête à la 8e** | 0,970 ; 0,966 | 0,973 ; 0,968 | 779 |
| Le même, servi en 6 bits | 0,969 ; 0,965 | 0,972 ; 0,966 | 776 |
| sentence-camembert figé, tête à attention | 0,964 ; 0,957 | 0,969 ; 0,960 | 787 |
| e5-small figé, tête à attention | 0,929 ; 0,910 | 0,944 ; 0,922 | 619 |

- **La tête compte :** linéaire 0,928, petit réseau 0,956, attention 0,965 (CamemBERT v2 figé, seul).
- **Affiner n'apporte presque rien de plus,** et le modèle figé permet de réapprendre la seule tête à chaque lot, sans changer le gros fichier.
- **Moteur du navigateur** (Node, un fil, 30 phrases) : e5 actuel 59 ms et 466 Mo ; 12 couches dépliées 204 ms et 1,9 Go ; 8 couches en entiers 88 ms et 329 Mo. Quelques dimensions aux valeurs extrêmes sont calculées à part : sans cela, l'écart moyen des notes passe de 0,23 à 1,28.

**Variante jugée :** CamemBERT v2 figé, 8 couches, 6 bits, tête à attention, 57 Mo compressés. Fichier `langue.onnx`, SHA-256 `9d2c286a…3d522c`. Couleur et raisons : modèle de langue + ½ sac de mots. Seuils : couleur 0,69 avec destinataire, 0,591 sans ; raisons 0,113. Conditions 4 à 6 remplies avant l'ouverture, sur des jeux qui ont servi au choix.

Code : `entrainement/langue_francaise.py`, `entrainement/controle_grand.py`, `entrainement/essais/langue_figee.py`.
