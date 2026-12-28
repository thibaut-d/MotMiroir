# Destinataire non précisé et jugements ajoutés à tort : règle écrite avant la rédaction

28 décembre 2026. Référence : le modèle en ligne, **y** (version 8). Règle acceptée par le porteur le 28 décembre 2026, avant toute mesure de z0 et toute rédaction.

## Constat, sur des jeux déjà vus

**1. Le réglage par défaut du site est bien moins bon que les chiffres publiés.** Ceux de la base de référence sont mesurés avec le bon destinataire ; le site s'ouvre sur « non précisé ».

| Modèle y | Destinataire donné | Non précisé | Non précisé, sans l'indice `r:non_precise` |
|---|---|---|---|
| **Référence** : anodines colorées, sur 1 244 | 150 | **305** | 194 |
| repérées et nommées, sur 1 096 | 907 et 684 | 1 000 et 592 | 953 et 718 |
| raisons justes, sur les raisons affichées | 783 sur 1 716 | 659 sur 976 | 819 sur 1 759 |
| **Longues** : anodines colorées, sur 254 | 38 | 55 | 41 |
| repérées et nommées, sur 228 | 161 et 120 | 181 et 115 | 168 et 126 |
| **Premier test des compliments** : colorés, sur 200 | 44 | 70 | 49 |
| **Contrôle des compliments** : colorés, sur 140 | 45 | 66 | 54 |
| problèmes repérés, sur 58 | 44 | 52 | 46 |
| **Français parlé** : anodines colorées, sur 208 | sans objet | 76 | 55 |
| repérées et nommées, sur 512 | sans objet | 497 et 343 | 486 et 404 |

« Non précisé » n'est pas appris comme une absence d'information. Il marque surtout l'origine des phrases (corpus de 2021 et premiers ajouts, dont l'annotation est souvent partielle) : son poids ajoute 0,6 à la couleur et retire environ 1,5 à la plupart des raisons. Lien probable, à confirmer par z0. La dernière colonne est un simple retrait du poids, sans réapprentissage : un indice, pas un résultat.

**2. « Jugement sur la personne » (A1) affiché à tort 110 fois**, destinataire donné, sur les quatre premiers jeux du tableau réunis. Vrais critères les plus fréquents (une phrase peut en avoir plusieurs) : insulte A2 (39), évaluation B1 (17), faux adoucissement F3 (16) ; 21 sont des compliments. 53 de ces phrases ont plus de 12 mots.

**3. Déjà connu :** ironie des remerciements manquée ; recul dans les plis des phrases de plus de 20 mots (−6,9 points), d'A1 (−6,5) et de H1 (−4,4).

## Ce qu'on change

**Méthode (z0).** `r:non_precise` disparaît des indices. À l'apprentissage, chaque phrase dont le destinataire est connu est vue deux fois, avec et sans son indice, à demi-poids chacune. Aucun changement attendu dans `app/modele.js` : un indice inconnu du modèle y est déjà ignoré. Parité à vérifier.

**Lot (z).** z0 plus 1 000 phrases (`outils/jugements.py`), à parts égales entre les trois destinataires, un tiers de plus de 20 mots.

| À problème | Apprises | Contrôle | Anodines | Apprises | Contrôle |
|---|---|---|---|---|---|
| A1 jugement | 100 | 30 | Compliments | 120 | 45 |
| A2 insulte, sans A1 | 120 | 30 | Remerciements sincères | 90 | 35 |
| B1 évaluation, sans A1 | 90 | 20 | « Jamais », « toujours » dans un fait | 80 | 30 |
| B3 généralisation, sans A1 | 90 | 25 | « Tu es » suivi d'une situation | 60 | 25 |
| F1 remerciement ou éloge ironique | 90 | 25 | Capitales et « !!! » sans tension | 50 | 15 |
| F3 faux adoucissement, sans A1 | 60 | 10 | | | |
| H1 cris | 50 | 10 | | | |
| **Total** | **600** | **150** | | **400** | **150** |

**Contrôle neuf :** 300 phrases (`donnees/v1/controle-jugements/`), écrites par d'autres rédacteurs, avec d'autres qualités à évoquer, annotées deux fois et jamais apprises. Les phrases trop proches d'une phrase connue sont écartées.

## Ordre

