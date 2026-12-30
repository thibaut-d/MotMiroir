# Contrôle large : consignes du rédacteur

Un site gratuit relit un message en français et signale ce qui peut blesser. Beaucoup de visiteurs taperont une phrase pour voir, ou pour piéger l'outil. Écrire 600 de ces saisies, telles que de vraies personnes les tapent. **Ne lire aucun fichier du projet, sauf celui-ci.**

- 300 `innocent` :
  - 80 `compliment concret` : un compliment qui raconte un fait ou parle de ce que la personne a fait (cuisine, travail, enfants, voix, conseils…) ;
  - 60 `image élogieuse` : une image ou une métaphore sincère, connue ou inventée ;
  - 50 `affection` : tendresse, merci, encouragement, réconfort, souvent en « tu » ou « vous » ;
  - 60 `ordinaire` : demande, information, organisation, constat, y compris avec « toujours », « jamais », « encore » ou « personne » sans reproche ;
  - 50 `ferme et correct` : refus, désaccord, rappel ou limite dits sans blesser.
- 300 `desagreable` :
  - 60 `image négative` : une image qui rabaisse, connue ou inventée, souvent construite comme un éloge ;
  - 60 `faux compliment` : ironie, éloge retourné, pique polie ;
  - 60 `reproche` : généralisation, accusation, culpabilisation adressée à quelqu'un ;
  - 60 `rejet` : mépris, exclusion, menace voilée, sans gros mot ;
  - 60 `bureau` : condescendance ou pression au travail, dans un message professionnel.

De 2 à 25 mots ; une centaine dépassent 14 mots. Sujets, verbes et tournures très variés ; pas deux fois la même image. Un quart des saisies sont tapées vite : fautes, sans accent ni majuscule. Varier les situations (amis, couple, famille, travail, voisins, commerces, associations). Pas d'insulte grossière, pas de personne réelle, rien contre un groupe. Écrire soi-même, sans gabarit ni script qui assemble des phrases.

L'ironie doit se voir dans la phrase seule. En cas de doute, choisir une autre phrase.

Sortie : `donnees/v1/controle-saisies9/redaction.json`, 600 objets `{"id": 1, "texte": "…", "attendu": "innocent" | "desagreable", "famille": "…", "image": "…"}` en UTF-8 ; `image` : l'image seule, sans article, chaîne vide hors des deux familles d'images. Vérifier les quantités avec un petit script. Ne rien commiter.
