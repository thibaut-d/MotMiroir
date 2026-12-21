# Corpus de connaissances

Ce corpus éclaire les décisions de conception de MotMiroir : les catégories de problèmes du classifieur, la définition du score du régresseur et les conseils associés. Il documente la communication non violente (CNV), d’où part le projet historique, et les autres approches de la communication interpersonnelle et des compétences psychosociales, pour remettre en question le cadre historique plutôt que le confirmer.

Les fiches sont écrites d’abord, approche par approche. La [synthèse transversale](synthese.md) vient ensuite et en dégage les phénomènes, les accords et les désaccords. Les décisions restent au porteur du projet. Conception détaillée : [docs/superpowers/specs/2026-12-17-corpus-connaissances-design.md](../superpowers/specs/2026-12-17-corpus-connaissances-design.md).

## Mode d’emploi

Chaque fiche suit le même plan : En bref, Modèle, Ce que l’approche juge problématique dans une formulation, Ce qu’elle conseille, Gradation, Limites et critiques, Preuves disponibles, Intérêt pour MotMiroir, Sources, À vérifier dans l’ouvrage. Les exemples sont inventés. « Intérêt pour MotMiroir » est une interprétation des rédacteurs, distincte de ce que disent les sources.

Les sources sont citées par identifiant, par exemple `[ROSENBERG-2015, p. 41]`, et décrites une seule fois dans [sources.md](sources.md), avec leur statut de lecture. Le texte est reformulé et les citations comptent moins de 15 mots. « À vérifier dans l’ouvrage » liste au plus cinq points à contrôler sur papier.

Contrôler la structure, les citations et la bibliographie :

```sh
python outils/verifier_connaissances.py
```

## Niveaux de preuve

| Niveau | Signification |
|---|---|
| A | Méta-analyse ou plusieurs essais contrôlés randomisés concordants |
| B | Au moins un essai contrôlé ou plusieurs études quasi expérimentales de qualité correcte |
| C | Études observationnelles, études sans groupe contrôle, consensus d’experts |
| D | Aucune étude publiée, ou résultats contraires |

« Sans objet » s’applique aux fondations théoriques et aux référentiels quand la notion d’efficacité ne s’applique pas. Le niveau porte sur l’approche entière. La synthèse attribue en plus un niveau à chaque catégorie candidate, à partir des études sur des formulations précises.

## Fiches

| Famille | Fiche | Statut |
|---|---|---|
| CNV et approches proches | `cnv` | rédigée |
| | `message-je-gordon` | rédigée |
| | `approche-centree-personne` | rédigée |
| | `gottman` | rédigée |
| | `desc-affirmation-de-soi` | rédigée |
| | `eft-johnson` | rédigée |
| | `espere-salome` | rédigée |
| | `faber-mazlish` | rédigée |
| Conflit, négociation, feedback | `negociation-raisonnee` | rédigée |
| | `conversations-difficiles` | rédigée |
| | `conversations-cruciales` | rédigée |
| | `feedback-sbi` | rédigée |
| | `radical-candor` | rédigée |
| Approches cliniques | `distorsions-cognitives` | rédigée |
| | `dear-man-tcd` | rédigée |
| | `entretien-motivationnel` | rédigée |
| Approches populaires à preuve faible | `analyse-transactionnelle` | rédigée |
| | `triangle-karpman` | rédigée |
| | `process-communication` | rédigée |
| Fondations | `palo-alto` | rédigée |
| | `politesse-face` | rédigée |
| | `communication-ecrite` | rédigée |
| Compétences psychosociales | `cps-oms` | rédigée |
| | `cps-sante-publique-france` | rédigée |
| | `casel` | rédigée |
| Classification automatique | `taxonomies-tal` | rédigée |

## Études ciblées

Une étude ciblée approfondit une question d'annotation précise à partir des fiches et d'autres sources. Elle ne suit pas le plan des fiches et n'est pas contrôlée par `verifier_connaissances.py`.

- [Juger le prédicat, pas le « je me sens »](pseudo-sentiments.md) · les pseudo-sentiments (« je me sens rejeté », « je sens que tu… ») chez Rosenberg, les cadres voisins, la linguistique et le corpus historique, avec une table de décision. Elle a nourri le critère B5 de la [taxonomie](../taxonomie.md).
