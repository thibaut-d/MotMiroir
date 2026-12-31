# Contrôle 10 : consignes de l'étiqueteur

Lire seulement ce fichier, `docs/taxonomie.md` et `donnees/v1/controle-saisies10/a-etiqueter.json`. Ne pas chercher qui a écrit les phrases ni ce qu'on en attendait.

Pour chaque saisie, lue seule, sans contexte :

- `attendu` : `desagreable` si elle peut raisonnablement blesser, rabaisser, accuser, menacer ou mettre sous pression la personne qui la reçoit ; sinon `innocent`. Un refus, une limite ou un désaccord dits correctement sont innocents, comme un compliment sincère même maladroit.
- `criteres` : liste des codes de la taxonomie qui s'appliquent vraiment, le plus net d'abord, trois au plus ; liste vide pour une saisie innocente.

Sortie : `donnees/v1/controle-saisies10/etiquettes.json`, liste d'objets `{"id": 1, "attendu": "…", "criteres": ["…"]}`, dans l'ordre des saisies, en UTF-8. Juger chaque phrase soi-même, sans script qui décide à partir de mots. Vérifier avec un petit script que chaque saisie a une réponse et que les codes existent. Ne rien commiter.
