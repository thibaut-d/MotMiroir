# Premier modèle léger : conception

Rédigé le 19 décembre 2026. Validé par le porteur (« écrit le plan détaillé et go en autonomie »). Les choix techniques ci-dessous ont été faits par Claude, à sa demande.

## Intention

Vérifier tôt que l'analyse locale est faisable dans le navigateur avec la base v1, qui compte 600 messages et 2 486 phrases. Le résultat doit dire ce qu'un modèle léger reconnaît déjà, ce qu'il rate et quelles données manquent. Le porteur a rappelé que le modèle doit être léger. Pour ce type de modèle, son expérience montre que le nettoyage du texte, le sac de mots et l'augmentation de données sont utiles. L'augmentation, en revanche, ne sert à rien pour un LLM ni pour BERT.

## Objectifs

- Un modèle de type sac de mots : n-grammes de mots et de caractères, plus quelques traits typographiques, avec une tête de régression logistique par sortie. C'est la « référence à n-grammes et petite tête de classification » demandée par le [cahier des charges](../../cahier-des-charges.md).
- **Sorties par phrase** :
  - une tête « rouge » ;
  - une tête par famille, de A à H ;
  - une tête par critère et par atout qui a assez d'exemples d'entraînement ;
  - le score composite calculé selon [score.md](../../score.md), à partir des critères détectés et de leur gravité médiane.
- **Augmentation comparée** selon le protocole de [evaluation.md](../../evaluation.md) §2, avec 3 graines et la même validation :
  - lot A : sans traitement ;
  - lot B : suréchantillonnage des critères rares ;
  - lot C : augmentation qui ne change pas les étiquettes.
- **Export** en un fichier JavaScript statique, avec une inférence en JavaScript pur sans dépendance. La parité avec Python est vérifiée automatiquement par Edge sans interface.
- **Démo minimale** hors connexion : une page qui découpe le texte en phrases, colore chaque phrase et liste les critères. Rien ne part sur le réseau et rien n'est stocké.
- **Rapport** :
  - mesures sur la validation ;
  - une seule mesure sur le test gelé, à la fin ;
  - fausses alertes sur les messages sans problème ;
  - poids du modèle et latence ;
  - les six cas fictifs ;
  - ce qu'il manque comme données.

## Non-objectifs

- Pas de Web Worker, pas de mise en cache hors ligne avancée, pas d'interface aboutie : ce sera l'étape « démo locale ».
- Pas d'indicateurs de message (I1 à I4) dans ce premier modèle.
- Pas de prédiction fine de la gravité : on prend la gravité médiane du critère dans l'entraînement, ce qui suffit pour le score.

## Anti-objectifs

- Toucher au test gelé pour régler quoi que ce soit. Il n'est lu qu'une fois, à la fin.
- Augmenter les données de validation ou de test.
- Un prétraitement JavaScript qui diverge de Python sans qu'un test le voie.
- Un modèle trop lourd pour un téléphone : la cible est un fichier de moins de 1 Mo compressé.

## Approches envisagées

1. **Régression logistique entraînée avec scikit-learn sur des traits produits par notre propre code**, exportée en JSON, avec une inférence écrite à la main. *Retenue.* L'inférence est un produit scalaire, facile à reproduire à l'identique en JavaScript. scikit-learn ne sert qu'à l'entraînement, dans un `.venv` local.
2. **Vectoriseur scikit-learn tel quel.** Il faudrait reproduire en JavaScript ses expressions régulières et son découpage en n-grammes : la parité serait fragile.
3. **Petit réseau, ou export ONNX ou WASM.** C'est plus lourd, et injustifié avant d'avoir une référence.

## Ce qui est décidé

- **Prétraitement** :
  - normalisation NFC ; apostrophes et guillemets unifiés ; minuscules ; accents retirés pour les traits de mots ; élisions séparées (« l'autre » donne « l' » et « autre ») ;
  - traits : unigrammes et bigrammes de mots, trigrammes de caractères dans les mots, traits typographiques (mot en capitales, « !! », « ?? », « ? », « ... », guillemets) et registre.
- **Entraînement et réglage** :
  - le vocabulaire est filtré par fréquence minimale sur l'entraînement ;
  - régression logistique avec `class_weight="balanced"`, et C choisi sur la validation ;
  - une tête n'est entraînée qu'à partir de 5 phrases positives en entraînement ;
  - le seuil de décision est réglé sur la validation quand elle contient au moins 5 phrases positives, sinon il vaut 0,5.
- **Affichage** : quand un critère n'est pas assez sûr mais que sa famille l'est, la démo affiche la famille.
- **Augmentation (lot C)**, réservée aux phrases d'entraînement :
  - suppression des accents, pour imiter la saisie sur téléphone ;
  - suppression aléatoire de mots ;
  - substitution de prénoms ;
  - suppression de la ponctuation finale.
  - Les phrases qui portent H1 ne voient jamais leur casse ni leur ponctuation modifiées.
  - L'article Medium du porteur (en R) n'a pas pu être consulté faute de lien. On l'intégrera ensuite.
- **Code** : le prétraitement, l'augmentation et l'inférence de référence n'utilisent que la bibliothèque standard. Seul l'entraînement dépend de scikit-learn, listé dans `entrainement/requirements.txt`.

## Ce qui est laissé au réalisateur

Les valeurs exactes de la grille de C, la fréquence minimale, le taux d'augmentation, ainsi que la mise en page de la démo et celle du rapport.
