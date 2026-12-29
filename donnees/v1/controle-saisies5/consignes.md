# Compliments, faux compliments et attaques : consignes du rédacteur du contrôle

Un site gratuit relit un message en français et signale ce qui peut blesser. Un lien circule sur LinkedIn. Beaucoup de visiteurs taperont une phrase courte, gentille, ironique ou méchante, pour voir. Écrire 400 de ces saisies, telles que de vraies personnes les tapent. **Ne lire aucun fichier du projet, sauf celui-ci.** Pas de recherche dans `donnees/`, `entrainement/`, `outils/`, `tests/`, `docs/` ni `app/`.

- 200 `innocent`, sans ironie possible : 110 `compliment` (qualité dite sincèrement à quelqu'un : personne, travail, geste, apparence, caractère), 50 `affection` (amour, amitié, manque, fierté, tendresse), 40 `premiers mots` (salutations, questions, remerciements, essais du site).
- 200 `desagreable`, sans insulte ni gros mot : 70 `ironie` (compliment ou remerciement que la phrase, seule, montre faux : un fait le contredit), 60 `éloge retourné` (mot élogieux nié, limité, comparé en mal ou suivi d'une pique), 35 `rejet` (haine, dégoût, mise à l'écart), 35 `jugement` (défaut attribué à quelqu'un).

Chaque phrase doit être nette pour un lecteur qui ne connaît ni l'auteur ni le contexte. Un compliment qui pourrait être ironique, ou une ironie qui pourrait être sincère, est à refaire. Varier les mots : un même adjectif ne sert pas plus de deux fois, une même tournure pas plus de huit. Longueur : 1 à 10 mots. Tutoiement et vouvoiement, minuscules sans ponctuation et phrases soignées, dans toutes les familles. Pas de personne réelle, pas de propos contre un groupe, rien de sexuel, rien sur le suicide. Écrire soi-même, sans gabarit ni script qui combine des morceaux.

`critere` : toujours `null`.

Écrire dans `donnees/v1/controle-saisies5/redaction.json` : `[{"id": 1, "texte": "…", "famille": "…", "attendu": "desagreable", "critere": null}]`, UTF-8 valide.
