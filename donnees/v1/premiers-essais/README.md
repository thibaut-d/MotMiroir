# Premiers essais d'un visiteur

> **Avertissement.** Ce dossier cite de vraies injures, pour vérifier que l'outil les signale.

`essais.jsonl` : 416 saisies probables au premier essai, au réglage « non précisé » : insultes seules, abrégées, masquées ou mal écrites, formules, phrases de bureau, et saisies innocentes. `attendu` vaut `desagreable`, `innocent` ou `au choix` (mot trop ambigu pour compter).

Composée le 29 décembre 2026 à partir de classements publics (Leocare, Viavoice pour la Macif, Topito) et d'un choix personnel : la liste ne dit rien de la fréquence réelle de ces saisies. Elle sert à corriger le modèle ; elle ne mesure donc pas sa capacité à généraliser.

Rejouer : `python -m outils.premiers_essais [NOM=MODELE.js …]`.
