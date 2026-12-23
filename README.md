# MotMiroir

**Un mot de recul avant d'envoyer**

MotMiroir aide à écrire en français dans des situations potentiellement difficiles : désaccord, reproche, limite à poser, message délicat à un proche ou à un collègue. **Jusqu’où peut-on aider avec très peu d’énergie, directement dans le navigateur, et que peut ajouter un grand modèle de langage ?** L’auteur garde ses mots, choisit les remarques utiles et décide lui-même de ses modifications.

> « Tu ignores toujours mes messages. »
>
> MotMiroir colore cette phrase en rouge. Au clic, il indique par exemple « Généralisation » et « Reproche », avec un conseil pour chacun : décrire une situation précise plutôt que « toujours », dire ce que l’on ressent et ce dont on a besoin.

### Deux IA, deux niveaux d’aide

1. **Relire en local, sans compte ni clé.** Une petite IA embarquée dans le navigateur attribue un score à chaque phrase. Les phrases potentiellement problématiques sont colorées en nuances de rouge selon ce score. En cliquant sur une phrase, l’auteur voit le ou les critères repérés, par exemple une généralisation ou une menace, et un conseil générique pour chacun. Le brouillon reste sur l’appareil.
2. **Aller plus loin avec un LLM.** L’auteur peut activer le grand modèle de langage de son choix, chez OpenAI, Gemini, Mistral ou Anthropic, et voir ce qu’il apporte de plus que l’IA locale. Il utilise sa propre clé API, qui va directement au fournisseur sans passer par le serveur de MotMiroir. Pour la démonstration, le projet finance aussi quelques appels, limités par utilisateur et par mois ainsi que par un budget mensuel global. Chaque envoi est confirmé par l’auteur.

MotMiroir n’est pas une application de communication non violente (CNV). Le projet historique en partait. La refonte s’appuie sur plusieurs approches de la communication interpersonnelle et des compétences psychosociales, et remet en question le cadre initial là où les connaissances le justifient.

**État du projet** — Refonte du projet historique. Ces parcours décrivent la cible. La [taxonomie des critères](docs/taxonomie.md) est rédigée et révisée une fois ; une [base de 600 messages](donnees/v1/README.md) est annotée par LLM et un [modèle léger](entrainement/README.md) tourne dans une démo locale. Le site explique le modèle dans un mini-cours, montre les règles d’annotation et reçoit des propositions sur la base. L’utilité des remarques, la consommation d’énergie et l’apport du LLM restent à mesurer.

## À explorer

- [Cahier des charges](docs/cahier-des-charges.md) · positionnement, parcours, architecture, retours, sobriété et critères de réception.
- [Expériences](docs/evaluation.md) · tester l’augmentation des données, comparer les conseils et publier les limites.
- [Corpus de connaissances](docs/connaissances/README.md) · 26 fiches sourcées sur la CNV, les approches voisines et les compétences psychosociales, et une [synthèse](docs/connaissances/synthese.md) qui propose des catégories candidates.
- [Reprise des travaux historiques](docs/reprise.md) · code, modèles, schéma du corpus et ressources à examiner.
- [Base d'apprentissage](donnees/README.md) · 600 messages annotés deux fois par LLM (base v1), avec accord et ciblage des critères rares.
- [Modèle léger](entrainement/README.md) · sac de mots dans le navigateur (753 Ko, 0,4 ms par phrase), ses résultats, ses erreurs et la [démo locale](app/index.html).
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
