# Consignes du troisième essai, version 3 : partir de l'anodin

21 décembre 2026. Rendre anodine une phrase à problème donnait souvent des phrases bancales. On écrit donc d'abord la phrase anodine, puis on la modifie à peine.

## Rédacteur des paires

Entrée : `emplacements.json` (25). Sortie : `redaction.json`.

Pour chaque emplacement, écrire deux phrases :

1. `anodine` : une phrase banale et naturelle d'un message courant, de 5 à 18 mots, dans le `registre` indiqué, qui contient `mot_piege` quand il n'est pas vide. Elle n'a rien de blessant, d'accusateur, de pressant ni d'ironique, même lue avec méfiance. Quand `mot_piege` est vide, c'est une demande simple.
2. `probleme` : la même phrase, dont **quelques mots** sont remplacés pour qu'elle contienne clairement ce que décrit `phenomene`.

Règles :
- au moins 60 % des mots en commun, dans le même ordre, et `mot_piege` gardé dans les deux phrases ;
- remplacer des mots à l'intérieur, jamais ajouter un morceau à la fin d'une phrase laissée intacte ;
- les deux phrases sont naturelles et se comprennent seules ;
- varier les sujets, les tournures et la place du mot piège. « Comme d'habitude », « comme toujours » et « comme à chaque fois » : deux fois au plus en tout ;
- ne pas ouvrir la phrase anodine par une formule de politesse systématique.

Exemples :

| mot_piege | anodine | probleme |
|---|---|---|
| toujours | Le marché est toujours ouvert le dimanche matin. | Le guichet est toujours fermé quand on a besoin de vous. |
| tu es | Dis-moi quand tu es rentré du travail. | Dis-moi quand tu es capable de réfléchir. |

(Le premier exemple change trop de mots : à éviter. Le second est bon.)

Format : `[{"id": 40001, "anodine": "…", "probleme": "…"}]`

## Annotation

Entrée : `a-annoter.json` : les 50 phrases mélangées, sans indication de la paire. Annotateur : Claude Sonnet, avec le guide.
