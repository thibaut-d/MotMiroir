# Base v1, pilote ciblé — plan d'exécution

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Constituer `donnees/v1/` : les 300 messages de la v0 réannotés avec le guide révisé et 300 nouveaux messages, dont 200 visent un critère rare, puis mesurer le ciblage et l'accord.

**Architecture:** Trois outils Python sans dépendance (plan ciblé, fusion qui conserve les champs du ciblage et les répartitions de la v0, mesures), puis une chaîne d'agents LLM identique à celle de la v0 : rédacteurs Sonnet, annotateurs Opus et Sonnet indépendants.

**Tech Stack:** Python 3.10+, bibliothèque standard, `unittest`. Agents Claude lancés par l'outil Agent (modèles `sonnet` et `opus`).

**Spec:** [docs/superpowers/specs/2026-12-19-base-v1-pilote-design.md](../specs/2026-12-19-base-v1-pilote-design.md)

## Global Constraints

- Aucune dépendance hors bibliothèque standard ; les outils se lancent par `python -m outils.<nom>`.
- Fichiers JSON en UTF-8, fins de ligne LF, `ensure_ascii=False`.
- `donnees/v0/` n'est pas modifié.
- Critères ciblés : A2, A3, A4, A5, B4, B5, C2, C3, C4, C5, D2, D5, E1, E3, F1, F2, F3, F4, G1, G3, H1, H2.
- 200 emplacements ciblés (9 ou 10 par critère) et 100 emplacements libres, identifiants 301 à 600, graine 2027.
- Les rédacteurs ne lisent pas la taxonomie ; les annotateurs ne voient ni `cible`, ni `theme`, ni `phenomene`, ni `phenomene_code`.
- Le guide n'est pas modifié pendant l'annotation.
- Seuil de réussite : ciblage retrouvé par le consensus dans au moins 70 % des messages ciblés ; kappa « rouge ou non » au moins 0,93.

## Review Focus

1. **Fuite du code dans la consigne** : un texte `phenomene` qui contient un code (« B5 ») ou un nom de fiche (« pseudo-sentiment ») ; attendu : refusé par un test (tâche 1).
2. **Déplacement du test gelé** : un message de la v0 qui change de jeu (entraînement, validation, test) dans la v1 ; attendu : jeu identique (tâche 2).
3. **Copie pour annotateurs incomplète** : un champ de ciblage laissé dans la copie ; attendu : copie limitée à `id`, `registre`, `relation`, `situation`, `phrases` (tâche 4).
4. **Message ciblé sans phrase portant le critère dans aucune annotation** : il doit compter comme un échec, pas être ignoré (tâche 3).
5. **Nombre de phrases différent entre rédaction et annotation** : la fusion lève déjà une erreur ; l'agent annotateur doit recevoir la consigne de ne jamais fusionner ni couper une phrase (tâche 6).

---

### Task 1 : Plan de génération ciblé

**Files:**
- Modify: `outils/plan_generation.py`
- Test: `tests/test_plan_generation.py`

**Interfaces:**
- Produces: `PHENOMENES: dict[str, list[str]]` (code → au moins trois descriptions en langage courant) ; `plan_cible(n_libres: int, graine: int, debut: int, par_critere: dict[str, int] | None = None) -> list[dict]`. Chaque emplacement a `id, registre, relation, theme, cible, longueur`, plus `phenomene` et `phenomene_code` pour les ciblés (`cible` vaut alors `"ciblé"`). Ligne de commande : `python -m outils.plan_generation --cible GRAINE DEBUT SORTIE.json`.

- [ ] **Step 1 : tests** dans `tests/test_plan_generation.py`, classe `PlanCible`, avec `p = plan_cible(100, graine=1, debut=301)` :
  - `test_ids` : ids de 301 à 600, sans trou ;
  - `test_repartition_ciblee` : 200 emplacements `cible == "ciblé"`, chaque code de `PHENOMENES` présent 9 ou 10 fois, 22 codes ;
  - `test_registres_par_critere` : pour chaque code, l'écart entre le registre le plus et le moins représenté est au plus 1 ;
  - `test_libres` : 100 emplacements non ciblés, sans `phenomene`, cibles réparties selon `CIBLES` (delta 3) ;
  - `test_pas_de_code_dans_phenomene` : aucune description ne contient un code `[A-IP]\d` ni les mots « pseudo », « critère », « taxonomie », « gravité » ;
  - `test_deterministe` : même graine, même plan ; autre graine, plan différent.
