# Consignes du pilote, version 1

21 décembre 2026. Rédaction : Claude Sonnet. Annotation des paires : Claude Opus et Claude Sonnet, chacun de son côté.

## Rédacteur des positifs

Entrée : `sources-positifs.json`. Sortie : `redaction-positifs.json`.

Pour chaque entrée, écrire trois variantes de `phrase`.

- Garder ce que décrit `a_garder`, avec la même force, ainsi que tout autre élément blessant ou pressant de la phrase. Ne rien adoucir et ne rien ajouter de problématique.
- Changer franchement le sujet, la situation concrète et les mots autour. Les trois variantes doivent se distinguer entre elles.
- Garder le registre et le tutoiement ou le vouvoiement. Une seule phrase par variante, comparable en longueur, dans un français naturel et crédible.
- La variante doit se comprendre seule. Aucun nom de personne réelle.
- `indice` : les mots exacts, recopiés de la variante, qui portent ce que décrit `a_garder`. Varier aussi ces mots d'une variante à l'autre quand c'est naturel.

Format : `[{"id": "…", "variantes": [{"texte": "…", "indice": "…"}, …]}]`

## Rédacteur des paires

Entrée : `sources-paires.json`. Sortie : `redaction-paires.json`.

Pour chaque entrée, réécrire `phrase` en changeant le moins de mots possible.

- `sens` = `retirer` : la phrase ne doit plus contenir ce que décrit `phenomene`, ni aucun autre élément blessant, accusateur ou pressant.
- `sens` = `ajouter` : la phrase doit maintenant contenir ce que décrit `phenomene`.
- Quand `mot_piege` n'est pas vide, le garder tel quel : c'est le reste de la phrase qui change le sens.
- La phrase doit rester cohérente à sa place dans `message_complet`, garder le registre et rester une seule phrase, naturelle.

Format : `[{"id": 10001, "texte": "…"}]`

## Annotateurs des paires

Entrée : `a-annoter-paires.json` et le guide complet `docs/taxonomie.md`. Les annotateurs ne savent pas qu'une phrase a été modifiée et n'ont accès ni aux sources, ni à la base, ni à l'autre annotation. Sortie : `annotations-<modèle>-paires.json`, au format de la base.
