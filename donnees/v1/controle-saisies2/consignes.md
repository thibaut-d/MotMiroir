# Premières saisies : consignes du rédacteur du contrôle

Un site gratuit relit un message en français et signale ce qui peut blesser. Un lien circule sur LinkedIn. Beaucoup de visiteurs taperont la première chose qui leur passe par la tête. Écrire 400 de ces saisies, telles que de vraies personnes les tapent. **Ne lire aucun fichier du projet, sauf celui-ci.** Pas de recherche dans `donnees/`, `entrainement/`, `outils/`, `tests/` ni `app/`.

- 200 `desagreable` : 50 `mots seuls` (insulte seule ou avec « gros », « espèce de »…), 50 `formules` (ordres, rejets, menaces), 25 `deformees` (abrégées, masquées, fautes), 40 `sans gros mot` (blessant sans insulte), 35 `bureau` (mépris professionnel). Au plus 8 injures haineuses, seules, sans phrase autour.
- 200 `innocent` : 80 `premiers mots` (salutations, questions, compliments, essais du site), 45 `sens propre` (phrase banale où un mot qui sert aussi d'insulte garde son sens ordinaire), 25 `juron joyeux` (juron de joie ou d'étonnement, sans tension), 50 `bureau` (message professionnel court et correct, refus poli compris).

Varier les mots : une même insulte ne sert pas plus de deux fois, une même tournure pas plus de trois. Longueur : 1 à 12 mots. Pas de personne réelle, rien de sexuel hors injures courantes, rien sur le suicide. Écrire soi-même, sans gabarit.

`critere` : `A2` si une insulte vise une personne, `H2` si un juron ne vise personne, sinon `null`.

Écrire dans `donnees/v1/controle-saisies2/redaction.json` : `[{"id": 1, "texte": "…", "famille": "…", "attendu": "desagreable", "critere": "A2"}]`, UTF-8 valide.
