# Corpus de connaissances — plan de réalisation

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Produire `docs/connaissances/` : 26 fiches sourcées au même plan, une bibliographie centrale et une synthèse transversale qui éclaire les catégories, le score et les conseils de MotMiroir.

**Architecture:** Un vérificateur en Python standard contrôle la structure des fiches, les citations et les citations longues. On écrit la fiche pilote CNV, on attend la validation du porteur, puis on produit les 25 autres fiches par famille, on les relit ensemble et on écrit la synthèse.

**Tech Stack:** Markdown, Python 3.10+ (bibliothèque standard, `unittest`), recherche Web.

**Spec:** [docs/superpowers/specs/2026-12-17-corpus-connaissances-design.md](../specs/2026-12-17-corpus-connaissances-design.md)

## Global Constraints

- Markdown, en français. Sources dans toute langue.
- Texte reformulé. Citations de moins de 15 mots, entre guillemets, avec la source. Au plus quelques mots d’exemple tirés d’une liste protégée (inventaire du CNVC, listes de Rosenberg, grilles commerciales).
- Aucune phrase du corpus historique privé dans `docs/`. Les étiquettes historiques ne sont citées que par leurs noms de colonnes.
- Exemples inventés, en français.
- Chaque fiche est autonome.
- Une source non lue entièrement garde le statut « partiellement lu », « résumé ou notice seulement » ou « cité de seconde main par <ID> ». Ne jamais la marquer « lu en entier » sans l’avoir lue.
- « Intérêt pour MotMiroir » est marqué comme interprétation des rédacteurs.
- Toutes les situations (couple, famille, travail, voisinage, administration) ont le même poids.
- Le cadre de la CNV n’est pas la grille de lecture des autres approches.
- `research_notes/` et `reports/` restent hors de Git.
- Les commits se font en local à la fin de chaque tâche. On ne pousse qu’avec l’accord du porteur, à la fin.

## Review Focus

1. Citation avec page ou section, `[ROSENBERG-2015, p. 41]` : doit être reconnue comme citant `ROSENBERG-2015`.
2. Plusieurs identifiants dans un même crochet, `[GOTTMAN-1999 ; KUBANY-1992]` : chacun doit être reconnu.
3. Titres de section écrits avec une apostrophe droite (`Ce qu'elle conseille`) : doivent être acceptés comme la forme typographique.
4. Liens Markdown `[texte](url)` et cases à cocher : ne doivent pas être pris pour des citations.
5. Source sans date (site Web) : identifiant en `-SD`, par exemple `CNVC-SD`, accepté.

Les tests correspondants sont dans la tâche 1.

---

### Task 1: Vérificateur et ossature du corpus

**Files:**
- Create: `outils/verifier_connaissances.py`
- Create: `tests/test_connaissances.py`
- Create: `docs/connaissances/README.md`
- Create: `docs/connaissances/sources.md`
- Create: `docs/connaissances/approches/.gitkeep`

**Interfaces:**
- Produces:
  - `SECTIONS: tuple[str, ...]` : les dix titres de section d’une fiche, dans l’ordre (`En bref`, `Modèle`, `Ce que l’approche juge problématique dans une formulation`, `Ce qu’elle conseille`, `Gradation`, `Limites et critiques`, `Preuves disponibles`, `Intérêt pour MotMiroir`, `Sources`, `À vérifier dans l’ouvrage`).
  - `STATUTS: tuple[str, ...]` : `lu en entier`, `partiellement lu`, `résumé ou notice seulement`, `cité de seconde main par`.
  - `citations(texte: str) -> set[str]` : identifiants cités. Un identifiant correspond à `[A-Z][A-Z0-9]*(?:-[A-Z0-9]+)*-(?:\d{4}[a-z]?|SD)`. Un crochet peut contenir plusieurs identifiants séparés par `;` et un complément après une virgule. Un crochet suivi de `(` (lien) est ignoré.
  - `lire_sources(chemin: Path) -> dict[str, dict]` : pour chaque titre `### ID`, `{"statut": str | None, "cite_dans": set[str]}`, lus sur les lignes `- Statut : …` et `- Cité dans : a, b`.
  - `verifier(dossier: Path) -> list[str]` : liste des erreurs, vide si tout va bien.
  - CLI : `python outils/verifier_connaissances.py [dossier]`, dossier par défaut `docs/connaissances`. Affiche les erreurs et sort en code 1, ou affiche `OK : <n> fiches, <m> sources` et sort en code 0.
