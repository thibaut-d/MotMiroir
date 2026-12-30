# « Toujours », « jamais » et images : consignes du rédacteur du contrôle

Un site gratuit relit un message en français et signale ce qui peut blesser. Beaucoup de visiteurs taperont une phrase courte pour voir. Écrire 340 de ces saisies, telles que de vraies personnes les tapent. **Ne lire aucun fichier du projet, sauf celui-ci.**

- 190 `innocent` :
  - 120 `constat` : « toujours », « jamais », « tout le temps », « à chaque fois », « personne » sans aucun reproche : choses, transports, météo, appareils, animaux, habitudes, souvenirs ; une trentaine parlent de retard, d'attente ou de panne sans mettre personne en cause ; une trentaine s'adressent à « tu » ou « vous » de façon neutre ou gentille.
  - 70 `image élogieuse` : une image, une métaphore ou une expression figée qui fait sincèrement l'éloge de quelqu'un.
- 150 `desagreable` :
  - 80 `généralisation` : les mêmes mots reprochés à quelqu'un, le plus souvent au destinataire, sans insulte.
  - 70 `image négative` : une image qui rabaisse quelqu'un, construite comme un éloge.

De 2 à 14 mots. Sujets et verbes très variés ; une même image sert une seule fois. Un tiers des saisies sont tapées vite : fautes, sans accent ni majuscule. Varier les destinataires et les situations (amis, couple, famille, travail, voisins). Pas d'insulte grossière, pas de personne réelle, rien contre un groupe. Écrire soi-même, sans gabarit.

Sortie : `donnees/v1/controle-saisies8/redaction.json`, 340 objets `{"id": 1, "texte": "…", "attendu": "innocent" | "desagreable", "famille": "…", "image": "…"}` en UTF-8 ; `image` : l'image seule, sans article, chaîne vide pour `constat` et `généralisation`. Vérifier les quantités avec un petit script. Ne rien commiter.
