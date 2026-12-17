# Corpus de connaissances sur la communication interpersonnelle — conception

17 décembre 2026.

## Intention

MotMiroir est refondu : ce n’est plus une application de communication non violente (CNV), mais une aide à l’écriture dans les situations potentiellement difficiles (voir le [cahier des charges](../../cahier-des-charges.md), section 0). Les prochaines décisions de conception portent sur la liste des catégories de problèmes du classifieur, la définition du score du régresseur et les conseils génériques associés à chaque catégorie.

Le corpus de connaissances doit éclairer ces décisions. Il documente la CNV en profondeur, puisque le projet historique en part, et les autres approches de la communication interpersonnelle et des compétences psychosociales. Il doit permettre de remettre en question le cadre historique, pas de le confirmer.

## Objectifs

- Une fiche par approche, au même plan, sourcée, avec le niveau de preuve et les critiques.
- Une bibliographie centrale où chaque source a un identifiant stable, citée depuis les fiches.
- Une synthèse transversale, écrite après les fiches, qui dégage les phénomènes de formulation repérés par les approches, leurs accords, leurs désaccords et les conseils proposés. Elle propose des catégories candidates sans les trancher.

## Non-objectifs

- Décider des catégories, de l’échelle ou des conseils définitifs. Ces décisions reviennent au porteur du projet après lecture.
- Produire du contenu pédagogique destiné aux utilisateurs de l’application.
- Couvrir toute la littérature. Le périmètre est fixé ci-dessous.
- Spécialiser l’analyse par contexte (couple, famille, travail, voisinage, administration). La première version est généraliste : toutes les situations ont le même poids dans les fiches et la synthèse. La spécialisation par contexte choisi par l’utilisateur est une piste pour plus tard, que les fiches peuvent signaler.

## Anti-objectifs

Le corpus échoue, même complet, s’il :
- reprend le cadre de la CNV comme grille de lecture des autres approches ;
- présente une approche sans ses limites ni son niveau de preuve, ou traite de la même façon une méthode validée par des essais et une méthode populaire sans preuve ;
- contient des affirmations sans source vérifiable, ou cite comme lue une source connue seulement de seconde main ;
- reproduit des listes, tableaux ou passages protégés (inventaire des sentiments du CNVC, listes de Rosenberg, grilles commerciales), ce qui empêcherait de publier le dépôt.

## Contraintes

- Markdown, en français. Les sources peuvent être dans toute langue.
- Le dépôt a vocation à devenir public. Le texte est reformulé. Citations de moins de 15 mots, entre guillemets, avec la source. Au plus quelques mots d’exemple tirés d’une liste protégée.
- Aucune phrase du corpus historique privé dans `docs/`.
- Chaque fiche est autonome : un lecteur peut la lire sans les autres.

## Approches envisagées

1. **Une fiche par approche.** Fidèle à chaque source, facile à compléter. La comparaison reste à faire.
2. **Une fiche par phénomène** (généralisation, reproche, intention prêtée…). Directement exploitable, mais oblige à fixer les phénomènes avant d’avoir étudié les approches, au risque de reconduire le cadre historique.
3. **Les deux, dans cet ordre.** Les fiches par approche d’abord, puis une synthèse transversale qui en dégage les phénomènes.

**Choix du porteur du projet : l’approche 3**, pour que la comparaison découle des sources et non d’une liste fixée d’avance.

## Organisation des fichiers

```text
docs/connaissances/
  README.md                 index : objet, mode d’emploi, liste des fiches, niveaux de preuve
  sources.md                bibliographie centrale, triée par identifiant
  synthese.md               synthèse transversale, écrite en dernier
  approches/<fiche>.md      une fiche par approche (liste ci-dessous)
```

## Périmètre : 26 fiches

Validé par le porteur du projet, qui a ajouté la fiche `taxonomies-tal`.

