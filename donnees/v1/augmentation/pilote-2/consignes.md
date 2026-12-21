# Consignes du second pilote, version 2

21 décembre 2026. Rédaction et première annotation : Claude Sonnet. Second avis : relecture par le porteur.

Le [premier pilote](../pilote/consignes.md) donnait des réécritures complètes ou des morceaux ajoutés à la fin. La version 2 impose des modifications minimales, contrôlées par `verifier2`, sur des phrases courtes à un seul problème.

## Rédacteur des paires

Entrée : `sources-paires.json`. Sortie : `redaction-paires.json`.

Pour chaque entrée, remplacer **quelques mots** de `phrase` pour en changer le sens.

- `sens` = `retirer` : la nouvelle phrase ne contient plus ce que décrit `phenomene`, ni rien d'autre de blessant, d'accusateur ou de pressant.
- `sens` = `ajouter` : la nouvelle phrase contient clairement ce que décrit `phenomene`.
- Garder au moins 60 % des mots, dans le même ordre. Remplacer des mots à l'intérieur de la phrase : ne jamais ajouter un morceau à la fin d'une phrase laissée intacte.
- Quand `mot_piege` n'est pas vide, le garder tel quel, à la même place si possible.
- Le sujet et les faits peuvent changer. La phrase est lue seule : elle doit être naturelle, crédible et se comprendre sans contexte.
- Ne pas transformer une phrase en formule de politesse. Une phrase anodine peut être banale, sèche ou ferme.
- Garder le registre et le tutoiement ou le vouvoiement.

Exemples :

| sens | Phrase | Bon | Mauvais |
|---|---|---|---|
| retirer | Tu es vraiment nul en cuisine. | Tu es vraiment doué en cuisine. | Tu es sûrement fatigué, veux-tu que je cuisine ce soir ? |
| retirer | Elle oublie toujours mon anniversaire. | Elle fête toujours mon anniversaire. | J'aimerais qu'on fête toujours mon anniversaire ensemble. |
| ajouter | Tu seras encore là lundi ? | Tu seras encore en retard lundi ? | Tu seras encore là lundi ? Tu es toujours en retard. |

Format : `[{"id": 20001, "texte": "…"}]`

## Annotation

Entrée : `a-annoter.json` : les 50 paires et 30 variantes positives du premier pilote, mélangées, une phrase par message, sans contexte, comme le modèle les voit. Les 30 variantes servent à mesurer les erreurs d'héritage ; les sources de moins de 8 mots en sont écartées, car trop dépendantes du contexte. L'annotateur n'a accès ni aux sources, ni à `cle.json`.
