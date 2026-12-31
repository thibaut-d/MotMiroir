# Relecture à deux vitesses et préférences

Décision du porteur, le 31 décembre 2026 : garder et entretenir les deux modèles et leurs mesures de vitesse et de qualité, expliquer le système dans une page de préférences, et y laisser choisir le mode. Modèle retenu et réserves : [sens des mots](2026-12-30-sens-des-mots-design.md).

## Modes

| Identifiant | Couleur | Raisons | Avant le chargement |
|---|---|---|---|
| `deux-vitesses` (par défaut) | modèle de langue + ½ sac de mots | sac de mots | sac de mots seul |
| `rapide` | sac de mots | sac de mots | sans objet |
| `langue` | modèle de langue | modèle de langue | rien, l'attente est annoncée |

- Les listes d'insultes et d'éloges servent dans les trois modes. Celle d'éloges s'appuie sur quelques poids du sac de mots.
- Si le modèle de langue ne se charge pas, le sac de mots prend le relais et la page le dit.
- Sans choix du visiteur, l'économie de données du navigateur donne le mode `rapide`. Un choix explicite l'emporte.
- Le choix est gardé dans le navigateur (`localStorage`), jamais envoyé. Un onglet déjà ouvert suit le changement.
- Mode `langue`, seuils réglés sur des jeux déjà ouverts : couleur à mi-chemin comme pour `deux-vitesses`, raisons avec un seuil unique qui en affiche autant que le sac de mots sur la base de référence. Il n'a jamais été jugé sur un contrôle neuf qui lui soit propre.

## Ajouter un modèle expérimental

1. Une ligne dans `app/modes.js`, avec `experimental: true`.
2. Son calcul dans `app/` et le même en Python, dans `modes()` de `entrainement/banc.py`.
3. Relancer le banc. Il refuse de s'écrire si Python et JavaScript ne répondent pas pareil.

Il ne devient le mode par défaut qu'après un contrôle neuf et une décision du porteur.

## Banc commun

`python -m entrainement.banc mesurer` mesure chaque mode sur les mêmes phrases : bases de référence et phrases longues, avec et sans destinataire, français parlé, saisies déjà vues, contrôle 9, puis vitesse et taille du code servi. Il écrit `entrainement/banc.json` et `app/banc.js`, que la page Préférences affiche.

`tests/test_banc.py` échoue si un modèle, un réglage ou le calcul a changé depuis la dernière mesure. Ces jeux sont déjà ouverts : le banc montre un recul, il ne prouve pas un progrès.

## Fichiers hors de Git

Le modèle et son moteur (43 Mo) s'installent avec `outils/preparer_langue.py`, qui contrôle leurs empreintes. `outils/preparer_site.py` refuse de préparer le site sans eux. L'original est dans `archives-locales/langue/`, sur le poste du porteur. Une copie de la version de travail est sur le serveur, dans `/srv/backups/motmiroir/langue-12-6-1/`, hors du site.

## Résultats du 31 décembre 2026

Sans destinataire précisé ; détail dans `entrainement/banc.json`.

| | `deux-vitesses` | `rapide` | `langue` |
|---|---|---|---|
| Contrôle 9 : innocentes colorées à tort, sur 297 | 67 | 86 | 66 |
| Contrôle 9 : désagréables colorées, sur 292 | 262 | 262 | 252 |
| Référence : problèmes repérés, sur 1 096 | 971 | 938 | 946 |
| Référence : bien nommés, sur 1 096 | 695 | 684 | 342 |
| Référence : anodines colorées, sur 1 244 | 105 | 200 | 102 |
| À télécharger, compressé | 21,9 Mo | 1,6 Mo | 21,9 Mo |

- **Égalité :** aucune réponse différente entre Python et JavaScript, dans les trois modes, sur 300 phrases.
- **Raisons du mode `langue` :** il note très bas les critères rares, donc il en nomme deux fois moins bien. Un seuil par critère, calé sur le nombre de raisons du sac de mots, monte seulement à 387 : écarté, pour garder un seul seuil.
- **Vitesse :** médiane de 89 ms et 95e centile de 252 ms, sur une machine saturée par d'autres calculs. La veille, 48 et 132 ms. À refaire au calme avec `python -m entrainement.banc vitesse`.
