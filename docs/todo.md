# À faire

[Consignes](../AGENTS.md) · [Architecture](architecture.md) · [Évaluer un modèle](../.agents/skills/evaluer-modele/SKILL.md)

**Reprendre un lot.** Repérer la première case ouverte du lot demandé, puis retrouver la décision et la version de référence. Les idées et les opérations soumises à accord restent dans leurs rubriques. Pour chaque nouvel essai, noter le défaut visé, le contrôle encore inédit et le critère de décision. À la clôture, garder le verdict daté et sa preuve avec la version, puis retirer le doublon éventuel des travaux ouverts.

Mis à jour le 31 décembre 2026. En ligne sur pesemots.seedwy.com : relecture à deux vitesses (modèle rapide **s7**, version 11, 1,64 Mo, puis modèle de langue français, CamemBERT v2 à 8 couches, environ 64 Mo) et page Préférences, mises en ligne le 31 décembre 2026 (version précédente gardée sur le serveur). `main` est à jour sur GitHub.

## Fait dans la version 8, et prochain lot

Règle et résultats : `docs/superpowers/specs/2026-12-24-indices-design.md` et `2026-12-26-familier-design.md`.

- [x] Classer les paires et les triples par utilité : 10 000 paires et 5 000 triples suffisent, tout garder n'apporte que 0,28 point.
- [x] Étudier les morceaux de 3 lettres : ils nuisent. La recherche du radical par règles les remplace, sans dictionnaire.
- [x] Lever la limite de 1,5 Mo (décision du porteur, 26 décembre).
- [x] Ajouter 1 476 phrases de français parlé : menaces, ultimatums, exigences, insultes, cris, et leurs voisines anodines.
- [x] Premier essai : meilleur sur la base de test, mais recul en français parlé (300 problèmes nommés contre 315 sur 512). Refusé.
- [x] Calibrer automatiquement le seuil d'affichage des raisons, comme celui de la couleur.
- [x] Deuxième essai : modèle moins timide (C = 1) et seuil des raisons calibré. **Toutes les conditions sont remplies.**
- [x] Angle mort découvert avant l'adoption : le modèle en ligne colore 133 compliments sur 200, et le deuxième essai prend plus de compliments pour des insultes. Il n'est donc pas adopté tel quel.
- [x] Premier lot de compliments (591 phrases) : 73 colorés sur 200, pour 66 au plus demandés. Meilleur partout ailleurs, mais refusé.
- [x] Second lot (887 phrases gardées) et contrôle neuf : 45 compliments colorés sur 140 contre 108 en ligne, aucun pris pour une insulte. Règle manquée d'une phrase (44 vrais problèmes repérés sur 58, 45 demandés).
- [x] **Décision du porteur, 26 décembre 2026 : adopter ce modèle (y) malgré la phrase manquée**, fusionner, pousser et mettre en ligne.
- [x] Prochain lot cadré le 28 décembre 2026 : voir la rubrique suivante.

## Lot en cours : destinataire non précisé et jugements ajoutés à tort

Règle, quantités et limites : `docs/superpowers/specs/2026-12-28-destinataire-jugements-design.md`. Référence : modèle y.