- Règles de `verifier` (une erreur par manquement, préfixée par le nom du fichier) :
  - chaque `approches/<nom>.md` commence par `# ` puis contient une ligne `> Fiche du corpus de connaissances MotMiroir · rédigée le AAAA-MM-JJ · niveau de preuve : X` avec X dans `A`, `B`, `C`, `D`, `sans objet` ;
  - ses titres `## ` sont exactement `SECTIONS`, dans l’ordre, apostrophes `'` et `’` confondues ;
  - la section `À vérifier dans l’ouvrage` contient au plus 5 éléments de liste ;
  - tout identifiant cité dans une fiche ou dans `synthese.md` existe dans `sources.md` ;
  - toute entrée de `sources.md` est citée au moins une fois, a un statut commençant par une valeur de `STATUTS`, et son `Cité dans` égale l’ensemble des fiches qui la citent (`synthese` pour `synthese.md`) ;
  - aucun passage entre `« »` ou `“ ”`, dans les fiches, `synthese.md` ou `README.md`, ne dépasse 15 mots.

- [ ] **Step 1: Écrire les tests en échec dans `tests/test_connaissances.py`**

Chaque test construit un dossier temporaire (`tempfile.TemporaryDirectory`) avec `approches/` et `sources.md`, à partir d’une fiche valide de référence générée par une fonction d’aide `fiche(**remplacements)`.

```python
def test_corpus_valide(self):           # fiche + source cohérentes
    self.assertEqual(verifier(d), [])
def test_citation_avec_page(self):
    self.assertEqual(citations("voir [ROSENBERG-2015, p. 41]"), {"ROSENBERG-2015"})
def test_plusieurs_identifiants(self):
    self.assertEqual(citations("[GOTTMAN-1999 ; KUBANY-1992a]"), {"GOTTMAN-1999", "KUBANY-1992a"})
def test_source_sans_date(self):
    self.assertEqual(citations("[CNVC-SD]"), {"CNVC-SD"})
def test_lien_et_case_ignores(self):
    self.assertEqual(citations("[ABC-2020](https://x) - [ ] tâche [x]"), set())
def test_apostrophe_droite_acceptee(self):   # "Ce qu'elle conseille"
    self.assertEqual(verifier(d), [])
def test_section_manquante(self):            # sans "Gradation"
    self.assertTrue(any("Gradation" in e for e in verifier(d)))
def test_niveau_invalide(self):               # "niveau de preuve : E"
    self.assertTrue(any("niveau de preuve" in e for e in verifier(d)))
def test_citation_inconnue(self):             # [ABSENT-2001]
    self.assertTrue(any("ABSENT-2001" in e for e in verifier(d)))
def test_source_jamais_citee(self):
    self.assertTrue(any("jamais citée" in e for e in verifier(d)))
def test_cite_dans_incoherent(self):          # "Cité dans : autre"
    self.assertTrue(any("Cité dans" in e for e in verifier(d)))
def test_statut_invalide(self):               # "Statut : lu rapidement"
    self.assertTrue(any("Statut" in e for e in verifier(d)))
def test_citation_trop_longue(self):          # « » de 16 mots
    self.assertTrue(any("15 mots" in e for e in verifier(d)))
def test_trop_de_points_a_verifier(self):     # 6 éléments
    self.assertTrue(any("À vérifier" in e for e in verifier(d)))
def test_vrai_corpus(self):                   # sur docs/connaissances du dépôt
    self.assertEqual(verifier(RACINE / "docs" / "connaissances"), [])
```

