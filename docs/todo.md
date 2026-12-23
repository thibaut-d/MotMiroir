# À faire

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

- [ ] Pages : titres, descriptions, marque et pied de page dans `app/index.html`, `app/methode.html`, `app/contact.html` et `app/parite.html`, plus les pages ajoutées par la branche ci-dessus.
- [ ] Courriels et page de réponse du formulaire : expéditeur, objet et titre dans `serveur/contact.py`. Adapter `tests/test_contact.py` et `tests/test_service.py`.
- [ ] Version d'essai : description dans `outils/preparer_essai.py`.
- [ ] `README.md`, avec le nouveau sous-titre, et `donnees/README.md`.
- [ ] `docs/cahier-des-charges.md`, `docs/reprise.md` et `docs/post-linkedin.md` (nom et lien).
- [ ] Corpus de connaissances : fiches, synthèse et README. Changer en même temps `outils/verifier_connaissances.py` et `tests/test_connaissances.py`, qui contrôlent la présence du nom.

### Adresse

- [x] `deploy/motmiroir.caddy` : servir `pesemots.seedwy.com` et rediriger `motmiroir.seedwy.com` vers la nouvelle adresse.
- [x] `MOTMIROIR_ORIGINE` : mettre la nouvelle adresse dans `deploy/motmiroir.env` sur le serveur, au même moment que Caddy. Le service refuse (erreur 403) les requêtes venant d’une autre adresse.
- [x] `deploy/README.md` : adresse et étapes. Le DNS générique devrait suffire, à vérifier.
- [x] Mettre en ligne (23 décembre 2026) : page, service et redirection testés. Reste à essayer un vrai second avis et un vrai message de contact.
- [ ] Publier le post LinkedIn seulement après cette mise en ligne.

### À laisser tel quel

- Noms internes : `window.MotMiroir…`, `MOTMIROIR_…`, `X-MotMiroir-IP`, base SQLite, dossiers et service du serveur. Personne ne les voit, et les changer risque de casser la démo.
- Plans et spécifications datés dans `docs/superpowers/` : ils gardent le nom de leur époque.

### Plus tard, si le porteur le souhaite

- [ ] Renommer le dépôt GitHub et le dossier local.