- [x] Diagnostic sur les jeux déjà vus : au réglage par défaut du site, y colore 305 phrases anodines sur 1 244, contre 150 quand le destinataire est donné.
- [x] Règle, consignes et cases : 1 000 phrases à apprendre, contrôle neuf de 300 (`python -m outils.jugements`).
- [x] Règle acceptée par le porteur le 28 décembre 2026, dont la perte de repérage permise au réglage par défaut (8 sur 100).
- [x] z0 mesurée le 28 décembre 2026, sans phrase nouvelle : au réglage par défaut, 159 anodines colorées au lieu de 305, 692 problèmes nommés au lieu de 592. Revers : raisons affichées moins souvent justes (47 % contre 67 %). Pas adoptée ; contrôle neuf resté fermé.
- [x] Lot et contrôle rédigés et annotés le 28 décembre 2026.
- [x] z apprise et contrôle ouvert le 29 décembre 2026 : **refusée par la règle**. Le contrôle est bien meilleur (121 problèmes nommés sur 148 contre 98, 9 éloges colorés sur 80 contre 19), mais les phrases longues et les cris (H1) reculent et les jugements à tort ne baissent pas.
- [x] Lexique d'injures écrit et mesuré sur un contrôle neuf : z0 + liste colore 193 désagréables sur 200 (y : 141) et 11 innocentes sur 160 (y : 28). **Refusé de peu par la règle** ; voir `docs/superpowers/specs/2026-12-29-lexique-injures-design.md`.
- [x] Jurons joyeux, lot de saisies très courtes et contrôle neuf (variante **s1**, 29 décembre 2026) : 3 innocentes colorées sur 117 contre 23, mais 64 désagréables sur 83 contre 66. **Refusée par la règle** ; voir `docs/superpowers/specs/2026-12-29-saisies-courtes-design.md`.
- [x] Décision du porteur, 29 décembre 2026 : ne pas adopter s1 par exception, enrichir encore la base.
- [x] Second lot (variante **s2**, 1 000 phrases : renvois, menaces familières, rejet, mépris de bureau, et autant de voisines innocentes) et contrôle neuf de 400 saisies ; règle : `docs/superpowers/specs/2026-12-29-saisies-courtes-2-design.md`. **Refusée par la règle** : 90 désagréables sur 109 (y : 96), 10 innocentes sur 150 (y : 32).
- [x] Décision du porteur, 29 décembre 2026 : ajouter à s2 un seuil de 0,40 quand le destinataire n'est pas précisé (variante **s3**) et le vérifier sur un contrôle neuf.
- [x] Contrôle neuf de 377 saisies pour s3, ouvert une fois le 29 décembre 2026 : **conditions remplies**, 148 désagréables sur 164 (y : 138) et 16 innocentes sur 213 (y : 47). Voir `docs/superpowers/specs/2026-12-29-seuil-non-precise-design.md`.
- [x] Préparation locale de la version 9 (s3) : modèle, mesures, cours, Méthode, Expérience et rapport.
- [x] Avis des exemples « collegue » et « voisin » refaits : deux appels à OpenAI, 1 centime en tout.
- [x] **Décision du porteur, 29 décembre 2026 : adopter s3 par exception**, pousser `main` et mettre en ligne.
- [x] Compliments et rejets très courts (variante **s4**, 29 décembre 2026) : **refusée par la règle**, presque sans effet. 33 innocentes colorées sur 120 contre 34. Voir `docs/superpowers/specs/2026-12-29-compliments-rejets-courts-design.md`.
- [x] Compliments au réglage par défaut (variante **s5**, 29 décembre 2026) : **refusée par la règle**, malgré un gain. Compliments colorés à tort : 26 sur 110 contre 42 en ligne ; 5 faux compliments repérés de moins, 5 anodines du français parlé de plus. Voir `docs/superpowers/specs/2026-12-29-eloges-design.md`.
- [x] Décision du porteur, 29 décembre 2026 : adopter s5 par exception et préparer la mise en ligne en local, sans pousser ni toucher au site.
- [x] Préparation locale de la version 10 (s5) : modèle, mesures, cours, Méthode, Expérience, rapport et post.
- [x] Avis des exemples « collegue » et « voisin » refaits : deux appels à OpenAI, 1 centime en tout.
- [x] **Décision du porteur, 29 décembre 2026** : pousser `main` et mettre la version 10 en ligne.
- [x] Images élogieuses (« Tu es un puits de science ») ajoutées à la liste d'éloges, sans apprentissage : **refusées par la règle**, 33 éloges colorés sur 118 contre 38 en ligne, aucune attaque levée. Voir `docs/superpowers/specs/2026-12-29-images-elogieuses-design.md`.
- [x] Décision du porteur, 30 décembre 2026 : faire apprendre des images, élogieuses et négatives.
- [x] Variante **s6** : lot `saisies7` (676 phrases) et contrôle neuf `controle-saisies7`. Éloges imagés colorés : 30 sur 148 contre 49 ; attaques imagées : 88 sur 120 contre 80. **Refusée par la règle**, de 1 à 2 phrases, sur la référence et les phrases longues. Voir `docs/superpowers/specs/2026-12-30-images-apprises-design.md`.
- [x] Décision du porteur, 30 décembre 2026 : adopter s6 par exception. **Suspendue avant la mise en ligne** : s6 colore « Le bus arrive toujours en retard. », à cause des généralisations du lot. Livraison préparée gardée dans un `git stash`.
- [x] Accord du porteur, 30 décembre 2026 : variante **s7**, lot `saisies8` (260 phrases) et contrôle neuf `controle-saisies8`. Le bus, le train, le courrier et le magasin en retard ne sont plus colorés ; constats colorés 18 sur 114 contre 24, éloges imagés 10 sur 68 contre 18. **Refusée par la règle** pour 3 phrases longues sur 228. Voir `docs/superpowers/specs/2026-12-30-constats-toujours-design.md`.
- [x] **Décision du porteur, 30 décembre 2026** : adopter s7 par exception (version 11), refaire les deux avis avec OpenAI, pousser `main` et mettre le site à jour.
- [x] Version 11 (s7) préparée : modèle, mesures, cours, Méthode, Expérience, rapport et post repris ; avis « Karim, collègue » et « Votre conjoint » refaits (1 centime).
- [x] Liste d'éloges : « Vous avez l'enthousiasme d'une serpillière. » n'est plus blanchie. En local, à mettre en ligne avec la prochaine version.
- [x] Exemple « collegue » : « Tu ne préviens jamais personne. » n'a plus de jugement sur la personne (s7).
- [ ] Si le lexique est adopté : l'ajouter à la section « décision » du mini-cours et à `docs/architecture.md`.
- [ ] Comprendre le recul de H1 et des phrases longues dans z, puis décider avec le porteur. Écrire un nouveau contrôle.
- [ ] README et site : dire que les chiffres publiés de la base de référence supposent le destinataire donné, et ajouter ceux du réglage par défaut.