| Famille | Fiches |
|---|---|
| CNV et approches proches | `cnv` (Rosenberg et continuateurs : d’Ansembourg, Kashtan, Lasater), `message-je-gordon` (message-je, écoute active), `approche-centree-personne` (Rogers, écoute empathique), `gottman`, `desc-affirmation-de-soi`, `eft-johnson`, `espere-salome`, `faber-mazlish` |
| Conflit, négociation, feedback | `negociation-raisonnee` (Fisher et Ury), `conversations-difficiles` (Stone, Patton, Heen), `conversations-cruciales` (Patterson et al.), `feedback-sbi` (Center for Creative Leadership), `radical-candor` (Scott) |
| Approches cliniques | `distorsions-cognitives` (Beck, Burns), `dear-man-tcd` (Linehan), `entretien-motivationnel` (Miller et Rollnick) |
| Approches populaires à preuve faible | `analyse-transactionnelle` (Berne), `triangle-karpman`, `process-communication` (Kahler) |
| Fondations | `palo-alto` (Watzlawick), `politesse-face` (Goffman, Brown et Levinson), `communication-ecrite` (malentendus de ton, communication médiée par ordinateur) |
| Classification automatique | `taxonomies-tal` : modèles computationnels de politesse, taxonomies d’incivilité, de toxicité et de condescendance, schémas d’annotation de conflits. Moins ancrée dans la pratique que les autres familles, elle apporte des catégories détectables par un classifieur et des mesures d’accord entre annotateurs. La fiche adapte la rubrique « Ce qu’elle conseille » : ces travaux classent sans conseiller. |
| Compétences psychosociales | `cps-oms`, `cps-sante-publique-france` (référentiel 2022), `casel` |

## Plan d’une fiche

```markdown
# <Nom de l’approche>

> Fiche du corpus de connaissances MotMiroir · rédigée le <date> · niveau de preuve : <A–D>

## En bref
Trois à cinq phrases : origine, auteurs, domaine, idée centrale.

## Modèle
Les concepts et étapes de l’approche, reformulés.

## Ce que l’approche juge problématique dans une formulation
Les phénomènes repérés, avec la terminologie de l’approche et un exemple fictif en français pour chacun.

## Ce qu’elle conseille
Les reformulations ou démarches proposées, avec un exemple fictif.

## Gradation
Ce qui, selon l’approche, rend une formulation plus ou moins difficile à recevoir : intensité, cible (comportement ou personne), généralisation, menace pour la face, escalade. Sert à définir le score du régresseur.

## Limites et critiques
Critiques publiées, angles morts, conditions où l’approche s’applique mal.

## Preuves disponibles
Études, revues, méta-analyses : type, effectif, résultat, qualité. Ce qui n’a jamais été testé.

## Intérêt pour MotMiroir
Ce qui peut servir aux catégories, au score ou aux conseils. Ce qui ne s’applique pas à un message écrit. Points de désaccord avec d’autres fiches.

## Sources
Liste des identifiants cités, avec pour chacun le statut de lecture.

## À vérifier dans l’ouvrage
Au plus cinq points précis à contrôler sur papier, avec la page ou le chapitre quand ils sont connus.
```

Les exemples sont inventés et en français. L’« Intérêt pour MotMiroir » est marqué comme interprétation des rédacteurs, distinct de ce que disent les sources.

## Niveaux de preuve

Attribués par approche, pour son efficacité sur la communication ou les relations, d’après la meilleure preuve trouvée :

| Niveau | Signification |
|---|---|
| A | Méta-analyse ou plusieurs essais contrôlés randomisés concordants |
| B | Au moins un essai contrôlé ou plusieurs études quasi expérimentales de qualité correcte |
| C | Études observationnelles, études sans groupe contrôle, consensus d’experts |
| D | Aucune étude publiée, ou résultats contraires |

Les fondations théoriques (Palo Alto, politesse et face) et les référentiels de compétences psychosociales reçoivent « sans objet » quand la notion d’efficacité ne s’applique pas, avec une explication.

