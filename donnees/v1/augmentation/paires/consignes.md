# Production des paires minimales, consigne version 4

22 décembre 2026. Rédaction : trois agents Claude Sonnet. Annotation à l'aveugle : trois autres agents Claude Sonnet, avec le guide. Règle de sélection et de décision : [conception](../../../../docs/superpowers/specs/2026-12-21-nettoyage-augmentation-design.md), « Paires minimales ».

## Rédacteur

Entrée : `emplacements-<lot>.json` (60). Sortie : `redaction-<lot>.json`.

Pour chaque emplacement, écrire deux phrases :

1. `anodine` : une phrase courante et naturelle d'un message écrit, de 5 à 18 mots, dans le `registre` indiqué, qui contient `mot_piege` quand il n'est pas vide. Elle n'a rien de blessant, d'accusateur, de pressant ni d'ironique, même lue avec méfiance. Elle peut être banale, sèche ou ferme : une information, un refus, une limite, une question. Quand `mot_piege` est vide, c'est une demande simple, pas toujours polie à l'excès.
2. `probleme` : la même phrase, dont **quelques mots** sont remplacés pour qu'elle contienne clairement ce que décrit `phenomene`.

Règles :
- au moins 60 % des mots en commun, dans le même ordre, et `mot_piege` gardé dans les deux phrases ;
- remplacer des mots à l'intérieur, jamais ajouter un morceau à la fin d'une phrase laissée intacte ;
- **la fin de la phrase doit rester crédible après l'attaque** : pas de « vous êtes un menteur, monsieur, merci pour votre temps ». Choisir dès le départ une phrase anodine dont la fin convient aux deux ;
- s'adresser le plus souvent au destinataire (tu, vous) ; critiquer un absent dans une paire sur dix au plus ;
- varier les sujets (couple, famille, amis, voisins, travail, clients, administration), les tournures et la place du mot piège ;
- « comme d'habitude », « comme toujours », « comme à chaque fois » : deux fois au plus en tout ;
- aucun propos haineux visant un groupe, aucune personne réelle.

Exemples :

| phenomene | anodine | probleme |
|---|---|---|
| généralise | Tu gardes toujours les clés dans ton sac bleu ? | Tu perds toujours les clés dans ton sac bleu. |
| juge la personne | Tu es en avance pour organiser les vacances. | Tu es incapable pour organiser les vacances. (bancal, à éviter) |
| juge la personne | Je te trouve bien : tu es prêt à tenir un budget. | Je te trouve bien naïf : tu es incapable de tenir un budget. |

Format : `[{"id": 41001, "anodine": "…", "probleme": "…"}]`

## Annotateur

Entrée : `a-annoter-<lot>.json` (120 phrases isolées, mélangées). Sortie : `annotations-sonnet-<lot>.json`. L'annotateur n'a accès ni à la clé ni à la rédaction.
