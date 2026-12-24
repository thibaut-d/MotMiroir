# Enrichir le vocabulaire de la base

Demandé par le porteur le 23 décembre 2026 : environ 6 000 mots, c'est trop peu. Écrit avant la rédaction des phrases.

## Constat

Le modèle en ligne garde 5 910 mots. 5 191 autres n'ont été vus qu'une fois et sont ignorés. Sur les 5 000 mots français les plus courants, il en connaît 2 738. Beaucoup d'absents ne serviraient à rien (noms propres, termes encyclopédiques) : la cible est le vocabulaire des messages, pas un nombre.

## Données

- **Apprentissage** : dix rédacteurs, 300 phrases chacun, moitié blessantes, moitié anodines. Mots choisis dans 10 081 candidats (vus une fois, ou parmi les 12 000 plus courants et absents), chacun employé des deux côtés.
- **Mesure** et **contrôle neuf** : deux autres rédacteurs, 200 phrases chacun, sans la liste.
- [Consignes](../../../donnees/v1/complement/vocabulaire/consignes.md). Les listes de mots, tirées en partie du corpus de 2021, restent hors de Git.
- **Annotation** : toutes les phrases, à l'aveugle, par un autre LLM que celui des rédacteurs. Écartées : statut contredit par l'annotation, doublons, phrases proches d'une phrase réservée. Les critères annotés servent à toutes les têtes, sauf les codes notés incertains, ignorés pour leur tête et leur famille.

## Variantes

Celle en ligne plus ces phrases, réunies à l'ajout, mesurées telles que livrées.

