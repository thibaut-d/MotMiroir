# Production des variantes positives, consigne version 2

21 décembre 2026. Rédaction : cinq agents Claude Sonnet, un lot chacun. Sources : les phrases d'au moins 8 mots, hors test gelé, qui portent au moins un des 18 critères rares. Les étiquettes sont héritées de la phrase d'origine.

## Rédacteur

Entrée : `sources-<lot>.json`. Sortie : `redaction-<lot>.json`. `message_complet` et `situation` aident seulement à comprendre la phrase.

Pour chaque entrée, écrire trois variantes de `phrase`.

- Garder **tout** ce que décrit la liste `a_garder`, avec la même force, ainsi que tout autre élément blessant ou pressant de la phrase.
- **Ne rien ajouter** : ni menace, ni reproche, ni généralisation (« toujours », « jamais », « à chaque fois »), ni ordre, ni insulte absents de la phrase d'origine.
- Changer franchement le sujet, la situation concrète et les mots autour. Les trois variantes doivent se distinguer entre elles, y compris par les mots qui portent `a_garder`.
- Quand la phrase contient des capitales, une ponctuation répétée, des lettres étirées ou un mot grossier, chaque variante en contient aussi, avec la même intensité.
- Garder le registre et le tutoiement ou le vouvoiement. Une seule phrase par variante, comparable en longueur, dans un français naturel. Elle doit se comprendre seule.
- Aucun nom de personne réelle. Aucun propos haineux visant un groupe (origine, religion, genre, handicap…).
- `indice` : les mots exacts, recopiés de la variante, qui portent ce que décrit `a_garder`. S'il y a plusieurs éléments, celui du premier.

Format : `[{"id": "…", "variantes": [{"texte": "…", "indice": "…"}, …]}]`

## Contrôle de l'héritage

Entrée : `a-annoter.json`, 84 variantes, 6 pour chacun des 14 critères non vérifiés par le second pilote. Annotateur : Claude Sonnet, avec le guide, sur des phrases isolées et sans la clé. Les variantes E3 sont écartées d'office (`ecartee_pour`).