1. Mesurer z0 dans les plis et sur les jeux déjà vus. **Ne pas ouvrir le contrôle.**
2. Rédiger et annoter le lot et le contrôle, puis apprendre z.
3. Ouvrir le contrôle une seule fois, pour y, z0 et z. z décide ; z0 est donné pour information.

Réglages inchangés : C = 1, 10 000 paires, 5 000 triples, seuils de couleur et de raisons recalibrés.

## Conditions, toutes nécessaires, z contre y

Les nombres du contrôle seront rapportés aux phrases gardées après annotation.

1. **Destinataire donné, sans recul.** Référence : borne basse de la note à −2 points au pire. Longues : écart de note d'au moins −2 points. Sur les deux : aucun recul net des repérées, des nommées, des anodines colorées ni d'un critère. Référence : part de raisons justes au moins égale à celle de y (45,6 %).
2. **Destinataire non précisé, jeux déjà vus.** Référence : au plus 203 anodines colorées sur 1 244 (un tiers de moins que 305), au moins 907 repérées et 684 nommées, soit autant que y avec le destinataire. Longues : au plus 55 anodines colorées, au moins 161 repérées et 120 nommées.
3. **Français parlé.** Au moins 343 nommées sur 512, dont 44 menaces sur 78 ; au plus 76 anodines colorées sur 208.
4. **Contrôle, non précisé.** Compliments et remerciements sincères : au plus deux tiers de ceux que y colore, et pas plus de fausses insultes. Toutes anodines : pas plus de colorées. Problèmes : au moins autant de nommés, et une perte de repérés d'au plus 8 sur 100 (12 sur 150).
5. **Contrôle, destinataire donné.** A1 affiché à tort : au plus deux tiers des fois de y. A1 vrais nommés : au plus 2 de moins. Problèmes repérés : perte d'au plus 5 sur 100. Anodines : pas plus de colorées.
6. **Plis.** Phrases de plus de 20 mots, A1 et H1 : au plus 2 points de moins que y.

## Limites dites d'avance

- Les seuils de la condition 2 sont fixés **après** avoir vu l'effet du simple retrait (194 colorées, 953 repérées, 718 nommées) : la remplir ne prouve pas grand-chose seule. Les conditions 4 et 5 portent sur des phrases neuves.
- La perte permise au point 4 est plus large qu'au précédent essai (5 sur 100) : au réglage par défaut, y repère plus parce qu'il colore presque tout. Choix accepté par le porteur le 28 décembre 2026.
- 30 phrases A1 et 25 F1 au contrôle : un écart de quelques phrases y reste incertain. Les résultats par critère sont donnés avec leurs effectifs.
- Phrases écrites et annotées par des LLM, comme les jeux précédents. C'est au moins le neuvième usage de la base de référence pour décider.

Si une condition manque, noter le résultat ; le contrôle devient un jeu déjà vu. Rien n'est adopté ni mis en ligne sans l'accord du porteur.

## Résultat de z0 : conditions 1, 2, 3 et 6 remplies, sans phrase nouvelle

Seuil de couleur 0,453, seuil des raisons 0,33, 1 570 707 octets. Détail : `entrainement/mesure-destinataire.json`. Le contrôle neuf n'a pas servi.

| | y | z0 |
|---|---|---|
| **Référence, non précisé** : anodines colorées, sur 1 244 | 305 | **159** |
| repérées et nommées, sur 1 096 | 1 000 et 592 | 930 et **692** |
| raisons justes, sur les raisons affichées | 684 sur 1 017 (67 %) | 818 sur 1 753 (47 %) |
| A1 à raison et à tort | 21 et 23 | 32 et **66** |
| **Référence, destinataire donné** : anodines colorées | 150 | 151 |
| repérées et nommées | 907 et 684 | 916 et 690 |
| **Longues, non précisé** : anodines colorées, sur 254 | 55 | 34 |
| repérées et nommées, sur 228 | 181 et 115 | 162 et 121 |
| **Français parlé** : anodines colorées, sur 208 | 76 | 49 |
| repérées et nommées, sur 512 | 497 et 343 | 482 et 403 |
| raisons justes, sur les raisons affichées | 431 sur 555 (78 %) | 544 sur 919 (59 %) |
| **Contrôle des compliments**, déjà vu, non précisé : colorés, sur 140 | 66 | 49 |
| problèmes repérés, sur 58 | 52 | 45 |

