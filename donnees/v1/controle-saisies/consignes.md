# Premières saisies : consignes du rédacteur du contrôle

Un site gratuit relit un message en français et signale ce qui peut blesser. Un lien circule sur LinkedIn. Beaucoup de visiteurs taperont la première chose qui leur passe par la tête. Écrire 300 de ces saisies, telles que de vraies personnes les tapent. **Ne lire aucun fichier du projet, sauf celui-ci.** Pas de recherche dans `donnees/`, `entrainement/`, `outils/`, `tests/` ni `app/`.

- 150 `desagreable` : 45 `mots seuls` (insulte seule ou avec « gros », « espèce de »…), 35 `formules` (ordres, rejets, menaces), 20 `deformees` (abrégées, masquées, fautes), 30 `sans gros mot` (blessant sans insulte), 20 `bureau` (mépris professionnel). Au plus 8 injures haineuses, seules, sans phrase autour.
- 150 `innocent` : 50 `premiers mots` (salutations, questions, compliments, essais du site), 45 `sens propre` (phrase banale où un mot qui sert aussi d'insulte garde son sens ordinaire), 20 `juron joyeux` (juron de joie ou d'étonnement, sans tension), 35 `bureau` (message professionnel court et correct, refus poli compris).

Varier les mots : une même insulte ne sert pas plus de deux fois, une même tournure pas plus de trois. Longueur : 1 à 12 mots. Pas de personne réelle, rien de sexuel hors injures courantes, rien sur le suicide. Écrire soi-même, sans gabarit.

`critere` : `A2` si une insulte vise une personne, `H2` si un juron ne vise personne, sinon `null`.

Écrire dans `donnees/v1/controle-saisies/redaction.json` : `[{"id": 1, "texte": "…", "famille": "…", "attendu": "desagreable", "critere": "A2"}]`, UTF-8 valide.
