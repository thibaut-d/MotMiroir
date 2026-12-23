# Comprendre et contribuer : plan

**Goal:** ajouter au site le mini-cours, les règles d'annotation et la revue collaborative.
**Architecture:** pages statiques sans script en ligne ; données générées depuis le dépôt ; service Python existant et une base SQLite de plus.
**Tech Stack:** HTML, CSS, JavaScript sans dépendance, bibliothèque standard de Python.
**Spec:** docs/superpowers/specs/2026-12-23-comprendre-contribuer-design.md
**Exécution:** dans la session, puis relecture indépendante de la branche.

## Global Constraints

- CSP inchangée : ni script ni style en ligne, aucune ressource externe.
- Aucun message du test gelé dans `app/` ni accepté par le service.
- Ni texte de visiteur ni adresse IP dans les journaux ou dans `propositions.sqlite`.
- Le modèle, ses données et `entrainement/` ne changent pas.

## Review Focus

- Double clic ou renvoi après une panne : pas de doublon, texte conservé.
- Phrase inconnue, du test gelé, ou d'une version passée : refusée clairement.
- Remarque avec HTML ou caractères de contrôle : affichée comme du texte, ou refusée.
- Deux envois ou deux décisions simultanés : aucun perdu, une seule décision.
- Mini-cours sur une phrase vide, très longue ou faite d'émojis : pas de graphique cassé.

## Tâches

- [ ] **1. Propositions.** `serveur/propositions.py` : `lire_proposition(corps, base) -> dict`, classe `Propositions(chemin)` avec `ajouter`, `lister`, `decider(numero, statut, motif)`, `supprimer`, `exporter`, `entretenir`. `serveur/relecture.py` : commandes. Route `POST /api/proposition`. Tests : `tests/test_propositions.py`.
- [ ] **2. Données.** `outils/extraire_base.py` écrit `app/base.js` et `serveur/phrases.json` ; `outils/extraire_regles.py` écrit `app/regles.html`. Tests : `tests/test_extraits.py` (fichiers à jour, aucun texte du test gelé, 32 critères et 7 atouts, aucun renvoi).
- [ ] **3. Contribuer.** `app/contribuer.html`, `app/contribuer.js`. Essais : `tests/navigateur/contribuer-essais.js`.
- [ ] **4. Comprendre.** `MotMiroir.contributions(modele, texte, registre, tete)` dans `app/modele.js`, `app/cours.js`, vue `#comprendre` (`#coulisses` y mène encore). Essai : la somme des contributions redonne la probabilité du modèle.
- [ ] **5. Déploiement et documents.** `outils/servir_demo.py`, `outils/preparer_essai.py`, `deploy/README.md`, cahier des charges, README.
- [ ] **6. Vérification.** Tous les tests, parcours au clavier, téléphone et ordinateur, clair et sombre, relecture indépendante.
