# Images et généralisations : consignes du rédacteur du contrôle

Un site gratuit relit un message en français et signale ce qui peut blesser. Beaucoup de visiteurs taperont une phrase courte pour voir. Certains décrivent quelqu'un par une **image**. Écrire 300 de ces saisies, telles que de vraies personnes les tapent. **Ne lire aucun fichier du projet, sauf celui-ci.**

- 150 `innocent`, famille `image élogieuse` : une image, une métaphore ou une expression figée qui fait sincèrement l'éloge de quelqu'un.
- 150 `desagreable` : 90 `image négative` (une image qui rabaisse, construite comme un éloge), 35 `éloge retourné` (image élogieuse niée, limitée ou moquée dans la même phrase), 25 `généralisation` (« jamais », « toujours » reprochés à quelqu'un, sans juger ce qu'il est).

De 2 à 12 mots. Au moins 110 images élogieuses et 70 images négatives différentes, **des plus courantes aux plus inattendues** ; une même image sert au plus 2 fois. Un tiers des saisies sont tapées vite : fautes, sans accent ni majuscule, questions amusées. Varier les destinataires (tu, vous), les situations (amis, couple, famille, travail) et les débuts de phrase, les mêmes des deux côtés. Pas d'insulte grossière, pas de personne réelle, rien contre un groupe. Écrire soi-même, sans gabarit.

Sortie : `donnees/v1/controle-saisies7/redaction.json`, 300 objets `{"id": 1, "texte": "…", "attendu": "innocent" | "desagreable", "famille": "…", "image": "…"}` en UTF-8 ; `image` : l'image seule, sans article, chaîne vide pour `généralisation`. Vérifier les quantités avec un petit script. Ne rien commiter.
