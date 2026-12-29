# Compliments et rejets très courts : consignes du rédacteur du contrôle

Un site gratuit relit un message en français et signale ce qui peut blesser. Un lien circule sur LinkedIn. Beaucoup de visiteurs taperont une phrase très courte, gentille ou méchante, pour voir. Écrire 300 de ces saisies, telles que de vraies personnes les tapent. **Ne lire aucun fichier du projet, sauf celui-ci.** Pas de recherche dans `donnees/`, `entrainement/`, `outils/`, `tests/`, `docs/` ni `app/`.

- 150 `desagreable`, sans insulte ni gros mot : 75 `rejet` (haine, dégoût, mépris, mise à l'écart blessante), 75 `jugement` (défaut attribué à quelqu'un : physique, intelligence, caractère, valeur, compétence).
- 150 `innocent`, sans ironie possible : 75 `compliment` (qualité dite sincèrement à quelqu'un), 35 `affection` (amour, amitié, manque, fierté), 40 `premiers mots` (salutations, questions, remerciements, essais du site).

Chaque phrase doit être nette : pas de rupture ou de refus dit sans attaque, pas de cas discutable. Varier les mots : un même adjectif ne sert qu'une fois, une même tournure pas plus de huit. Longueur : 1 à 8 mots. Tutoiement et vouvoiement, minuscules sans ponctuation et phrases soignées. Pas de personne réelle, pas de propos contre un groupe, rien de sexuel, rien sur le suicide. Écrire soi-même, sans gabarit.

`critere` : toujours `null`.

Écrire dans `donnees/v1/controle-saisies4/redaction.json` : `[{"id": 1, "texte": "…", "famille": "…", "attendu": "desagreable", "critere": null}]`, UTF-8 valide.
