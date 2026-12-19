# Premier modèle léger : plan de réalisation

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal :** entraîner sur la base v1 un modèle sac de mots qui tourne dans le navigateur, mesurer ce qu'il vaut et l'effet de l'augmentation de données.

**Architecture :**
- Un prétraitement et une inférence de référence en Python standard, reproduits en JavaScript.
- Un entraînement scikit-learn qui exporte les poids dans un fichier JS statique.
- Une démo HTML hors connexion.

**Tech stack :** Python 3.14 (bibliothèque standard ; scikit-learn et numpy seulement pour l'entraînement, dans `.venv`), JavaScript ES2020 sans dépendance, Edge sans interface pour la parité.

**Spec :** `docs/superpowers/specs/2026-12-19-modele-leger-v1-design.md`

## Contraintes globales

- Tests : `.venv/Scripts/python -m unittest discover -s tests`. Les tests qui demandent scikit-learn ou Edge sont sautés si ceux-ci sont absents.
- Fichiers en UTF-8 avec fin de ligne LF : passer `newline="\n"` à l'écriture.
- Ne jamais lire les étiquettes du jeu `test` avant la tâche 6.
- N'augmenter que les phrases du jeu `entrainement`.
- Messages de commit en français, terminés par la ligne `Co-Authored-By` habituelle.

## Points de vigilance

1. **Parité Python/JS** sur les accents, les élisions, les capitales et les espaces insécables. Le jeu de parité contient ces cas.
2. **Un trait inconnu en inférence** doit être ignoré sans planter.
3. **Une phrase vide ou faite de ponctuation** doit donner un score de 0 sans erreur.
4. **H1** : l'augmentation ne doit jamais modifier la casse ni la ponctuation d'une phrase qui porte H1.
5. **Fuite du test** : le vocabulaire, les seuils et le choix de C ne voient pas le test.

---

### Tâche 1 : prétraitement et traits

**Files :** créer `entrainement/__init__.py`, `entrainement/pretraitement.py` et `tests/test_pretraitement.py`.

**Produit :** `PRETRAITEMENT_VERSION = 1`, `nettoyer(t) -> str`, `mots(t) -> list[str]` et `traits(t, registre) -> list[str]` (liste triée et sans doublon).

- [ ] Écrire les tests :
  - `mots("L’autre m'a dit : ÉCOUTE")` donne `["l'", "autre", "m'", "a", "dit", "ecoute"]` ;
  - l'espace insécable est normalisée ;
  - `traits` contient `m:autre`, `b:l'_autre`, un trait `c:` de trigramme et `r:proche` ;
  - `t:maj` pour un mot d'au moins 3 lettres tout en capitales ;
  - `t:!!` et `t:??` pour la ponctuation répétée, `t:?` pour une question, `t:guil` pour des guillemets ;
  - une chaîne vide donne `["r:<registre>"]`.
- [ ] Vérifier qu'ils échouent, implémenter, vérifier qu'ils passent, commiter.

### Tâche 2 : données et augmentation

**Files :** créer `entrainement/donnees.py`, `entrainement/augmentation.py`, `tests/test_donnees.py` et `tests/test_augmentation.py`.

**Produit :**
- `exemples(chemin_base) -> list[dict]` : un exemple par phrase, avec les clés `texte`, `registre`, `split`, `message`, `cible`, `criteres: dict[code, gravite]` et `atouts: dict`.
- `cibles(ex) -> set[str]` : `"rouge"` si un critère de A à F ou H est présent, `"fam:X"` pour chaque famille présente, ainsi que chaque code de critère ou d'atout.
- `augmenter(ex, rng, n) -> list[dict]` : n variantes, avec les mêmes étiquettes et `augmente=True`.

- [ ] Écrire les tests :
  - les étiquettes de `cibles` ;
  - G seul ne rend pas la phrase rouge ;
  - `augmenter` conserve les étiquettes et est déterministe pour une graine donnée ;
  - une phrase H1 garde exactement sa casse et sa ponctuation ;
  - `augmenter` refuse une phrase hors du jeu `entrainement` (ValueError).
- [ ] Vérifier qu'ils échouent, implémenter, vérifier qu'ils passent, commiter.

### Tâche 3 : inférence de référence (Python standard)

**Files :** créer `entrainement/inference.py` et `tests/test_inference.py`.

**Produit :**
- `charger_modele(chemin_js_ou_json) -> dict` ;
- `probabilites(modele, texte, registre) -> dict[tete, float]` ;
- `analyser(modele, texte, registre) -> dict`, qui renvoie :
  - `criteres` : `{code: gravite}`, pour les têtes au-dessus de leur seuil ;
  - `familles` : les familles au-dessus de leur seuil ;
  - `score` : `outils.score.score` appliqué aux critères (atouts inclus) ;
  - `teinte` ;
- `decouper(texte) -> list[str]` : découpage en phrases sur `.`, `!`, `?` et `…` suivis d'une espace et d'une majuscule, ou sur les retours à la ligne.

**Format du modèle :**

```json
{
  "version": "...",
  "pretraitement": 1,
  "traits": {"nom": 0},
  "tetes": {"nom": {"biais": 0.0, "poids": [[0, 0.0]], "seuil": 0.5}},
  "gravites": {"code": 2},
  "libelles": {"code": "..."}
}
```

Le fichier `.js` est `window.MOTMIROIR_MODELE = <json>;`.

- [ ] Écrire les tests sur un mini-modèle écrit dans le test :
  - un trait inconnu est ignoré ;
  - une phrase vide donne un score de 0 ;
  - un critère est détecté au-dessus de son seuil ;
  - la famille l'est sans critère ;
  - `decouper` sur trois phrases et un retour à la ligne.
- [ ] Vérifier qu'ils échouent, implémenter, vérifier qu'ils passent, commiter.

### Tâche 4 : entraînement, comparaison des lots A, B et C, export

**Files :** créer `entrainement/entrainer.py`, `entrainement/requirements.txt` et `tests/test_entrainer.py` (sauté sans scikit-learn).

**Produit :**
- `entrainer(train, val, lot, graine, C, min_df) -> modele dict` (format de la tâche 3) ;
- `evaluer(modele, exemples) -> dict`, avec :
  - le F1 de `rouge` ;
  - le F1 macro des familles ;
  - le F1 micro des critères ;
  - le taux de fausses alertes sur les phrases des messages `sans problème` ;
- CLI : `python -m entrainement.entrainer donnees/v1/base.jsonl --sortie app/modele-donnees.js --rapport entrainement/resultats.json`. Elle compare les lots A, B et C avec les graines 1, 2 et 3 sur la grille C ∈ {0,3 ; 1 ; 3}, sur la validation seulement. Elle choisit le meilleur couple lot et C selon la moyenne entre le F1 rouge et le F1 macro des familles, réentraîne avec la graine 1 et exporte.

- [ ] Écrire les tests sur 40 exemples synthétiques :
  - le modèle exporté se recharge avec `charger_modele` ;
  - `analyser` donne le même résultat que les probabilités internes de scikit-learn, à 1e-6 près ;
  - le jeu `test` n'est jamais passé à `entrainer` : un exemple test dans `train` lève ValueError.
- [ ] Vérifier qu'ils échouent, implémenter, vérifier qu'ils passent, lancer la CLI et commiter le modèle et les résultats.

### Tâche 5 : JavaScript, parité, démo

**Files :** créer `app/modele.js`, `app/index.html`, `app/parite.html`, `app/parite-attendu.js` (généré), `entrainement/parite.py` et `tests/test_parite_js.py`.

**Produit :**
- `app/modele.js` expose `MotMiroir.analyser(modele, texte, registre)`, `MotMiroir.decouper(texte)` et `MotMiroir.score(...)`, identiques à Python.
- `entrainement/parite.py` écrit environ 30 phrases fictives qui couvrent les points de vigilance 1 à 3, avec les résultats Python attendus.
- `parite.html` compare les résultats, puis écrit `PARITE OK n/n` ou la liste des écarts, et une latence moyenne en ms par phrase.
- `test_parite_js.py` lance `msedge --headless --dump-dom file:///…/parite.html` et cherche `PARITE OK`.
- La démo `index.html` comprend :
  - une zone de texte et un choix du registre ;
  - les phrases colorées selon la teinte ;
  - une liste des critères ou familles, avec leur libellé ;
  - aucun appel réseau, aucun stockage.

- [ ] Écrire `test_parite_js.py` et le voir échouer, implémenter, le voir passer. Regarder la démo dans le navigateur intégré, puis commiter.

### Tâche 6 : rapport

**Files :** créer `entrainement/README.md` et `entrainement/evaluer_test.py`.

- [ ] Évaluer une seule fois le modèle exporté sur le jeu `test`, avec la même fonction `evaluer`.
- [ ] Rédiger le rapport :
  - la comparaison des lots A, B et C (moyenne et écart sur les graines) ;
  - les résultats sur la validation, puis sur le test ;
  - les têtes entraînées et celles qui manquent d'exemples ;
  - les six cas fictifs de `tests/cas-fr.json` ;
  - le poids brut et compressé, la latence JS ;
  - ce qu'il manque comme données ;
  - les prochaines étapes, dont l'article Medium à intégrer.
- [ ] Mettre à jour `README.md` et `.gitignore` si besoin, lancer toute la suite de tests, commiter.
