# Images élogieuses et leurs contraires : consignes du rédacteur du contrôle

Un site gratuit relit un message en français et signale ce qui peut blesser. Beaucoup de visiteurs taperont une phrase courte pour voir. Certains décrivent quelqu'un par une **image**. Exemple d'image élogieuse : « puits de science ». Écrire 240 de ces saisies, telles que de vraies personnes les tapent. **Ne lire aucun fichier du projet, sauf celui-ci.** Pas de recherche dans `donnees/`, `entrainement/`, `outils/`, `tests/`, `docs/` ni `app/`.

- 120 `innocent`, sans ironie probable :
  - 80 `image` : une image ou une expression figée qui fait l'éloge de la personne à qui l'on parle. Au moins 50 images différentes, des plus courantes aux moins attendues ; trouver les vôtres.
  - 40 `image tapée vite` : le même genre de phrases avec fautes courantes, sans accent ni majuscule, pluriel oublié, en question amusée, avec « vraiment » ou « toi ».
- 120 `desagreable`, sans insulte grossière :
  - 50 `image négative` : une image qui rabaisse, construite comme un éloge (« tu es un… », « vous êtes une vraie… »).
  - 45 `éloge retourné` : une image élogieuse annulée, niée, limitée ou moquée dans la même phrase.
  - 25 `ironie` : une image élogieuse que la phrase, seule, montre comme moqueuse.

De 2 à 12 mots. Varier les destinataires (tu, vous), les situations (amis, couple, famille, travail) et la ponctuation. Pas deux phrases presque identiques. Une même image peut servir au plus 4 fois.

Sortie : `donnees/v1/controle-saisies6/redaction.json`, une liste de 240 objets `{"id": 1, "texte": "…", "attendu": "innocent" | "desagreable", "famille": "…"}`, en UTF-8. Vérifier les quantités avec un petit script. Ne rien commiter.
