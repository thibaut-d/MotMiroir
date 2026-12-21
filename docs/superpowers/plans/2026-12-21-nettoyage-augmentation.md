# Nettoyage v2 et augmentation : plan de réalisation

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal :** remplacer le nettoyage du modèle léger par une version 2 identique en Python et en JS, puis mesurer par validation croisée ce qu'apportent ce nettoyage, l'augmentation par règles et les 696 variantes LLM.

**Architecture :** le prétraitement v1 est figé à part pour servir de référence. Une fonction d'ajustement commune reçoit les phrases d'origine, les phrases d'entraînement augmentées et le prétraitement à utiliser. La validation croisée l'appelle sur les mêmes plis pour chaque variante, puis un module de statistiques décide.

**Tech stack :** Python 3.14 dans `.venv` (bibliothèque standard ; scikit-learn, numpy et scipy pour l'entraînement et les statistiques seulement), JavaScript ES2020 sans dépendance, Edge sans interface pour la parité.

**Spec :** `docs/superpowers/specs/2026-12-21-nettoyage-augmentation-design.md`. Sa section « Ce que les pilotes ont changé » l'emporte sur le reste.

## Contraintes globales

- Branche `nettoyage-augmentation`. Commits en français, avec la ligne `Co-Authored-By` en vigueur dans la session. Pas de push.
- Tests : `.venv/Scripts/python -m unittest discover -s tests`. Le Python du système n'a pas scikit-learn et saute les tests d'entraînement : ne pas s'en servir pour valider.
- Fichiers écrits en UTF-8 avec `newline="\n"`.
- Le test gelé n'est lu qu'à la tâche 7, une seule fois, quand le modèle est figé.
- Une variante ne sert à l'entraînement d'un pli que si son message d'origine est dans l'entraînement de ce pli.
- Prétraitement, augmentation et inférence : bibliothèque standard seulement.
- Réglages identiques pour toutes les variantes : C = 0,3, fréquence minimale de 2, seuils à 0,5.
- Modèle et lexiques réunis : moins de 1 Mo compressé.
- Ne pas retirer les mots vides, ne pas raciniser, ne pas corriger l'orthographe à l'inférence.
- **Hors plan** : les paires minimales, tant qu'un second avis manque ; les critères C4, E2 et E3 des variantes LLM (`ecartee_pour`).

## Review Focus

1. **Adresse ou heure confondue avec une émoticône** : « https://site.fr » ne doit pas donner `:/`, ni « 10:30 » autre chose que `<heure>` (tâche 3).
2. **Chiffres romains et sigles** : « Louis XIII » et « le chapitre III » ne sont pas réduits à « XI » ou « I » (tâche 3).
3. **Prénom qui est aussi un mot courant** : « une rose », « la pierre » restent des mots (tâche 3).
4. **Émoji composé** (teinte de peau, « ❤️ » avec sélecteur de variante, famille avec ZWJ) : un jeton, sans plantage, identique en JS (tâche 4).
5. **Pli sans exemple d'un critère rare** : la moyenne ignore ce critère au lieu de compter un F1 de 0 (tâche 2).

## Fichiers

| Fichier | Rôle |
|---|---|
| `entrainement/pretraitement_v1.py` (nouveau) | copie figée du prétraitement v1, pour la référence R0 |
| `entrainement/pretraitement.py` | prétraitement v2 |
| `entrainement/lexiques.json`, `entrainement/lexiques.py` (nouveaux) | émojis, émoticônes, argot, prénoms ; génération de `app/lexiques.js` |
| `entrainement/synonymes.json` (nouveau) | synonymes neutres et mots protégés |
| `entrainement/donnees.py` | position des phrases et lecture des variantes LLM |
| `entrainement/entrainer.py` | `ajuster`, extraite de `entrainer` |
| `entrainement/validation_croisee.py` (nouveau) | plis, variantes comparées, mesures par pli |
| `entrainement/decision.py` (nouveau) | intervalle corrigé et règles de décision |
| `entrainement/finaliser.py` (nouveau) | modèle final sur 540 messages |
| `app/modele.js`, `app/lexiques.js`, `app/index.html`, `app/parite.html` | reproduction en JS |

---

### Tâche 1 : figer la v1 et extraire l'ajustement

**Files :** créer `entrainement/pretraitement_v1.py` ; modifier `entrainement/donnees.py`, `entrainement/entrainer.py`, `entrainement/inference.py` ; tests dans `tests/test_donnees.py` et `tests/test_entrainer.py`.

**Produit :**
- `pretraitement_v1.traits(texte, registre) -> list[str]`, copie exacte de la version actuelle.
- `donnees.exemples` ajoute la clé `index` (rang de la phrase dans son message).
- `donnees.variantes_llm(chemin) -> dict[tuple[int, int], list[dict]]`, indexé par `(message, index)`. Chaque élément a la forme d'un exemple, avec `augmente=True` et sans clé `split`. Les lignes qui ont un `rejets` ou un `ecartee_pour` non vide sont ignorées.
- `entrainer.ajuster(originaux, donnees, val, C, min_df, graine, traits_de=traits, seuil_fixe=None) -> tuple[dict, dict]`. Elle rend le même couple que `entrainer`. `seuil_fixe=0.5` remplace le réglage des seuils sur `val`.
- `inference.probabilites`, `inference.analyser` et `entrainer.evaluer` acceptent `traits_de=traits`.

**Règles de `ajuster` :**
- Les têtes sont choisies sur `originaux` (au moins `MIN_POSITIFS`), les gravités aussi.
- La fréquence d'un trait est le nombre de phrases sources `(message, index)` où il apparaît, dans la phrase d'origine ou dans une de ses variantes. Un mot nouveau entre donc au vocabulaire s'il vient d'au moins deux sources, et recopier une phrase ne gonfle rien. Sans variante, le vocabulaire est celui d'aujourd'hui.

- [ ] **Étape 1 : écrire les tests**

```python
def test_variantes_llm_sans_ecartees(self):          # test_donnees.py
    v = variantes_llm("donnees/v1/augmentation/positifs/positifs.jsonl")
    toutes = [x for l in v.values() for x in l]
    self.assertEqual(len(toutes), 696)
    self.assertFalse({"C4", "E2", "E3"} & {c for x in toutes for c in x["criteres"]})
    self.assertTrue(all((x["message"], x["index"]) == cle for cle, l in v.items() for x in l))

def test_vocabulaire_compte_les_sources(self):       # test_entrainer.py
    # « zut » : deux variantes d'une même source ; « flute » : variantes de deux sources.
    modele, _ = ajuster(self.train, donnees, self.val, C=1.0, min_df=2, graine=1, seuil_fixe=0.5)
    self.assertNotIn("m:zut", modele["traits"])
    self.assertIn("m:flute", modele["traits"])
    self.assertEqual({t["seuil"] for t in modele["tetes"].values()}, {0.5})

def test_tetes_choisies_sur_les_originaux(self):
    # 4 originaux et 12 variantes portent C5 : pas de tête C5.
    self.assertNotIn("C5", modele["tetes"])
```

  Dans `_synthetiques`, ajouter `"index": 0`.
- [ ] **Étape 2 :** lancer les tests, constater l'échec.
- [ ] **Étape 3 :** implémenter. `entrainer` garde sa signature et appelle `ajuster` avec `_lot(...)`.
- [ ] **Étape 4 :** lancer toute la suite. Attendu : OK, aucun test d'entraînement sauté.
- [ ] **Étape 5 : non-régression.** Réentraîner le lot A avec C = 0,3, graine 1, élaguer à 0,01 et comparer au modèle exporté : `traits`, `tetes` et `gravites` identiques à ceux de `app/modele-donnees.js`. Ne pas écraser ce fichier. Un écart signifie que l'extraction a changé le calcul : le corriger avant de continuer.
- [ ] **Étape 6 :** commiter « Figer le prétraitement v1 et extraire l'ajustement du modèle ».

### Tâche 2 : validation croisée et décision

**Files :** créer `entrainement/validation_croisee.py`, `entrainement/decision.py`, `tests/test_validation_croisee.py` et `tests/test_decision.py`.

**Consomme :** `ajuster`, `evaluer`, `variantes_llm`.

**Produit :**
- `plis(messages: list[int], k=5, repetitions=5, graine=2029) -> list[tuple[set, set]]` : 25 couples (entraînement, évaluation).
- `donnees_du_pli(exs, apprentissage: set, variante: str, llm: dict, graine: int) -> tuple[list, list, list]` : originaux, données augmentées, évaluation. Les clés `split` y sont réécrites en `entrainement` et `validation`. Un exemple dont le `split` d'origine est `test` lève `ValueError`.
- `VARIANTES = ("R0", "N", "N+regles", "N+llm", "N+tout")`. `R0` emploie `pretraitement_v1.traits`, les autres `pretraitement.traits`. `N+tout` réunit les règles et le LLM.
- `mesurer(...) -> dict` par pli : `objectif`, `rares_f1`, `fausses_alertes`, `rouge_f1`, `familles_f1_macro` et `tetes`.
- `intervalle(ecarts: list[float], ratio=0.25, niveau=0.90) -> tuple[float, float, float]` : moyenne, borne basse, borne haute, avec la correction de Nadeau et Bengio.
- `decider(mesures: dict[str, list[dict]]) -> dict`.

**Calculs :**
- `rares_f1` est la moyenne des F1 des 15 critères rares conservés (`RARES` moins `ECARTES`, de `outils.augmentation_llm`), limitée à ceux qui ont une tête et au moins un positif dans l'évaluation du pli.
- `intervalle` : `moyenne ± t(J−1) × sqrt((1/J + ratio) × variance)`, avec J le nombre d'écarts et la variance à J−1 degrés.
- `decider` :
  - `N` est gardé si la borne basse de l'écart d'`objectif` avec `R0` dépasse −0,01 ;
  - `N+regles` est gardé si la borne basse de l'écart d'`objectif` avec `N` dépasse 0 ;
  - `N+llm` est gardé si la borne basse de l'écart de `rares_f1` avec `N` dépasse 0 ;
  - pour les deux, l'écart moyen d'`objectif` avec `N` ne doit pas descendre sous −0,01 ;
  - `retenu` vaut `N+tout` si les deux sont gardés et que `N+tout` respecte ce même garde-fou ; sinon celui des deux qui est gardé (le LLM en cas d'échec du garde-fou de `N+tout`) ; sinon `N` ;
  - si `N` est rejeté, `retenu` vaut `None` : les augmentations sont à remesurer sur la v1.

- [ ] **Étape 1 : écrire les tests**

```python
def test_plis_par_message(self):
    P = plis(list(range(540)))
    self.assertEqual(len(P), 25)
    for a, e in P:
        self.assertFalse(a & e); self.assertEqual(a | e, set(range(540))); self.assertEqual(len(e), 108)
    self.assertEqual(P, plis(list(range(540))))

def test_aucune_variante_d_un_message_evalue(self):
    for v in VARIANTES:
        _, donnees, evaluation = donnees_du_pli(self.exs, {1, 2}, v, self.llm, 1)
        self.assertLessEqual({d["message"] for d in donnees}, {1, 2})
        self.assertFalse(any(e.get("augmente") for e in evaluation))

def test_test_gele_refuse(self):          # un exemple split="test" -> ValueError
def test_rare_absent_du_pli_ignore(self): # B5 sans positif : rares_f1 = moyenne des autres

def test_intervalle_corrige(self):
    m, bas, haut = intervalle([0.01, 0.03] * 12 + [0.02])
    self.assertAlmostEqual(m, 0.02)
    self.assertAlmostEqual(haut - m, 1.7109 * (0.29 * 0.0001) ** 0.5, places=5)

def test_decisions(self):
    # un cas par issue : N rejeté ; N seul ; LLM gardé ; LLM refusé par le garde-fou ;
    # les deux gardés avec N+tout ; les deux gardés mais N+tout sous le garde-fou -> N+llm
```

- [ ] **Étape 2 :** constater l'échec, implémenter, vérifier que la suite passe.
- [ ] **Étape 3 : ligne de commande** `python -m entrainement.validation_croisee donnees/v1/base.jsonl donnees/v1/augmentation/positifs/positifs.jsonl SORTIE.json [--variantes R0,N] [--processus 4]`. Une tâche par couple (variante, pli), dans un `ProcessPoolExecutor`. Le JSON contient toutes les mesures par pli, les réglages et la durée. Une relance reprend les couples déjà mesurés.
- [ ] **Étape 4 :** lancer `R0` seul vers `entrainement/validation-croisee.json`, en arrière-plan. Noter la durée d'un pli. Attendu : un `rouge_f1` moyen dans l'ordre de grandeur connu (0,70 à 0,75). Loin de là, chercher l'erreur avant d'aller plus loin.
- [ ] **Étape 5 :** commiter « Mesurer par validation croisée répétée et découpée par message ».

### Tâche 3 : prétraitement v2 en Python

**Files :** créer `entrainement/lexiques.json` et `entrainement/lexiques.py` ; modifier `entrainement/pretraitement.py` ; tests dans `tests/test_pretraitement.py` et `tests/test_lexiques.py`.

**Produit :**
- `PRETRAITEMENT_VERSION = 2`. `nettoyer` ne change pas, et les traits `t:` sont toujours calculés sur son résultat.
- `mots(texte) -> list[str]` : les mots, avec les jetons `<prenom>`, `<nombre>`, `<heure>`, `<date>` et `<somme>`.
- `emojis(texte) -> list[str]` : les classes `e:…`.
- `traits` : `m:` et `b:` sur `mots`, `c:` sur les mots qui ne sont pas des jetons, et les classes d'émojis telles quelles. Les émojis n'entrent pas dans les bigrammes.
- `lexiques.json` : `{"emojis": {caractère: classe}, "emoticones": {forme: classe}, "argot": {forme: [mots]}, "rires": [formes], "prenoms": [formes sans accents, en minuscules]}`.
- `python -m entrainement.lexiques` écrit `app/lexiques.js` (`window.MOTMIROIR_LEXIQUES = …;`).

**Algorithme de `mots` et `emojis`, à reproduire tel quel en JS :**
1. `nettoyer`.
2. Étirements : une suite d'au moins trois lettres identiques devient une seule lettre. Minuscules : la classe d'`ETIRE`. Capitales : `[ABD-HJ-LN-UYZ]`, sans les lettres des chiffres romains ni le W.
3. `_plier` (minuscules, accents et sélecteurs de variante retirés).
4. Balayage de gauche à droite avec une seule expression, dans cet ordre :
   - date : `12/03`, `12/03/2026`, `3 mars`, `1er mars 2026` ;
   - heure : `17 h`, `17h30`, `10:30`, `8 heures` ;
   - somme : un nombre suivi de `€`, `euro`, `euros` ou `eur` ;
   - émoticône, la plus longue d'abord. `:/` n'est pas suivi de `/`, et les formes à lettres (`xd`) sont isolées ;
   - émoji : un caractère du lexique, sinon `e:autre` pour `U+1F300–1FAFF` et `U+2600–27BF`. Les teintes de peau `U+1F3FB–1F3FF` et le ZWJ sont ignorés ;
   - nombre : `12`, `1 000`, `3,5`, sans lettre ni chiffre collé ;
   - mot : `[a-z0-9]+'?`.
5. Pour chaque mot : rire → `e:rire` ; argot → ses mots standard ; prénom → `<prenom>`.

- [ ] **Étape 1 : prénoms.** La spec prévoit le fichier des prénoms de l'INSEE (Licence Ouverte). **Demander l'accord du porteur avant de le télécharger**, en donnant le nom, la source et la taille affichée sur la page. En garder les 1 000 prénoms les plus donnés depuis 1940, sans ceux qui sont aussi des mots courants (Rose, Pierre, Claire, Marine, Victoire, Olive, Aimé, Constant, Prudence, Fleur…). Le fichier brut reste hors du dépôt, et la source est citée dans `entrainement/README.md`. En cas de refus, écrire une liste d'environ 300 prénoms, en partant de `PRENOMS` d'`augmentation.py`.
- [ ] **Étape 2 : écrire les tests**

```python
CAS = {
    "Nooon, trèèès bien": ["non", "tres", "bien"],
    "NOOOON": ["non"],
    "Louis XIII, chapitre III": ["<prenom>", "xiii", "chapitre", "iii"],
    "Tu es tjrs en retard, jms à l'heure": ["tu", "es", "toujours", "en", "retard", "jamais", "a", "l'", "heure"],
    "stp": ["s'", "il", "te", "plait"],
    "Karim arrive à 17h30": ["<prenom>", "arrive", "a", "<heure>"],
    "à 17 h, 8 heures ou 10:30": ["a", "<heure>", "<heure>", "ou", "<heure>"],
    "3 heureux": ["<nombre>", "heureux"],
    "le 3 mars ou le 12/03": ["le", "<date>", "ou", "le", "<date>"],
    "20 € et 1 000 euros": ["<somme>", "et", "<somme>"],
    "une rose sur la pierre": ["une", "rose", "sur", "la", "pierre"],
    "c bien": ["c", "bien"],
    "https://site.fr": ["https", "site", "fr"],
    "L’autre m'a dit : ÉCOUTE": ["l'", "autre", "m'", "a", "dit", "ecoute"],
}
EMOJIS = {"Super 😡": ["e:colere"], "ok :-)": ["e:sourire"], ":'(": ["e:tristesse"], "mdr": ["e:rire"],
          "xD": ["e:rire"], "🙄": ["e:agacement"], "❤️": ["e:affection"], "👍🏽": ["e:autre"], "https://site.fr": []}

def test_jeton_sans_trigramme(self):
    t = traits("Karim, nooon 😡", "proche")
    for x in ("m:<prenom>", "b:<prenom>_non", "t:etire", "e:colere"): self.assertIn(x, t)
    self.assertFalse([x for x in t if x.startswith("c:<pr")])

def test_lexiques_js_a_jour(self): # app/lexiques.js est identique à ce que génère entrainement.lexiques
def test_lexiques_coherents(self): # classes parmi les 7 de la spec ; aucun prénom dans argot ni parmi les exclus
```

- [ ] **Étape 3 :** constater l'échec, écrire les lexiques et le code. L'argot couvre au moins les formes citées par la spec (tjrs, tjs, jms, pk, pq, bcp, stp, svp, tkt, jsp, slt, dsl, cad, qqn, qqch, rdv), les rires mdr, ptdr et lol.
- [ ] **Étape 4 :** toute la suite passe, sauf `test_parite_js`, attendu en échec jusqu'à la tâche 4. Regarder les effets sur la base : nombre de phrases d'entraînement et de validation touchées par chaque règle, et 10 exemples de `<prenom>`. Corriger les prénoms qui remplacent un mot courant.
- [ ] **Étape 5 :** ne pas commiter avant la tâche 4 : les deux langages changent ensemble.

### Tâche 4 : prétraitement v2 en JavaScript

**Files :** modifier `app/modele.js`, `app/index.html`, `app/parite.html`, `entrainement/parite.py`, `tests/test_parite_js.py` ; générer `app/lexiques.js`.

**Consomme :** l'algorithme et les lexiques de la tâche 3. **Produit :** `MotMiroir.mots`, `MotMiroir.emojis`, `MotMiroir.traits` et `PRETRAITEMENT_VERSION = 2`, avec les mêmes sorties qu'en Python.

- [ ] **Étape 1 :** ajouter à `PHRASES` de `parite.py` toutes les clés de `CAS` et d'`EMOJIS`, ainsi que « 👨‍👩‍👧 dimanche », « Rose arrive à 3 h », « ALLEEEZ !!! » et « Rdv le 1er mars 2026 à 9 h, 15,50 € ». Copier `lexiques.js` dans `lancer_parite`.
- [ ] **Étape 2 :** vérifier que `test_parite_js` échoue, puis reproduire l'algorithme. `lexiques.js` est chargé avant `modele.js` dans les deux pages. Respecter la politique de sécurité d'`index.html`.
- [ ] **Étape 3 :** ajouter un test : la page de parité affiche `PARITE ECHEC` si `PRETRAITEMENT_VERSION` diffère entre JS et Python (écrire la version Python dans `parite-attendu.js`).
- [ ] **Étape 4 :** `.venv/Scripts/python -m unittest discover -s tests`. Attendu : OK, parité complète. Régénérer `app/parite-attendu.js`.
- [ ] **Étape 5 :** commiter « Passer le nettoyage en version 2, en Python et en JavaScript ». Le modèle exporté date encore de la v1 jusqu'à la tâche 7 : le dire dans le message.

### Tâche 5 : augmentation par règles

**Files :** créer `entrainement/synonymes.json` ; modifier `entrainement/augmentation.py` et `tests/test_augmentation.py` ; brancher dans `validation_croisee.donnees_du_pli`.

**Produit :**
- `synonymes.json` : `{"synonymes": {forme: [formes]}, "proteges": [mots ou suites de mots]}`, environ 200 entrées. Chaque synonyme a la même forme grammaticale que le mot (genre, nombre, temps, élision), pour remplacer sans accorder. Aucune entrée n'est protégée ni évaluative.
- `augmenter(ex, rng, n)` garde sa signature. Opérations : `synonymes`, `suppression`, `faute`. Le changement de prénom disparaît, ainsi que `PRENOMS`.
- `variantes_regles(originaux, sources_rares: set, rng) -> list[dict]` : une variante par phrase, plus trois pour chaque phrase de `sources_rares`. Ces sources sont les clés de `variantes_llm`, pour égaliser le volume sur les critères rares.

- [ ] **Étape 1 : écrire les tests**

```python
def test_mots_proteges_intacts(self):
    ex = _ex("Tu es toujours en retard, je me sens ignoré et tu le fais exprès.", {"B3": 2, "B5": 1})
    for g in range(50):
        for v in augmenter(ex, random.Random(g), 3):
            for x in ("Tu es", "toujours", "me sens", "exprès"): self.assertIn(x, v["texte"])

def test_synonyme_ajoute_un_mot(self):     # « réunion » : au moins une variante sur 50 contient un de ses synonymes
def test_synonymes_non_proteges(self):     # aucune clé ni valeur de synonymes dans proteges
def test_volume(self):                     # 10 phrases dont 2 rares -> 10 + 2 × 3 = 16 variantes
```

  Garder les tests H1, déterminisme, étirement et refus hors entraînement. Adapter ceux qui supposent un prénom.
- [ ] **Étape 2 :** constater l'échec, écrire le dictionnaire et le code, vérifier que la suite passe.
- [ ] **Étape 3 :** relire 30 variantes tirées au hasard sur l'entraînement. Retirer les synonymes qui donnent une phrase fausse.
- [ ] **Étape 4 :** commiter « Augmenter par synonymes en protégeant les indices des critères ».

### Tâche 6 : comparer et décider

**Files :** `entrainement/validation-croisee.json` ; rapport dans `entrainement/README.md`.

- [ ] **Étape 1 :** lancer les cinq variantes en arrière-plan. À raison d'environ 25 s par ajustement (15 min pour 36 lors du premier modèle), compter de l'ordre d'une heure de calcul sur un seul processus, davantage pour les lots augmentés.
- [ ] **Étape 2 :** contrôler que chaque variante a 25 mesures, sur les mêmes plis, avec les mêmes têtes pour un pli donné.
- [ ] **Étape 3 :** appliquer `decider`. Ne changer ni règle ni réglage après avoir vu les résultats.
- [ ] **Étape 4 :** écrire le rapport :
  - un tableau des écarts avec leur intervalle à 90 % ;
  - la décision pour chaque élément et sa raison ;
  - le F1 de chaque critère rare, à titre indicatif ;
  - les limites : étiquettes héritées bruitées (critère visé 65/84, ensemble exact 43/84), un seul annotateur, messages fictifs.
- [ ] **Étape 5 :** si `N` est rejeté, s'arrêter et présenter le résultat au porteur. Sinon, commiter « Comparer nettoyage et augmentations par validation croisée ».

### Tâche 7 : modèle final et mesure unique

**Files :** créer `entrainement/finaliser.py` et `tests/test_finaliser.py` ; régénérer `app/modele-donnees.js`, `app/parite-attendu.js` et `entrainement/resultats-test.json` ; mettre à jour `entrainement/README.md`, `README.md` et `donnees/v1/README.md`.

**Produit :** `python -m entrainement.finaliser BASE POSITIFS VALIDATION_CROISEE.json SORTIE.js` : lit la variante retenue, entraîne sur les 540 messages avec les réglages communs, élague à 0,01 et exporte.

- [ ] **Étape 1 :** tests sur données synthétiques : une phrase `test` n'entre jamais dans l'entraînement ; le modèle exporté porte `pretraitement: 2` et le nom de la variante dans `version` ; une variante retenue absente (`None`) lève une erreur claire.
- [ ] **Étape 2 :** implémenter, finaliser, régénérer la parité, lancer toute la suite. Vérifier la taille : `modele-donnees.js` et `lexiques.js` compressés pèsent moins de 1 Mo réunis.
- [ ] **Étape 3 :** ouvrir la démo dans le navigateur intégré, vérifier qu'une phrase avec prénom, émoji et argot s'analyse sans erreur de console.
- [ ] **Étape 4 :** commiter le modèle figé, **puis** lancer `evaluer_test` une seule fois. Aucun réglage ensuite.
- [ ] **Étape 5 :** compléter le rapport. Comparer au modèle v1 sur le test (F1 rouge 0,704, familles 0,40, critères 0,38, fausses alertes 28 %) en rappelant que les seuils diffèrent : réglés sur la validation en v1, fixés à 0,5 ici. Mettre à jour les « Prochaines étapes » : article intégré, paires en attente d'un second avis, réglage des seuils et fausses alertes ensuite.
- [ ] **Étape 6 :** commiter « Livrer le modèle léger v2 et sa mesure sur le test gelé ».