Ce niveau porte sur l’approche entière. Une approche peu validée peut pourtant repérer un phénomène bien établi, et inversement. Les fiches signalent donc aussi, dans « Preuves disponibles », les études qui portent sur une formulation précise (par exemple message-je contre message-tu). La synthèse attribue à chaque catégorie candidate son propre niveau de preuve, sur la même échelle, à partir de ces études (appel du rédacteur).

## Accès aux sources

Les rédacteurs travaillent à partir de sources accessibles en ligne. Ils privilégient les extraits publiés par les auteurs ou les éditeurs, les articles, les revues systématiques et les manuels en accès ouvert. Une source qu’ils n’ont pas lue entièrement garde honnêtement le statut « partiellement lu », « résumé ou notice seulement » ou « cité de seconde main ».

Le porteur du projet possède certains ouvrages en version papier, mais ne peut pas les numériser. Chaque fiche se termine donc par une courte section « À vérifier dans l’ouvrage » : au plus cinq points précis, avec la page ou le chapitre quand ils sont connus, dont la vérification changerait le contenu de la fiche. Après vérification, le statut de la source et la fiche sont mis à jour.

## Bibliographie

`sources.md` liste chaque source une seule fois :

```markdown
### ROSENBERG-2015
Rosenberg, M. B. (2015). *Nonviolent Communication: A Language of Life* (3e éd.). PuddleDancer Press. ISBN 978-1-892005-28-1.
- Accès : <URL ou « ouvrage »> · consulté le <date>
- Statut : lu en entier | partiellement lu (préciser) | résumé ou notice seulement | cité de seconde main par <ID>
- Cité dans : cnv, synthese
```

Identifiant : NOM-ANNÉE en majuscules, suffixe a, b… en cas de collision. Dans les fiches, citer par `[ROSENBERG-2015]`, avec la page ou la section quand elle est connue. Chaque identifiant cité dans une fiche existe dans `sources.md`, et chaque entrée de `sources.md` est citée au moins une fois.

## Synthèse transversale

Écrite après les 26 fiches, à partir d’elles seulement. Elle contient :
- une section sur l’échelle du score : ce qui fait varier la difficulté d’une formulation selon les approches, confrontée à la note historique de 0 à 5 ;
- un tableau des phénomènes de formulation (lignes) par approche (colonnes), indiquant si l’approche le repère, sous quel nom, et ce qu’elle conseille ;
- les accords forts, les désaccords (par exemple sur « je me sens rejeté » entre la CNV et l’EFT) et les phénomènes repérés par une seule approche ;
- ce qui est propre à l’écrit, d’après `communication-ecrite` et `politesse-face` ;
- une liste de catégories candidates pour le classifieur, chacune avec ses approches d’appui, son niveau de preuve et les questions ouvertes ;
- une confrontation avec les étiquettes historiques `tips`, en ne citant que leurs noms de colonnes.

Les décisions restent au porteur du projet.

## Matériau existant

`research_notes/Pseudo sentiments et communication non violente/` (quatre fichiers de notes) et `reports/Pseudo sentiments et communication non violente.md` contiennent déjà une recherche sur la CNV, Gordon, Gottman, DESC, l’EFT, ESPERE, les preuves empiriques et la linguistique française. Les rédacteurs des fiches concernées les lisent d’abord et vérifient les sources avant de les reprendre. Ces dossiers restent hors de Git tant que leur contenu n’a pas été relu pour les droits.

## Relectures

Appel du rédacteur : la fiche `cnv` est rédigée d’abord, comme fiche pilote. Le porteur du projet la relit et valide le plan de fiche et le barème des preuves avant que les 25 autres soient lancées. Une relecture finale porte ensuite sur l’ensemble des fiches avant la synthèse.

## Laissé au constructeur

- La répartition du travail de recherche et de rédaction.
- La longueur des fiches, selon la matière disponible.
- Le choix des sources dans les limites ci-dessus, en privilégiant les sources primaires, les revues systématiques et les publications à comité de lecture.
- Un contrôle automatique de cohérence entre les citations des fiches et `sources.md`, s’il est jugé utile.
