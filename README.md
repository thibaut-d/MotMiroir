# MotMiroir

**Un mot de recul avant d'envoyer**

MotMiroir est un projet de recherche sur la relecture des messages difficiles. L’idée est de montrer à l’auteur les passages qui pourraient être compris autrement qu’il ne le souhaite. L’auteur garde ses mots, choisit les remarques utiles et décide lui-même de ses modifications.

> « Tu ignores toujours mes messages. »
>
> Sur **toujours**, MotMiroir pourrait demander « Est-ce un message précis qui t’a manqué ? Une date ou un exemple aiderait-il à expliquer ce que tu attends ? »

**État du projet** — Reprise des archives et conception. Cet exemple illustre le comportement visé. L’application Web et le service de conseils restent à développer.

## À explorer

- [Cahier des charges](docs/cahier-des-charges.md) · parcours, architecture, retours, sobriété et critères de réception.
- [Expériences](docs/evaluation.md) · tester l’augmentation des données, comparer les conseils et publier les limites.
- [Reprise des travaux historiques](docs/reprise.md) · code, modèles, schéma du corpus et ressources à examiner.
- [Premiers cas de test](tests/cas-fr.json) · exemples fictifs, avec des cas où il vaut mieux se taire.

## Reproduire le premier contrôle

Avec Python 3.10 ou plus récent, sans paquet supplémentaire, depuis ce dossier sous Windows ou avec `python3` sous Linux et macOS :

```sh
python outils/audit_corpus.py --demo
python outils/audit_corpus.py
python -m unittest discover -s tests
```

La première commande utilise des phrases fictives. La deuxième lit le CSV historique local ou accepte son chemin en argument. Elle affiche des décomptes et une empreinte sans reproduire les phrases. Un nouveau clone sans les archives suffit pour la démo et les tests.

## Confidentialité

Le corpus, les historiques Git d’origine, les documents de travail et les poids sont conservés à part dans `archives-locales/`, exclu de Git. Les travaux antérieurs impliquent plusieurs contributeurs. La publication éventuelle de chaque élément dépend de ses droits de réutilisation. Aucun message d’utilisateur n’est nécessaire pour participer à la conception.
