# Reprise de Sereniiti dans MotMiroir

Inventaire du 14 décembre 2026. L’ancien nom désigne ici les sources d’archives. Le nouveau projet utilise **MotMiroir**.

## Localiser les éléments récupérés

Le répertoire local `archives-locales/` est exclu du dépôt. Les clones conservent leurs références d’origine. Les fichiers de travail n’ont pas été exécutés. Voir les [révisions récupérées](revisions-sources.json). Les dépôts privés exigent les accès d’origine.

| Sous-dossier de github/ | Utilité pour la reprise |
|---|---|
| [monorepo](https://github.com/Sereniiti/monorepo) | Application React Native, écrans, ressources, rapport et APK. Examiner les parcours et composants de saisie. |
| [app](https://github.com/Sereniiti/app) et [pages](https://github.com/Sereniiti/pages) | Premier client et contenus TypeScript. |
| [models-exploration](https://github.com/Sereniiti/models-exploration) | Notebooks, exports des phrases, comparaison des expériences. |
| [ai-models](https://github.com/Sereniiti/ai-models) | N-grammes, classification binaire et multiclasse, validation croisée. |
| [models](https://github.com/Sereniiti/models) et [PyTorch](https://github.com/Sereniiti/PyTorch) | Pistes DistilBERT et PyTorch. Les pointeurs DVC ne garantissent pas la disponibilité de tous les objets distants. |
| [backend](https://github.com/Sereniiti/backend) et [lambda-bert](https://github.com/Sereniiti/lambda-bert) | Services d’inférence historiques. Ne pas réactiver les anciens déploiements. |
| [communication](https://github.com/Sereniiti/communication) | Dépôt vide lors de la reprise. |
| [Bert-in-React-Native-with-TensorFlow.js](https://github.com/thibaut-d/Bert-in-React-Native-with-TensorFlow.js) | Prototype personnel BERT sur mobile. Distinguer le prototype et le modèle léger retenu à l’époque. |

La commande `python outils/restaurer_sources.py` permet à une personne habilitée de retrouver ces révisions dans un nouveau clone. Elle ne modifie aucun dossier déjà présent. Elle ne télécharge pas les données Drive.

### Autres sources locales

- `drive/Sereniiti/AI/DSTI/` contient notamment le wireframe PDF, les notebooks, les exports CSV, un dossier best_model et les expériences BERT. Vérifier le vocabulaire et les prétraitements avant de tenter de réutiliser les poids.
- `drive/Sereniiti/` contient également les supports produit, les anciens visuels, les blocs pédagogiques et les présentations. Les anciens noms et visuels ne sont pas repris pour la nouvelle identité.
- `drive/Sereniiti - Extract/` est une archive privée distincte. Ne pas employer ces conversations dans un corpus d’apprentissage ou une démonstration.
- `documents/` contient des extraits textuels des documents de conception et présentations. Les originaux Drive restent les références pour les visuels et la mise en page.
- `seedwy/` contient l’article sur le choix du modèle et la leçon bilingue avec ses illustrations. [Cours en ligne](https://seedwy.com/cours/superieur/data-sciences/nlp-real-project/).
- `inventaire.json` distingue les 432 fichiers copiés et vérifiés par SHA-256 des 68 raccourcis vers les documents Google natifs. Ces raccourcis demandent le lecteur Drive d’origine. `liens-drive.json` contient les correspondances Web candidates, parfois ambiguës. `pieces-jointes.md` renvoie aux courriels pertinents. Les pièces ne sont pas toutes téléchargées.

## Contrôle de l’export 0.0.2

Fichier du 25 juillet 2021 dans `drive/Sereniiti/AI/`. Le CSV disponible dans `github/models-exploration/Ayman/final/` possède la même empreinte. Les classeurs Drive plus récents restent à comparer ligne à ligne. Leur nombre de lignes de grille n’est pas un décompte d’exemples annotés.

| Mesure | Résultat |
|---|---:|
| Colonnes | 68 |
| Lignes hors en-tête | 11 301 |
| Texte français présent après suppression des espaces aux extrémités | 11 300 |
| Formulations françaises distinctes après strip et casefold | 11 043 |
| Occurrences supplémentaires de formulations identiques | 257 |
| Groupes de formulations avec plusieurs notes | 57 |

Les notes de 0 à 5 comptent respectivement 1 651, 2 182, 2 129, 112, 3 998 et 1 229 lignes. Une note 3 est rare. Examiner le sens des étiquettes et les désaccords avant un rééquilibrage. Préserver la version brute. Une divergence peut refléter un contexte différent.

Empreinte SHA-256 de référence : `26ffcf35adb49793a2d11890de8cdc2bd8e43432b403ad5a4c39f5e481ee9f9e`.

### Doublons et notes divergentes

Examen du 17 décembre 2026. Le corpus traduit en français des phrases sources anglaises. Parmi les 231 formulations répétées, 174 gardent une note unique. Les 57 groupes divergents ne diffèrent que d’un point, sauf deux. Les paires les plus fréquentes sont 0/1 (18 groupes), 4/5 (18) et 1/2 (15).

| Cause | Groupes |
|---|---:|
| Sources anglaises distinctes réunies par une même traduction | 36 |
| Même phrase anglaise annotée deux fois | 15 |
| Pseudo-sentiments, « je me sens » suivi d’une interprétation | 4 |
| Écart de deux points ou plus | 2 |

Le premier cas relève du bruit de traduction plutôt que d’un désaccord. Le deuxième permet de mesurer l’accord entre annotations. Les pseudo-sentiments reçoivent tantôt `denial`, tantôt `feeling`, avec des notes de 2 à 5. Cette règle reste à écrire. Dans 31 des 57 groupes, les colonnes `tips` diffèrent aussi. Elles fournissent les étiquettes historiques du classifieur et demandent la même révision que les notes. Le corpus contient aussi des propos haineux, à exclure de tout exemple affiché.

L’audit applique une seconde normalisation qui ignore aussi les variantes d’apostrophe et la ponctuation finale.

| Mesure normalisée | Résultat |
|---|---:|
| Formulations distinctes | 10 934 |
| Groupes de formulations répétées | 310 |
| Groupes avec plusieurs notes | 109 |
| Groupes avec un écart de deux points ou plus | 4 |
| Groupes répartis sur plusieurs valeurs de `fivefold` | 244 |

La validation croisée historique place donc souvent une même formulation dans l’entraînement et dans le test. Ses scores sont optimistes et ne servent pas de référence. Séparer à nouveau les ensembles par groupes. Fusionner chaque groupe pour la cible française et conserver les notes brutes à côté. Vérifier si la note 3 signifie un contexte insuffisant plutôt qu’un niveau intermédiaire. Le détail par phrase reste dans `archives-locales/analyses/`.

### Étiquettes historiques

Effectifs des étiquettes du classifieur dans l’export 0.0.2 (11 301 lignes ; une ligne peut en porter plusieurs). Le sens de chaque étiquette n’est documenté que par son nom : le guide d’annotation historique reste à retrouver. Les colonnes `step_facts`, `step_emotions`, `step_needs` et `step_proposals` suivent les quatre étapes de la CNV.

| Étiquette | Lignes |
|---|---|
| `tip_fact` | 2163 |
| `tip_generalisation` | 1979 |
| `tip_feeling` | 1951 |
| `tip_reproach` | 1938 |
| `tip_morality` | 1688 |
| `tip_labelling` | 1559 |
| `tip_provocation` | 1055 |
| `tip_unsolicited` | 982 |
| `tip_empathy` | 893 |
| `tip_clarity` | 849 |
| `tip_realistic` | 828 |
| `tip_activity` | 820 |
| `tip_action` | 802 |
| `tip_person` | 781 |
| `tip_where` | 779 |
| `tip_why` | 768 |
| `tip_howmany` | 673 |
| `tip_when` | 670 |
| `tip_positive` | 547 |
| `tip_positivebias` | 545 |
| `tip_selfempathy` | 525 |
| `tip_denial` | 362 |
| `tip_interpretation` | 349 |
| `tip_need` | 338 |
| `tip_negative` | 310 |
| `tip_dialogue` | 301 |
| `tip_comparison` | 226 |
| `tip_thismany` | 147 |
| `tip_deserves` | 133 |
| `tip_time` | 123 |
| `tip_unavailable` | 89 |
| `tip_objective` | 85 |
| `tip_who` | 78 |
| `tip_location` | 72 |
| `tip_demand` | 72 |
| `tip_sacrifice` | 68 |
| `tip_what` | 64 |
| `tip_unrealistic` | 32 |
| `tip_duality` | 5 |

Regroupements `group_*` :

| Étiquette | Lignes |
|---|---|
| `group_judgemental` | 4084 |
| `group_fault` | 2343 |
| `group_fact` | 2163 |
| `group_feeling` | 2131 |
| `group_empathy` | 1785 |
| `group_provocation` | 1055 |
| `group_unsolicited` | 982 |
| `group_realistic` | 828 |
| `group_unprecise` | 619 |
| `group_positive` | 547 |
| `group_positivebias` | 545 |
| `group_need` | 338 |
| `group_negative` | 310 |
| `group_precise` | 261 |
| `group_demanding` | 72 |
| `group_unrealistic` | 32 |

## Droits de réutilisation

L’auteur de MotMiroir a rédigé les documents de conception et les annotations du corpus, avec des apports de psychologues. Les formulations de questions et les contenus pédagogiques sont trop sommaires pour être repris tels quels. Ils servent de point de départ et seront réécrits. En cas de doute sur une partie du corpus, la réannoter ou la réécrire plutôt que bloquer le projet.

Le nom Sereniiti et ses visuels ne sont pas réutilisés. Le code et les notebooks d’autres contributeurs, par exemple dans `models-exploration`, ne sont repris qu’après réécriture.

## Ordre de reprise

1. Comparer les classeurs aux exports, écrire la règle des pseudo-sentiments, fusionner les groupes, figer le schéma et séparer les ensembles sans fuite.
2. Reproduire une référence légère et documenter les écarts entre Python et le navigateur.
3. Définir la taxonomie des critères à partir du corpus de connaissances ([taxonomie.md](taxonomie.md)), rédiger un conseil générique par critère et le faire relire.
4. Mettre en ligne une démo sur exemples fictifs après vérification du trafic réseau. Ouvrir ensuite les retours et le LLM selon le [cahier des charges](cahier-des-charges.md).
