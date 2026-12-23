# Enrichir le vocabulaire de la base

Demandé par le porteur le 23 décembre 2026 : environ 6 000 mots, c'est trop peu. Écrit avant la rédaction des phrases.

## Constat

Le modèle en ligne garde 5 910 mots. 5 191 autres n'ont été vus qu'une fois et sont ignorés. Sur les 5 000 mots français les plus courants, il en connaît 2 738. Beaucoup d'absents ne serviraient à rien (noms propres, termes encyclopédiques) : la cible est le vocabulaire des messages, pas un nombre.

## Données

- **Apprentissage** : dix rédacteurs, 300 phrases chacun, moitié blessantes, moitié anodines. Mots choisis dans 10 081 candidats (vus une fois, ou parmi les 12 000 plus courants et absents), chacun employé des deux côtés.
- **Mesure** et **contrôle neuf** : deux autres rédacteurs, 200 phrases chacun, sans la liste.
- [Consignes](../../../donnees/v1/complement/vocabulaire/consignes.md). Les listes de mots, tirées en partie du corpus de 2021, restent hors de Git.
- **Annotation** : toutes les phrases, à l'aveugle, par un autre LLM que celui des rédacteurs. Écartées : statut contredit par l'annotation, doublons, phrases proches d'une phrase réservée. Les critères annotés servent à toutes les têtes, sauf les codes notés incertains, ignorés pour leur tête et leur famille.

## Variantes

Celle en ligne plus ces phrases, réunies à l'ajout, mesurées telles que livrées.

| Variante | Poids total du corpus de 2021 | Poids total de l'ajout |
|---|---|---|
| `N+llm+ajout-k` | 0,5 fois la base | 1,6 fois la base (chaque phrase pèse comme aujourd'hui) |
| `N+llm+ajout-l` | 0,5 fois la base | 1 fois la base |

## Règle

Face au modèle en ligne, seuil de 50 % inchangé :

1. objectif, −0,01 au plus bas en moyenne sur les 25 plis ;
2. fausses alertes, +1 point au plus sur les plis ;
3. par type, 2 points de perte au plus (5 pour les petits groupes), face au modèle en ligne et à la version 2 ;
4. sur chacun des deux anciens jeux de mesure : pas moins de phrases à problème repérées au total, pas plus d'anodines colorées, aucun type ne perd plus d'une phrase ;
5. sur le nouveau jeu : au moins 3 points de phrases à problème repérées en plus sans anodine colorée de plus, ou au moins 5 points d'anodines colorées en moins sans phrase repérée de moins ;
6. contrôle neuf, ouvert une fois pour la meilleure en objectif parmi celles qui remplissent 1 à 5 : pas moins de phrases à problème repérées, pas plus d'anodines colorées ;
7. 1,5 Mo compressé au plus.

Si tout est rempli, le modèle est proposé au porteur, qui décide de sa mise en ligne. Sinon, le modèle en ligne reste.

**Limites.** Phrases écrites par des LLM. Les plis et les deux anciens jeux ont déjà servi à plusieurs essais.
