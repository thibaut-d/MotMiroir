# Un seuil de couleur propre au destinataire non précisé

29 décembre 2026. Accepté par le porteur : ajouter à [s2](2026-12-29-saisies-courtes-2-design.md) un seuil de 0,40 quand le destinataire n'est pas précisé, puis le vérifier sur un contrôle neuf avant toute proposition de mise en ligne. Règle écrite avant la rédaction du contrôle.

## Ce qui change

Variante **s3** = s2, sans nouvel apprentissage, avec `seuil_non_precise` = 0,40 sur la tête « rouge ». Destinataire donné : 0,467, inchangé. Sans cette clé, un modèle se comporte comme avant : le modèle en ligne ne bouge pas.

La valeur vient des jeux déjà ouverts, contrôle de s2 compris. Elle ne sera pas retouchée après l'ouverture du nouveau contrôle.

## Contrôle neuf `controle-saisies3`

500 saisies, 250 désagréables et 250 innocentes, mêmes consignes et mêmes proportions que le précédent, à l'arrondi près. Rédacteur isolé, étiqueteur à l'aveugle, saisies connues écartées. Ouvert une seule fois.

## Les gains sont confirmés si, s3 contre y (en ligne), non précisé

1. au moins 85 % des désagréables sont colorées ;
2. et pas plus de 5 points de moins que y ;
3. au moins 70 % des A2 ou H2 sont nommées ;
4. au plus 10 % des innocentes sont colorées, et au plus la moitié de y ;
5. même réponse dans le navigateur qu'en Python ;
6. avec le destinataire donné, même réponse que s2.

**Ces conditions sont plus souples que celles de s1 et de s2** (5 % d'innocentes, pas moins de désagréables que y). Elles ne disent donc pas que s3 passe l'ancienne règle, dont le verdict sera donné à côté. s3 garde aussi les défauts connus de s2 : cris (H1 −3,7 points dans les plis), jugements à tort (11 contre 9), jurons joyeux. L'adopter restera une exception, décidée par le porteur.

## Défaut trouvé avant l'ouverture : des numéros qui trahissaient l'intention

Le premier étiqueteur a signalé que les numéros suivaient l'ordre du rédacteur : désagréables jusqu'à 250, innocentes ensuite. Ses étiquettes ne sont donc pas vraiment aveugles ; elles sont gardées à part (`etiquettes-numeros-visibles.json`) et ne servent pas au verdict. Les saisies ont reçu de nouveaux numéros tirés au hasard, et un autre étiqueteur a tout repris, contrôle fermé. L'outil renumérote désormais après le mélange. Les deux contrôles de saisies courtes précédents ont été étiquetés avec ce défaut : leur accord presque parfait (200 sur 201, 259 sur 260) prouve moins qu'annoncé.

## Résultat, 29 décembre 2026 : gains confirmés

Contrôle ouvert une seule fois. Les deux lectures s'accordent sur les 377 saisies gardées : 164 désagréables et 213 innocentes.

| Sans destinataire | y (en ligne) | s2 | s3 |
|---|---|---|---|
| Désagréables colorées, sur 164 | 138 | 144 | **148** (90 %) |
| A2 ou H2 nommées, sur 46 | 12 | 36 | **36** (78 %) |
| Innocentes colorées, sur 213 | 47 | 14 | **16** (7,5 %) |

Les six conditions sont remplies. De l'ancienne règle, seule la limite de 5 % d'innocentes est manquée. Innocentes encore colorées : 7 premiers mots, 5 jurons joyeux, 2 mots au sens propre et 2 phrases de bureau. Décomptes : `entrainement/mesure-controle-seuil.json`. Le porteur a décidé le 29 décembre 2026 d'adopter s3 par exception.