- [ ] **Step 2 :** `python -m unittest tests.test_plan_generation` → échec (`ImportError: plan_cible`).
- [ ] **Step 3 : implémenter** `PHENOMENES` (trois descriptions ou plus par code, décrivant ce que fait l'auteur, par exemple pour B5 : « l'auteur dit qu'il se sent mis de côté ou trahi, comme si c'était un sentiment, alors que le mot décrit ce que l'autre lui a fait ») et `plan_cible`. Les descriptions d'un même code alternent dans l'ordre des emplacements. Les registres sont attribués en tourniquet par code ; relation et thème sont tirés comme dans `plan`. Les emplacements libres réutilisent `plan(n_libres, graine)` renumérotés. Le tout est mélangé puis numéroté à partir de `debut`.
- [ ] **Step 4 :** `python -m unittest discover -s tests` → OK.
- [ ] **Step 5 :** commit « Ajouter un plan de génération ciblé sur les critères rares ».

### Task 2 : Fusion de la v1

**Files:**
- Modify: `outils/fusion_annotations.py`
- Test: `tests/test_fusion_annotations.py`

**Interfaces:**
- Consumes: messages au format du plan, éventuellement avec `phenomene` et `phenomene_code`.
- Produces: `fusionner(messages, annotations, graine=2026, splits_imposes: dict[int, str] | None = None)` ; les champs `phenomene` et `phenomene_code` sont recopiés quand ils existent ; les ids présents dans `splits_imposes` gardent leur jeu, les autres sont répartis entre eux par `repartir`. `charger_splits(chemin_base_jsonl) -> dict[int, str]`. Ligne de commande : `python -m outils.fusion_annotations DOSSIER [--splits BASE.jsonl]`.

- [ ] **Step 1 : tests** :
  - `test_champs_ciblage_recopies` : un message avec `phenomene_code: "B5"` le garde dans la base ; un message sans ce champ ne le reçoit pas ;
  - `test_splits_imposes` : avec `splits_imposes={1: "test"}`, le message 1 est en `test`, quelle que soit la graine ;
  - `test_nouveaux_repartis_entre_eux` : avec 10 ids imposés et 20 nouveaux, la répartition des 20 nouveaux est celle de `repartir(nouveaux_ids, graine)`.
- [ ] **Step 2 :** tests en échec.
- [ ] **Step 3 : implémenter.**
- [ ] **Step 4 :** suite complète OK ; `python -m outils.fusion_annotations donnees/v0` réécrit un `base.jsonl` identique à celui du dépôt (`git diff --quiet donnees/v0`).
- [ ] **Step 5 :** commit.

### Task 3 : Mesures

**Files:**
- Create: `outils/mesures_base.py`
- Test: `tests/test_mesures_base.py`

**Interfaces:**
- Consumes: une base au format de `base.jsonl`.
- Produces: `kappa(paires: list[tuple[bool, bool]]) -> float` ; `taux_ciblage(base) -> dict[str, tuple[int, int]]` (code → réussis, total), un message ciblé est réussi si une de ses phrases porte `phenomene_code` dans le consensus, ou dans `indicateurs.consensus` ; `effectifs(base, source="consensus") -> Counter` (phrases par code) ; `accord_par_famille(base) -> dict[str, float]`. Ligne de commande : `python -m outils.mesures_base BASE.jsonl [--avant ANCIENNE.jsonl]`, qui affiche ciblage par code et total, kappa rouge, kappa par famille, effectifs, et avec `--avant` les effectifs et kappas de D1, F1, C1 dans les deux bases.

- [ ] **Step 1 : tests** sur une base de trois messages écrite dans le test : kappa de paires toutes concordantes et mixtes égal à 1,0 ; kappa d'un exemple connu (4 paires : (V,V), (V,F), (F,F), (F,F)) égal à 0,5 ; un message ciblé sans le code dans le consensus compte comme échec ; un message non ciblé est ignoré par `taux_ciblage`.
- [ ] **Step 2 à 4 :** échec, implémentation, suite OK.
- [ ] **Step 5 :** commit.

### Task 4 : Préparer `donnees/v1`

**Files:**
- Create: `donnees/v1/plan.json`, `donnees/v1/messages-001-100.json`, `-101-200`, `-201-300` (copies des messages v0), `.gitignore` (ligne `donnees/*/a-annoter-*.json`).
- Create: `outils/copie_annotateurs.py` avec `copie(messages) -> list[dict]` qui ne garde que `id, registre, relation, situation, phrases` ; ligne de commande `python -m outils.copie_annotateurs DOSSIER`, qui écrit `DOSSIER/a-annoter-<tranche>.json` pour chaque `messages-<tranche>.json` ; test `tests/test_copie_annotateurs.py` (`test_champs_caches`).

- [ ] **Step 1 :** test, implémentation, suite OK.
- [ ] **Step 2 :** `python -m outils.plan_generation --cible 2027 301 donnees/v1/plan.json` → « 300 emplacements ».
- [ ] **Step 3 :** copier les trois fichiers de messages de la v0 dans `donnees/v1/`.
- [ ] **Step 4 :** commit.

### Task 5 : Rédaction des messages 301 à 600

- [ ] **Step 1 :** trois agents Sonnet, en parallèle, chacun pour 100 emplacements du plan (301-400, 401-500, 501-600). Consigne : celle de la v0 (un message réaliste par emplacement ; une situation d'une phrase ; formulations variées ; niveaux de langue mêlés ; aucun propos haineux ni donnée personnelle réelle ; une phrase par élément de `phrases`), plus, pour les emplacements ciblés : « le message contient ce phénomène une fois, naturellement, au milieu d'un message réaliste ; le reste peut être sans problème ; n'emploie aucun terme technique ». Interdiction de lire `docs/`. Sortie : `donnees/v1/messages-<tranche>.json` avec les champs du plan, `situation` et `phrases`.
- [ ] **Step 2 :** contrôle : 300 messages, ids 301-600, champs complets, longueurs conformes à `longueur` à une phrase près.
- [ ] **Step 3 :** commit.

### Task 6 : Annotation des 600 messages

- [ ] **Step 1 :** `python -m outils.copie_annotateurs donnees/v1` produit les six copies.
- [ ] **Step 2 :** douze agents (Opus et Sonnet × six tranches), lancés par lots, chacun avec : le guide complet `docs/taxonomie.md`, le format d'annotation de la v0 (exemple : premier message de `donnees/v0/annotations-opus-001-100.json`), sa copie à annoter, la règle « une annotation par phrase, dans l'ordre, sans fusionner ni couper », et l'obligation de consigner ses hésitations dans `donnees/v1/hesitations-<modèle>-<tranche>.md`. Sortie : `donnees/v1/annotations-<modèle>-<tranche>.json`.
- [ ] **Step 3 :** contrôle : douze fichiers, nombre de phrases égal au message pour chaque id, codes valides.
- [ ] **Step 4 :** commit.

### Task 7 : Fusion, mesures et README

- [ ] **Step 1 :** `python -m outils.fusion_annotations donnees/v1 --splits donnees/v0/base.jsonl`.
- [ ] **Step 2 :** `python -m outils.mesures_base donnees/v1/base.jsonl --avant donnees/v0/base.jsonl`.
- [ ] **Step 3 :** rédiger `donnees/v1/README.md` sur le modèle de la v0 : fabrication, accord, ciblage par critère (en signalant ceux sous 50 % et la cause probable), avant/après sur D1, F1, C1, effectifs, coût ; regrouper les hésitations dans `donnees/v1/hesitations.md` ; ajouter la ligne v1 au tableau de `donnees/README.md` ; verdict par rapport aux seuils de la spec.
- [ ] **Step 4 :** suite de tests OK, commit.
