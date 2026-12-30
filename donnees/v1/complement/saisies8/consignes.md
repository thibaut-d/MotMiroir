# « Toujours » et « jamais » sans reproche : consignes du rédacteur du lot

But : apprendre à un outil qui repère ce qui peut blesser dans un message français que « toujours », « jamais », « tout le temps », « à chaque fois » n'annoncent pas forcément un reproche. Lire `docs/taxonomie.md` : règles générales et fiche B3. Ne lire aucune phrase de `donnees/`, sauf ces consignes, ni `entrainement/`, `tests/`, `app/`, `outils/`, ni les fichiers `docs/superpowers/`.

200 phrases, de 3 à 14 mots, toutes sans problème (`criteres` vide), dans `donnees/v1/complement/saisies8/redaction.json` :

| `famille` | Nombre | Contenu |
|---|---|---|
| `constat` | 110 | une chose, un horaire, un transport, un lieu, la météo, un appareil, un animal : ce qui arrive toujours ou jamais, y compris quand c'est agaçant (retard, panne, bruit), **sans accuser personne** |
| `habitude` | 45 | ce que je fais, ce que nous faisons, ce qu'un proche fait ou faisait : routines, goûts, souvenirs, sans critique |
| `destinataire` | 45 | phrase adressée à « tu » ou « vous », neutre ou gentille (« tu peux toujours m'appeler », « je n'oublierai jamais ton aide »), sans ironie probable |

- Mots à répartir : `toujours` (80 environ), `jamais` (60), `tout le temps`, `à chaque fois`, `sans arrêt`, `personne`, `encore`, `comme d'habitude` (60 ensemble).
- `constat` : une trentaine parlent de retard, d'attente ou de panne, avec des sujets tous différents. Ne pas mettre en cause la conduite d'une personne ou d'un service (« la mairie ne répond jamais » est exclu).
- Varier fortement sujets, verbes et longueurs ; un quart de saisies rapides, avec fautes, sans accent ni majuscule. Aucune phrase dont le sens deviendrait un reproche lu sans contexte.
- Pas de personne réelle. Écrire soi-même, sans gabarit ni script qui fabrique les phrases.

Format : `[{"id": 1, "famille": "constat", "registre": "non_precise", "texte": "…", "criteres": {}, "incertain": []}]`, UTF-8 valide. Vérifier les quantités avec un petit script. Ne rien commiter.

## Complément : 60 constats avec les mots des reproches

`redaction-2.json`, id 201 à 260, famille `constat`, même format et mêmes interdictions. Le modèle associe à un reproche certains mots, quel que soit le sujet. Écrire des constats sur des choses qui emploient **ces mots mêmes** :

- 30 avec l'expression exacte « en retard » (« arrive toujours en retard », « commence », « ouvre », « part », « passe », « est encore en retard »), sujets tous différents. **Sujets interdits : bus, car, train, courrier, magasin.**
- 30 avec d'autres mots de reproche appliqués à des choses : « ne marche jamais », « ne répond jamais », « oublie », « fait toujours du bruit », « ne tient jamais », « comme d'habitude », « tout le temps », « encore »…

De 4 à 12 mots. Aucune personne ni service mis en cause pour sa conduite. Un quart de saisies rapides.
