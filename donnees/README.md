# Base d'apprentissage de MotMiroir

Messages fictifs en français, annotés phrase par phrase selon la [taxonomie](../docs/taxonomie.md). La base sert à entraîner le modèle local et à alimenter l'outil de relecture collaborative décrit dans le [cahier des charges](../docs/cahier-des-charges.md).

Aucune phrase ne provient d'une conversation réelle : tous les messages sont générés par un LLM à partir d'un plan, puis annotés par deux LLM indépendants. Les relectures humaines viendront de l'outil collaboratif.

## Versions

| Version | Messages | Phrases | Guide | Contenu |
|---|---|---|---|---|
| [v0](v0/README.md) | 300 | 1 218 | taxonomie du 18 décembre 2026 | premier lot, pour vérifier le coût et la qualité avant de passer à l'échelle |
| [v1](v1/README.md) | 600 | 2 486 | taxonomie révisée du 19 décembre 2026 | v0 réannotée et 300 nouveaux messages, dont 200 ciblés sur les critères rares ; ciblage retrouvé à 90 % |

## Format de `base.jsonl`

Un message par ligne :

```json
{"id": 1, "registre": "formel", "relation": "entreprise", "theme": "colis non livré",
 "cible": "net", "situation": "…", "provenance": "généré par LLM", "split": "entrainement",
 "phrases": [{"texte": "…",
              "annotations": {"opus": {"criteres": {"B3": 2}, "atouts": {}, "incertain": [], "propos_rapporte": false},
                              "sonnet": {"criteres": {"B3": 1, "C1": 1}, "atouts": {}, "incertain": [], "propos_rapporte": false}},
              "consensus": {"criteres": {"B3": 1}, "atouts": {}},
              "accord": false, "a_relire": true}],
 "indicateurs": {"opus": {"I1": 1}, "sonnet": {}, "consensus": {}}}
```

- `cible` : le type de difficulté demandé au rédacteur (sans problème, léger, net, fort, sous-affirmation). Les annotateurs ne le voient pas. Il sert de contrôle, jamais d'étiquette.
- `consensus` : codes présents chez les deux annotateurs, à la gravité la plus basse (règle 7 du guide).
- `a_relire` : les deux annotateurs n'ont pas les mêmes critères ou atouts. Ces phrases seront proposées en priorité à la relecture.
- `split` : entraînement, validation ou test, tiré par message (80/10/10, graine fixe). Aucun message n'est coupé entre deux jeux.

## Reproduire une version

```powershell
python -m outils.plan_generation 300 2026 donnees/v0/plan.json
```

Puis, pour chaque tranche, un rédacteur LLM écrit `messages-<tranche>.json` sans lire la taxonomie ; deux annotateurs LLM écrivent `annotations-<modèle>-<tranche>.json` à partir d'une copie sans `cible` ni `theme` ; enfin :

```powershell
python -m outils.fusion_annotations donnees/v0
```

Les consignes données aux rédacteurs et aux annotateurs sont résumées dans le README de chaque version.

## Relectures

Les propositions des visiteurs arrivent par la page Contribuer. Celles qui sont acceptées s'exportent dans `v1/relectures.jsonl` (voir [l'installation](../deploy/README.md)). `python -m outils.extraire_base` met alors la page à jour. Le test gelé n'est jamais montré.

## Phrases proposées

Les phrases envoyées depuis la page « Proposer une phrase » n'entrent pas dans ces fichiers. Une fois modérées, elles paraissent sur la page. Elles ne serviront à l'entraînement qu'après annotation et mesure, comme les autres.

## Licence

Les messages de `v0` et `v1`, leurs annotations et les relectures sont sous licence [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.fr) (décision du 23 décembre 2026). Le corpus de 2021 n'est ni publié ni couvert par cette licence.