- [ ] **Step 2: Lancer les tests et constater l’échec**

Run: `python -m unittest tests.test_connaissances -v`
Expected: ERROR, `ModuleNotFoundError: No module named 'outils.verifier_connaissances'`

- [ ] **Step 3: Implémenter `outils/verifier_connaissances.py`**

Bibliothèque standard uniquement, comme `outils/audit_corpus.py`. Normaliser `’` en `'` avant de comparer les titres. Compter les mots d’une citation avec `str.split()`.

- [ ] **Step 4: Créer l’ossature**

- `docs/connaissances/README.md` : objet du corpus (deux phrases reprises de l’intention de la spec), mode d’emploi (plan d’une fiche, format de citation, commande du vérificateur), tableau des niveaux de preuve copié de la spec, tableau des 26 fiches par famille avec le statut « à rédiger », lien vers `sources.md` et `synthese.md`.
- `docs/connaissances/sources.md` : titre `# Sources du corpus de connaissances` et le format d’une entrée, sans entrée.

- [ ] **Step 5: Lancer tous les tests**

Run: `python -m unittest discover -s tests`
Expected: OK (le corpus vide est valide)

- [ ] **Step 6: Commit**

```bash
git add outils/verifier_connaissances.py tests/test_connaissances.py docs/connaissances
git commit -m "Créer l'ossature du corpus de connaissances et son vérificateur"
```

### Task 2: Fiche pilote CNV

**Files:**
- Create: `docs/connaissances/approches/cnv.md`
- Modify: `docs/connaissances/sources.md`, `docs/connaissances/README.md` (statut de la fiche)

**Interfaces:**
- Consumes: plan de fiche (`SECTIONS`), format de `sources.md`, vérificateur de la tâche 1.

- [ ] **Step 1: Rassembler la matière**

Lire `research_notes/Pseudo sentiments et communication non violente/` (surtout `cnv_faux_sentiments.md` et `preuves_empiriques.md`) et `reports/Pseudo sentiments et communication non violente.md`. Vérifier chaque source avant de la reprendre. Compléter par une recherche Web : modèle en quatre étapes, empathie et auto-empathie, demande et exigence, continuateurs (d’Ansembourg, Kashtan, Lasater), critiques, revues d’efficacité.

- [ ] **Step 2: Rédiger `approches/cnv.md` et ses entrées dans `sources.md`**

Couvrir le modèle entier, pas seulement les pseudo-sentiments. « Gradation » : ce qui, selon la CNV, rend une formulation plus difficile à recevoir. « Intérêt pour MotMiroir » : signaler les désaccords connus avec l’EFT et Gottman.

- [ ] **Step 3: Vérifier**

Run: `python outils/verifier_connaissances.py`
Expected: `OK : 1 fiches, <m> sources`

- [ ] **Step 4: Commit**

```bash
git add docs/connaissances
git commit -m "Rédiger la fiche pilote sur la communication non violente"
```

- [ ] **Step 5: Point d’arrêt**

Présenter la fiche au porteur du projet. Attendre sa validation du plan de fiche et du barème des preuves. Reporter ses corrections dans la spec, le vérificateur et la fiche avant la tâche 3.

### Task 3: Fiches par famille

Sept lots indépendants, rédigés en parallèle. Chaque lot :
1. recherche ses approches et rédige `approches/<fiche>.md` ;
2. écrit ses entrées bibliographiques dans `research_notes/corpus/<lot>-sources.md`, au format de `sources.md`, sans toucher `sources.md` ;
3. rend la liste des fiches et des identifiants.