## Adoption de la version 8 : terminée

- [x] Radical, paires de radicaux et triples dans `entrainement/pretraitement.py` et `app/modele.js`, à l'identique ; `PRETRAITEMENT_VERSION` 3. Parité vérifiée ; jeu de parité regénéré sur le modèle retenu.
- [x] Sélection des paires et des triples, et calibrage des raisons, dans la commande d'adoption.
- [x] Vérifier que le modèle livré est identique au modèle mesuré. Fait sur le modèle retenu.
- [x] Choisir de nouvelles phrases pour trois essais de page dont l'analyse a changé (« Dégage. » est maintenant signalé, par exemple).
- [x] Exemples de la page : refaire l'appel à OpenAI seulement si leur analyse change. Seul « collègue » change ; accord donné, environ 1 centime.
- [x] Reprendre les chiffres et la description des indices : README, page Méthode, page Expérience, cours, post LinkedIn.
- [x] Fusionner, pousser et mettre en ligne. Fait le 26 décembre 2026, 27 fichiers publics vérifiés.

## Idées pour la suite

- [ ] Continuer à enrichir la base, surtout les classes les moins bien nommées et les phrases anodines.
- [ ] Réduire les fausses alertes sur les phrases longues, surtout au-delà de 45 mots.
- [ ] Agrandir la base de test des phrases longues : avec 228 problèmes, l'incertitude est de 5 points de chaque côté.
- [x] Essai des vecteurs de mots refait avec la base enrichie : un petit réseau ajouté à s7 trie mieux sur les six jeux déjà ouverts. Voir `docs/superpowers/specs/2026-12-30-sens-des-mots-design.md`.
- [x] Petit modèle de langue (T) retenu pour la couleur, contrôle 9 ouvert le 30 décembre 2026 : conditions 1 à 7 remplies, innocentes colorées 66 contre 86 sur 297, désagréables 263 contre 262 sur 292. Même règle.
- [x] Condition 8, navigateur, mesurée le 31 décembre 2026 : 22,3 Mo, page utilisable tout de suite, mêmes réponses qu'en Python sur 1 489 textes. Vitesse : 48 ms en médiane, mais 132 ms au 95e centile sur un poste saturé, pour 100 permis.
- [x] Relecture à deux vitesses, page Préférences et banc commun des trois modes. Règle : `docs/superpowers/specs/2026-12-31-deux-vitesses-design.md`.
- [ ] Modèle de langue : remesurer la vitesse au calme (`python -m entrainement.banc vitesse`) : les essais du porteur sur PC et sur Android en 4G sont bons (31 décembre 2026).
- [x] Version de travail du modèle de langue (`archives-locales/langue/livrable-12-6-1/`) copiée le 31 décembre 2026 sur le serveur, dans `/srv/backups/motmiroir/langue-12-6-1/`, dossier privé hors du site ; empreintes vérifiées. À refaire à chaque nouvelle version.
- [x] **Décision du porteur, 31 décembre 2026** : mettre les deux vitesses en ligne. Fait le jour même, politique de sécurité rechargée.
- [ ] Décision du porteur à prendre à l'usage : garder « Deux vitesses » par défaut ou passer à « Modèle rapide seul » (défaut dans `courant()`, `app/modes.js`).
- [x] Pages publiques reprises le 1er janvier 2027 pour les deux modèles : accueil, L'expérience, Méthode, et un chapitre du cours sur le modèle de langue.
- [x] CamemBERT figé à 8 couches avec une tête à nous, contrôle 10 ouvert le 31 décembre 2026 : désagréables 259 contre 246 sur 294, raisons retenues 189 contre 151, innocentes colorées 67 contre 75 (56 demandées). Refusé par la règle, 2 conditions sur 21. Voir `docs/superpowers/specs/2026-12-31-modele-plus-gros-design.md`.
- [x] Tableau des Préférences : phrases ordinaires de la référence ajoutées le 31 décembre 2026.
- [x] **Décision du porteur, 31 décembre 2026**, après son essai sur Android : mettre le modèle français en ligne. Page d'essai inaccessible depuis ; sa copie reste dans l'ancienne version `20261231T114718Z`, à supprimer avant un retour en arrière.
- [x] Version de travail du modèle français (`archives-locales/langue/francais-8-lot9-1/`) copiée le 31 décembre 2026 sur le serveur, dans `/srv/backups/motmiroir/langue-francais-8-lot9-1/`, dossier privé hors du site ; empreintes vérifiées. Le modèle d’origine se retélécharge depuis Hugging Face (`almanach/camembertv2-base`, révision 42096e44).
- [x] Lot : compliments qui racontent un fait, images sincères, refus fermes et corrects, petits mots d'affection : fait le 31 décembre 2026 (lot `saisies9`). Contrôle 11 : innocentes colorées 28 contre 56 sur 291, désagréables 255 contre 247, 21 conditions sur 21. Reste l'essai Android, puis la décision du porteur. Le banc est à refaire (`python -m entrainement.banc mesurer`), machine au calme : `modele.js` et `decoupe.js` ont changé, et `tests.test_banc` le signale.
- [ ] Refaire la page 8 de `docs/modele-explique.pdf`, dépassée, puis tout le PDF : il décrit encore les anciens indices.

