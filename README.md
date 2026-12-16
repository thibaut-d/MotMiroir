# MotMiroir

**Un mot de recul avant d'envoyer**

MotMiroir est un démonstrateur de relecture en français. **Jusqu’où peut-on aider à relire un message difficile avec très peu d’énergie, directement dans le navigateur ?** L’auteur garde ses mots, choisit les remarques utiles et décide lui-même de ses modifications.

> « Tu ignores toujours mes messages. »
>
> En soulignant cette phrase, MotMiroir pourrait demander « Quel message précis est resté sans réponse ? »

### Deux niveaux d’aide

1. **Relire en local, sans compte ni clé.** Un petit régresseur estime un score par phrase. Un classifieur repère le type de difficulté possible. Ensemble, ils permettent de proposer une question préparée à l’avance ou de s’abstenir. Le brouillon reste sur l’appareil.
2. **Demander un second avis.** Pour approfondir une remarque, l’auteur peut choisir un extrait et confirmer son envoi à OpenAI, Gemini, Mistral ou Anthropic. Le projet peut financer quelques appels dans la limite d’un budget mensuel global et d’un quota par adresse IP. L’auteur peut aussi utiliser sa propre clé API, y compris après épuisement du quota. Lui seul décide de la conserver dans son navigateur. Elle va directement au fournisseur choisi, sans passer par le serveur de MotMiroir.

**État du projet** — Reprise des archives et conception. Ces parcours décrivent la cible. L’application Web et le service de conseils restent à développer. L’utilité des remarques, la consommation d’énergie et l’apport du second avis restent à mesurer.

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

Le corpus, les historiques Git d’origine, les documents de travail et les poids sont conservés à part dans `archives-locales/`, exclu de Git. L’auteur de MotMiroir a rédigé les documents de conception et les annotations, avec des apports de psychologues. Les questions et les contenus pédagogiques seront réécrits plutôt que repris. L’ancien nom, ses visuels et le code d’autres contributeurs ne sont pas réutilisés tels quels. Voir les [droits de réutilisation](docs/reprise.md#droits-de-réutilisation). Aucun message d’utilisateur n’est nécessaire pour participer à la conception.