| Lot | Fiches |
|---|---|
| proches | `message-je-gordon`, `approche-centree-personne`, `gottman`, `desc-affirmation-de-soi`, `eft-johnson`, `espere-salome`, `faber-mazlish` |
| conflit | `negociation-raisonnee`, `conversations-difficiles`, `conversations-cruciales`, `feedback-sbi`, `radical-candor` |
| cliniques | `distorsions-cognitives`, `dear-man-tcd`, `entretien-motivationnel` |
| populaires | `analyse-transactionnelle`, `triangle-karpman`, `process-communication` |
| fondations | `palo-alto`, `politesse-face`, `communication-ecrite` |
| cps | `cps-oms`, `cps-sante-publique-france`, `casel` |
| tal | `taxonomies-tal` |

**Files:**
- Create: les 25 fiches ci-dessus dans `docs/connaissances/approches/`
- Modify: `docs/connaissances/sources.md`, `docs/connaissances/README.md`

**Interfaces:**
- Consumes: `approches/cnv.md` validée comme modèle de ton et de niveau de détail.

- [ ] **Step 1: Lancer les sept lots**

Chaque lot reçoit la spec, la fiche `cnv.md`, les contraintes globales et la règle : un identifiant déjà présent dans `sources.md` est réutilisé tel quel.

- [ ] **Step 2: Fusionner les bibliographies dans `sources.md`**

Fusionner les entrées des sept fichiers. Dédoublonner les sources identiques sous un seul identifiant et corriger les fiches en conséquence. Garder le statut de lecture le plus prudent en cas de divergence. Recalculer les `Cité dans`. Trier par identifiant.

- [ ] **Step 3: Vérifier**

Run: `python outils/verifier_connaissances.py`
Expected: `OK : 26 fiches, <m> sources`

- [ ] **Step 4: Commit**

```bash
git add docs/connaissances
git commit -m "Rédiger les fiches des approches de communication interpersonnelle"
```

### Task 4: Relecture de l’ensemble

**Files:**
- Modify: fiches et `sources.md` selon la relecture

- [ ] **Step 1: Faire relire les 26 fiches par un relecteur neuf**

Il contrôle : statuts de lecture plausibles (une source payante marquée « lu en entier » est suspecte), citations et listes protégées, autonomie des fiches, cohérence des niveaux de preuve entre fiches, lecture des approches au prisme de la CNV, situations privilégiées implicitement, affirmations sans source.

- [ ] **Step 2: Corriger et revérifier**

Run: `python outils/verifier_connaissances.py`
Expected: `OK : 26 fiches, <m> sources`

- [ ] **Step 3: Commit**

```bash
git add docs/connaissances
git commit -m "Relire et corriger les fiches du corpus de connaissances"
```

### Task 5: Synthèse transversale

**Files:**
- Create: `docs/connaissances/synthese.md`
- Modify: `docs/connaissances/sources.md`, `docs/connaissances/README.md`, `README.md` (lien dans « À explorer »)

- [ ] **Step 1: Rédiger `synthese.md` à partir des seules fiches**

Sections exigées par la spec :
- échelle du score, confrontée à la note historique de 0 à 5 ;
- tableau phénomènes × approches ;
- accords, désaccords, phénomènes repérés par une seule approche ;
- spécificités de l’écrit ;
- catégories candidates, chacune avec approches d’appui, niveau de preuve A à D et questions ouvertes ;
- confrontation avec les noms de colonnes `tips` historiques (voir `docs/reprise.md`).

Les décisions restent au porteur du projet.

- [ ] **Step 2: Vérifier et lancer tous les tests**

Run: `python outils/verifier_connaissances.py` puis `python -m unittest discover -s tests`
Expected: `OK : 26 fiches, <m> sources` puis OK

- [ ] **Step 3: Commit**

```bash
git add docs/connaissances README.md
git commit -m "Rédiger la synthèse transversale du corpus de connaissances"
```

- [ ] **Step 4: Présenter la synthèse au porteur et demander l’autorisation de pousser**