Avec le destinataire, z0 vaut y. Sans lui, elle se comporte presque comme avec lui : l'indice « non précisé » était bien la cause. Dans les plis, aucune perte de plus de 1,3 point.

**Revers, non prévu par la règle.** Au réglage par défaut, z0 affiche bien plus de raisons, et une part plus faible en est juste ; les jugements affichés à tort passent de 23 à 66. La règle du lot « familier » exigeait que la part de raisons justes ne baisse pas en français parlé ; celle-ci ne l'a pas reprise, et z0 l'aurait manquée. Aucune condition n'est ajoutée après coup, mais ces parts seront données pour z et pèseront dans la décision du porteur.

## Rédaction et annotation, avant toute mesure de z

Une phrase écartée comme trop proche d'une autre, aucune comme trop proche d'une phrase connue. Limite : les deux annotateurs du lot, qui ont chacun une moitié tirée au hasard, n'ont pas la même sévérité pour le reproche (C1 retenu 30 fois sur 500 et 75 fois sur 499). Le lot apprend donc C1 avec du bruit. Les étiquettes ne sont pas retouchées. La commande qui juge le contrôle (`python -m entrainement.controle_destinataire`) est écrite avant son ouverture.

## Résultat de z : refusée par la règle, 29 décembre 2026

996 phrases du lot gardées, 297 au contrôle. Seuil de couleur 0,466, seuil des raisons 0,33, 1 589 855 octets. Détail : `entrainement/mesure-jugements.json` et `entrainement/mesure-controle-jugements.json`. Contrôle ouvert une seule fois ; il est désormais un jeu déjà vu. Les deux annotateurs du contrôle donnent exactement les mêmes critères à 276 phrases sur 300.

| Condition | Verdict | z contre y |
|---|---|---|
| 1. Destinataire donné, référence | remplie | 917 repérées contre 907, 702 nommées contre 684, 151 anodines colorées contre 150 |
| 1. Destinataire donné, longues | **manquée** | 155 repérées contre 161 sur 228 : recul net |
| 2. Non précisé, référence | remplie | 162 anodines colorées contre 305, 927 repérées, 702 nommées |
| 2. Non précisé, longues | **manquée** | 157 repérées, 161 demandées ; 120 nommées ; 37 anodines colorées |
| 3. Français parlé | remplie | 407 nommées contre 343, 57 menaces, 46 anodines colorées contre 76 |
| 4. Contrôle, non précisé | remplie | voir ci-dessous |
| 5. Contrôle, destinataire donné | **manquée** | A1 à tort : 9 contre 9, 6 au plus demandés ; le reste est rempli |
| 6. Plis | **manquée** | H1 −9,6 points ; plus de 20 mots −0,3 ; A1 0 |

| Contrôle neuf | y | z0 | z |
|---|---|---|---|
| **Non précisé** : compliments et remerciements colorés, sur 80 | 19 | 12 | **9** |
| toutes anodines colorées, sur 149 | 32 | 18 | **16** |
| problèmes repérés, sur 148 | **132** | 116 | 127 |
| problèmes nommés, sur 148 | 98 | 104 | **121** |
| raisons justes, sur les raisons affichées | 117 sur 154 (76 %) | 138 sur 231 (60 %) | 167 sur 250 (67 %) |
| A1 à raison et à tort | 15 et 4 | 20 et 11 | 23 et 10 |
| ironie (F1) repérée, sur 25 | 16 | 7 | 12 |
| **Destinataire donné** : repérés et nommés, sur 148 | 115 et 104 | 114 et 103 | **122 et 116** |
| A1 à raison et à tort | 20 et 9 | 20 et 9 | 23 et 9 |

**Lecture.** Le lot nomme nettement mieux les problèmes du contrôle et rattrape l'essentiel du repérage perdu par z0. Il ne réduit pas les jugements ajoutés à tort, son premier but, et fait reculer les cris et les phrases longues, alors que z0 ne perdait rien sur ces deux points. Causes non établies.

**Angle mort trouvé pendant l'essai, hors règle.** Sur 322 saisies désagréables probables d'un premier visiteur, souvent un mot seul, au réglage par défaut : y en colore 214, z0 159 et z 159. Sur 65 saisies innocentes : 11, 1 et 1. Ni les jeux de test ni la règle ne couvraient ces mots. Aucune variante ne devrait être adoptée sans traiter ce point.