## Ménage, avec accord du porteur

- [ ] Supprimer les branches locales déjà fusionnées. Garder `le-pese-mots`, utilisée par une autre copie de travail.

## Côté porteur, sans urgence

- [ ] Relire dans le post LinkedIn la phrase qui donne 79 %, 16 % puis 12 %, et le nouvel exemple « Tu es un sorcier du clavier », puis le publier quand il le souhaite.
- [x] Plafond de dépense chez OpenAI fixé par le porteur : 20 € par mois sur la clé (1er janvier 2027).
- [x] Prénom de l'exemple « collègue » : Thomas au lieu de Karim, pour ne pas associer un prénom arabe au seul reproche nommé de l'accueil (1er janvier 2027). L'avis enregistré n'a pas été redemandé au LLM : seul le prénom a changé dans sa demande, et sa réponse ne le cite pas.
- [ ] Trouver quelqu’un pour essayer la page sur iPhone : le porteur n’en a pas, Safari n’a jamais été vérifié.

## Renommer MotMiroir en « Le pèse-mots »

**Décision du porteur, 23 décembre 2026.** Le nom décrit l'outil et laisse deviner son usage : peser ses mots avant d'envoyer un message. Il rappelle le pèse-lettre. Il est aussi exact techniquement, car le petit modèle donne un poids à chaque mot.