| Variante | Poids total du corpus de 2021 | Poids total de l'ajout |
|---|---|---|
| `N+llm+ajout-k` | 0,5 fois la base | 1,6 fois la base (chaque phrase pèse comme aujourd'hui) |
| `N+llm+ajout-l` | 0,5 fois la base | 1 fois la base |

## Règle

Face au modèle en ligne, seuil de 50 % inchangé :

1. objectif, −0,01 au plus bas en moyenne sur les 25 plis ;
2. fausses alertes, +1 point au plus sur les plis ;
3. par type, 2 points de perte au plus (5 pour les petits groupes), face au modèle en ligne et à la version 2 ;
4. sur chacun des deux anciens jeux de mesure : pas moins de phrases à problème repérées au total, pas plus d'anodines colorées, aucun type ne perd plus d'une phrase ;
5. sur le nouveau jeu : au moins 3 points de phrases à problème repérées en plus sans anodine colorée de plus, ou au moins 5 points d'anodines colorées en moins sans phrase repérée de moins ;
6. contrôle neuf, ouvert une fois pour la meilleure en objectif parmi celles qui remplissent 1 à 5 : pas moins de phrases à problème repérées, pas plus d'anodines colorées ;
7. 1,5 Mo compressé au plus.

Si tout est rempli, le modèle est proposé au porteur, qui décide de sa mise en ligne. Sinon, le modèle en ligne reste.

**Limites.** Phrases écrites par des LLM. Les plis et les deux anciens jeux ont déjà servi à plusieurs essais.

## Résultat : les deux variantes sont refusées, contrôle non ouvert

2 959 phrases d'apprentissage retenues sur 3 000, 199 de mesure sur 200.

| | En ligne | k | l |
|---|---|---|---|
| Mots gardés | 5 910 | 9 262 | 9 230 |
| Objectif, écart sur les plis | | +0,005 | +0,006 |
| Fausses alertes, écart sur les plis | | −1,0 point | −1,1 point |
| Phrases à problème repérées, écart sur les plis | | −1,5 point | −1,6 point |
| Garde-fou par type (condition 3) | | **manqué** (C3 −6,0, H2 −5,0, D1 −4,7) | **manqué** (C3 −7,0, H2 −5,0) |
| Ancien jeu : repérées sur 237, anodines colorées sur 60 | 207, 15 | **197**, 13 | **197**, 15 |
| Jeu « menaces » : repérées sur 142, anodines colorées sur 59 | 124, 12 | 124, 10 (**D1 −2**) | 125, 10 (**D1 −2**) |
| Jeu « vocabulaire » : repérées sur 120, anodines colorées sur 79 | 112, 24 | 113, 18 (rempli) | 114, 21 (**insuffisant**) |

**Constat.** Le modèle en ligne repère déjà 93 % des phrases à problème du nouveau jeu, pourtant écrit avec des mots peu fréquents. Les mots inconnus ne sont donc pas ce qui lui fait rater des phrases écrites par des LLM ; ils lui coûtent plutôt des fausses alertes.

**Lecture faite après coup, sans valeur de décision.** Avec un seuil plus bas, à 51 anodines colorées sur les trois jeux réunis, k repère 447 phrases, l 445 et le modèle en ligne 443. Le gain sur le nouveau jeu est repris sur l'ancien. Le tri n'est pas nettement meilleur.

## Second essai : face au vrai modèle en ligne

Écrit avant la mesure. Pendant le premier essai, une autre session a mis en ligne `N+llm+ajout-n` (menaces, grossièretés et français parlé en plus, le problème nommé). Le premier essai comparait donc au modèle précédent. Ses variantes k et l n'ont rien à voir avec celles du même nom dans la règle « nommer le problème ».

Mêmes phrases de vocabulaire, ajoutées à `N+llm+ajout-n` :

| Variante | Poids total du corpus de 2021 | Poids total de l'ajout |
|---|---|---|
| `N+llm+ajout-o` | 0,5 fois la base | 2,28 fois la base (chaque phrase pèse comme aujourd'hui) |
| `N+llm+ajout-p` | 0,5 fois la base | 1,5 fois la base, comme aujourd'hui |

Une phrase est « nommée » si un critère affiché est aussi noté par l'annotateur (ancien jeu : le critère visé). Face à `N+llm+ajout-n` :

1. plis : objectif, −0,01 au plus bas ;
2. plis : fausses alertes, +1 point au plus ;
3. plis : par type, 2 points de perte au plus (5 pour les petits groupes) ;
4. les trois autres jeux de mesure (ancien, menaces, parlé) réunis : pas moins de phrases à problème colorées ni nommées, pas plus d'anodines colorées ; sur chacun, 2 phrases colorées de moins au plus ;
5. jeu « vocabulaire » : au moins 3 points de phrases colorées en plus ou 5 points de phrases nommées en plus, sans anodine colorée de plus ; ou au moins 5 points d'anodines colorées en moins ; dans tous les cas, ni moins de colorées ni moins de nommées ;
6. contrôle « vocabulaire », jamais ouvert, une fois, pour la meilleure en objectif parmi celles qui remplissent 1 à 5 : pas moins de colorées ni de nommées, pas plus d'anodines colorées ;
7. 1,5 Mo compressé au plus.

**Ce qui change dans la règle.** La condition 4 juge les jeux réunis, parce qu'ils sont trois et qu'une phrase d'écart sur un seul relève du hasard ; les variantes du premier essai, à −10 sur l'ancien jeu, l'auraient manquée aussi. Le nom du problème compte, puisque c'est ce qu'apporte le modèle en ligne. Le jeu « vocabulaire » a déjà servi une fois, en décomptes seulement ; seul le contrôle fait foi.

### Résultat du second essai : o et p refusées, contrôle toujours fermé

| | En ligne (n) | o | p |
|---|---|---|---|
| Mots gardés | 6 279 | 9 480 | 9 452 |
| Objectif, écart sur les plis | | +0,005 | +0,005 |
| Fausses alertes, écart sur les plis | | −0,9 point | −1,1 point |
| Phrases à problème repérées, écart sur les plis | | −0,7 point | −0,9 point |
| Condition 3, par type | | **manquée** (H1 −8,9, A4 −7,3, C3 −6,0) | **manquée** (H1 −8,1, C3 −8,0) |
| Trois autres jeux : colorées et nommées sur 495, anodines colorées sur 166 | 438, 252, 44 | **426**, 252, 44 | **430**, **242**, 44 |
| dont ancien jeu : colorées sur 237 | 206 | **196** | **197** |
| Jeu « vocabulaire » : colorées et nommées sur 120, anodines colorées sur 79 | 111, 47, 19 | 114, **72**, 16 | 115, **70**, 19 |
| Fichier compressé | 854 Ko | 1 140 Ko | non mesuré |

**Gain.** Sur le jeu « vocabulaire », le problème est bien nommé 72 fois sur 120 au lieu de 47, sans anodine colorée de plus.

**Recul.** Sur l'ancien jeu, o colore surtout moins d'ironies (F1, 46 contre 51 sur 60), puis de culpabilisations (C3), de sous-entendus (F2) et de généralisations (B3), 2 de moins chacun.

**Cause probable, non vérifiée.** Les phrases de vocabulaire contiennent peu de C3 (19), F2 (9), A4 (4) et H1 (2), et répondent « non » à ces critères partout ailleurs. Les consignes demandaient de varier les sortes de problèmes sans fixer de nombre par critère. L'ironie en compte pourtant 137 : son recul reste inexpliqué.

## Troisième essai : enrichir aussi les classes qui ont perdu

Demandé par le porteur le 24 décembre 2026. Écrit avant la rédaction des phrases.

- **Données** (`donnees/v1/complement/classes/`) : quatre rédacteurs, 230 phrases chacun : F1 160, F2 140, C3 140, A4 100, B3 80, H1 60, anodines voisines 240. [Consignes](../../../donnees/v1/complement/classes/consignes.md). Les mots nouveaux du premier ajout y sont réemployés.
- **Tri** : celui du vocabulaire. Tout est annoté à l'aveugle par un autre LLM ; statut contredit, doublon ou phrase proche d'une phrase réservée : écartée. Les réponses apprises sont celles de l'annotateur.
- **Variantes** : `N+llm+ajout-n`, plus le vocabulaire, plus ces phrases. `N+llm+ajout-q` : chaque phrase ajoutée pèse comme aujourd'hui. `N+llm+ajout-r` : poids total de l'ajout inchangé, 1,5 fois la base.
- **Règle** : celle du second essai, sans aucun changement, face à `N+llm+ajout-n`. Contrôle « vocabulaire », jamais ouvert, une fois.

**Limite.** Les classes ont été choisies d'après l'ancien jeu et les plis : leurs progrès sur ces mesures seront un peu flatteurs. Le contrôle, lui, est neuf, mais n'a pas de décompte par classe.

### Résultat du troisième essai : q et r refusées à 50 %, contrôle toujours fermé

910 phrases retenues sur 920.

| | En ligne (n) | q | r |
|---|---|---|---|
| Mots gardés | 6 279 | 9 723 | 9 682 |
| Objectif, écart sur les plis | | +0,011 | +0,010 |
| Fausses alertes, écart sur les plis | | −1,3 point | −1,5 point |
| Phrases à problème repérées, écart sur les plis | | −0,3 point | −0,9 point |
| Condition 3 | | **manquée** (H1 −11,1 ; 5 permis) | **manquée** (H1 −12,6 ; D3 −7,4 ; F1 −3,0) |
| Trois autres jeux : colorées et nommées sur 495, anodines colorées sur 166 | 438, 252, 44 | **425**, 261, 41 | **433**, **249**, 43 |
| Jeu « vocabulaire » : colorées et nommées sur 120, anodines colorées sur 79 | 111, 47, 19 | 114, 71, 15 | 115, 71, 17 |
| Fichier compressé | 854 Ko | 1 210 Ko | 1 167 Ko |

Avec les phrases par classe, q perd moins que o sur A4, C3 et F2 dans les plis, et davantage sur H1, D3 et F1.

**Lecture faite après coup, sans valeur de décision : q selon le seuil de la tête générale.** Le modèle en ligne reste à 50 %.

| | En ligne, 50 % | q, 50 % | q, 45 % | q, 42,5 % | q, 40 % |
|---|---|---|---|---|---|
| Plis : phrases à problème repérées | 78,5 % | 78,2 % | 81,1 % | 82,6 % | 83,8 % |
| Plis : fausses alertes | 4,4 % | 3,1 % | 4,2 % | 4,8 % | 5,5 % |
| Plis : condition 3 | | non (H1 −11,1) | non (H1 −6,7) | **oui** (H1 −4,4) | **oui** |
| Trois autres jeux : colorées, nommées, anodines colorées | 438, 252, 44 | 425, 261, 41 | 440, 265, 45 | 444, 267, 45 | 445, 267, 45 |
| Jeu « vocabulaire » : colorées, nommées, anodines colorées | 111, 47, 19 | 114, 71, 15 | 116, 71, 20 | 116, 71, 20 | 116, 71, 21 |

À 42,5 %, seuil le plus haut des cinq essayés où la condition 3 passe, il manque à la règle une anodine sur les trois autres jeux et une sur le jeu « vocabulaire ».

## Calibrage automatique du seuil, et quatrième mesure

Demandé par le porteur le 24 décembre 2026. Écrit avant la mesure, mais après la lecture du tableau des seuils ci-dessus.

- **Quoi.** Seul le seuil de la tête générale (« pose problème ») est réglé : lui seul décide de la couleur. Les autres têtes restent à 0,5.
- **Comment.** Après chaque entraînement, les mêmes données sont réapprises sur les 25 plis. Chaque phrase de la base est ainsi notée par des modèles qui ne l'ont pas apprise. Le seuil est le plus bas, au millième, qui colore au plus **4,4 %** des phrases sans problème : le taux du modèle en ligne. Il ne descend jamais sous 0,3. Les jeux de mesure, le contrôle et le test gelé ne servent pas au réglage.
- **Où.** `entrainement/calibrage.py`, appelé par `finaliser` : un modèle ne peut plus être livré sans calibrage. Le seuil et les taux sont notés dans `livre.json`.
- **Mesure de q et r.** Sur les plis, chaque pli est jugé au seuil calculé sur les quatre autres de sa répétition, pour ne pas se juger lui-même. Sur les jeux, au seuil final.
- **Règle.** Les conditions 1 à 7 du second essai, inchangées, face au modèle en ligne à 0,5. Le contrôle n'est ouvert, une fois, que pour une variante qui remplit 1 à 5.

**Attendu.** Le tableau ci-dessus laisse prévoir un seuil proche de 0,44, et un échec possible de peu sur la condition 3 (H1) ou sur une anodine. Le plafond de 4,4 % n'a pas été choisi pour faire passer la règle.

### Résultat de la quatrième mesure : q et r refusées de peu, contrôle toujours fermé

Le calibrage du modèle en ligne, refait par `finaliser`, donne 0,502 ; tout le reste du modèle est identique.

| | En ligne, 0,5 | q calibrée | r calibrée |
|---|---|---|---|
| Seuil (extrêmes sur les plis) | 0,5 | 0,446 (0,411 à 0,508) | 0,452 (0,401 à 0,487) |
| Plis : phrases à problème repérées | 78,5 % | 81,4 % | 80,9 % |
| Plis : fausses alertes | 4,4 % | 4,5 % | 4,6 % |
| Plis : objectif, écart | | +0,015 | +0,015 |
| Condition 3 | | **manquée** (H1 −7,4 ; 5 permis) | **manquée** (H1 −5,9 ; C3 −4,0) |
| Trois autres jeux : colorées, nommées, anodines colorées | 438, 252, 44 | 441, 266, **45** | 441, 252, **46** |
| Jeu « vocabulaire » : colorées, nommées, anodines colorées | 111, 47, 19 | 116, 71, **20** | 115, 71, **21** |

Conditions 3, 4 et 5 manquées par les deux : une anodine de trop pour q sur chacun des deux groupes de jeux, deux pour r.

### Comparaison des façons de choisir le seuil

Demandée par le porteur. Sans effet sur le verdict ci-dessus. Notes hors pli, base entière (36 % de phrases à problème) ; jeux : 615 problèmes et 245 anodines.

| q | Seuil | Extrêmes sur les plis | F1 | Repérées | Fausses alertes | Jeux : colorées, nommées, anodines |
|---|---|---|---|---|---|---|
| Fixe | 0,5 | | 0,770 | 78,2 % | 3,1 % | 539, 332, 56 |
| Plafond 4,4 % | 0,446 | 0,411 à 0,508 | 0,777 | 81,3 % | 4,4 % | 557, 337, 65 |
| F1 maximal | 0,40 | 0,37 à 0,50 | 0,779 | 83,8 % | 5,6 % | 561, 338, 66 |
| Coude ROC | 0,395 | 0,345 à 0,48 | 0,779 | 84,0 % | 5,7 % | 563, 339, 66 |
| Coude précision-rappel | 0,465 | 0,395 à 0,505 | 0,777 | 80,4 % | 3,7 % | 552, 335, 63 |
| F0,5 maximal | 0,67 | 0,545 à 0,73 | 0,724 | 65,7 % | 1,1 % | 498, 317, 33 |

Le F1 varie à peine entre 0,395 et 0,465 : il ne départage pas ces seuils. Sur le modèle en ligne, son maximum (0,425) porterait les fausses alertes de 4,4 à 7,3 %. Le plafond reste la méthode en place.