Noms écartés :

- **MotMiroir** : sonne comme un produit, et un miroir reflète fidèlement alors que le modèle se trompe.
- **Sept fois** : poétique, mais rappelle une injonction de parent à enfant. Éviter aussi ce proverbe comme accroche.
- **Pris au mot** : évoque surtout un manque de second degré.
- **Voir rouge** : peu poétique.
- **Sac de mots** : peu clair.

Une recherche web rapide n'a trouvé aucun projet du même nom. Les marques n'ont pas été vérifiées.

### Règles d'écriture

- « Le pèse-mots » en titre, « le pèse-mots » dans une phrase, « du pèse-mots » et « au pèse-mots » après « de » et « à ». Toujours l'accent et le trait d'union.
- `pesemots` dans les adresses.
- Sous-titre proposé, à valider : « Peser ses mots avant de les envoyer ».
- Question scientifique proposée, à valider : « Jusqu'où peut aller un tout petit modèle, directement dans votre navigateur ? » Ne pas y mettre la taille du modèle, qui change.

### Avant de commencer

- [x] Fusionner la branche `site-comprendre-contribuer`, qui modifiait aussi les pages du site. Fait le 23 décembre 2026.

### Textes visibles

- [x] Pages du site : titres, descriptions, marque et pied de page. Vérifié le 26 décembre 2026 : l'ancien nom n'y reste que dans des noms internes.
- [x] Courriels et page de réponse du formulaire : expéditeur, objet et titre dans `serveur/contact.py`. Adapter `tests/test_contact.py` et `tests/test_service.py`.
- [x] Version d'essai : description dans `outils/preparer_essai.py`.
- [ ] `README.md`, avec le nouveau sous-titre, et `donnees/README.md` : l'ancien nom y est encore.
- [x] `docs/post-linkedin.md` (nom et lien).
- [ ] `docs/cahier-des-charges.md` et `docs/reprise.md`.
- [ ] Corpus de connaissances : fiches, synthèse et README. Changer en même temps `outils/verifier_connaissances.py` et `tests/test_connaissances.py`, qui contrôlent la présence du nom.

### Adresse

- [x] `deploy/motmiroir.caddy` : servir `pesemots.seedwy.com` et rediriger `motmiroir.seedwy.com` vers la nouvelle adresse.
- [x] `MOTMIROIR_ORIGINE` : mettre la nouvelle adresse dans `deploy/motmiroir.env` sur le serveur, au même moment que Caddy. Le service refuse (erreur 403) les requêtes venant d’une autre adresse.
- [x] `deploy/README.md` : adresse et étapes. Le DNS générique devrait suffire, à vérifier.
- [x] Mettre en ligne (23 décembre 2026) : page, service et redirection testés. Reste à essayer un vrai second avis et un vrai message de contact.

### À laisser tel quel

- Noms internes : `window.MotMiroir…`, `MOTMIROIR_…`, `X-MotMiroir-IP`, base SQLite, dossiers et service du serveur. Personne ne les voit, et les changer risque de casser la démo.
- Plans et spécifications datés dans `docs/superpowers/` : ils gardent le nom de leur époque.

### Plus tard, si le porteur le souhaite

- [ ] Renommer le dépôt GitHub et le dossier local.
