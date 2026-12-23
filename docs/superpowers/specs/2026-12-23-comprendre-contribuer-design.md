# Comprendre et contribuer : conception

Approuvée par le porteur le 23 décembre 2026.

**But.** Le site suit la maquette de messagerie et s'adresse aux visiteurs venus de LinkedIn. Ils essaient l'outil, comprennent le modèle dans ses grands principes, lisent les règles d'annotation et proposent des corrections à la base.

## Le site

Trois onglets : **Relire** (inchangé), **Comprendre** (remplace « Coulisses »), **Contribuer**.

- **Comprendre** : un schéma du modèle, puis un mini-cours en six étapes calculé en direct par le vrai modèle, sur des phrases proposées ou celle du visiteur. Puis les résultats et les limites. Le détail reste dans `methode.html`.
- **Contribuer** : une phrase à la fois, dans son message, avec l'annotation actuelle. Le visiteur est d'accord, propose un autre classement (critères et atouts, gravité 1 à 3) ou laisse une remarque. Pseudonyme facultatif, pas de compte.
- **Règles** (`regles.html`) : tirées de `docs/taxonomie.md` par un script, sans les renvois bibliographiques ni les décisions internes.

## La revue

- **Phrases** : les 540 messages hors test. Le test gelé n'est ni affiché ni accepté par le serveur. Les phrases où les deux annotateurs divergent passent d'abord, dans un ordre tiré au sort par visite pour répartir les relectures.
- **Stockage** : une base SQLite `propositions.sqlite`, à côté de celle des quotas. Une transaction courte par écriture. Copie quotidienne, sept gardées.
- **Une proposition est privée** jusqu'à la décision du porteur. Elle garde une copie de la phrase et de l'annotation contestée. Une décision ne se change pas.
- **Aucune adresse IP n'est enregistrée**, même sous forme d'empreinte. La cadence est limitée en mémoire.
- **Après douze mois**, le pseudonyme et la remarque d'une proposition non acceptée sont effacés.
- **Modération** en ligne de commande dans le conteneur (`python -m serveur.relecture`), comme les retours de Seedwy. Aucune page d'administration.
- **Retour dans la base** : les propositions acceptées s'exportent vers `donnees/v1/relectures.jsonl`. La page les affiche à la publication suivante. L'annotation d'origine n'est jamais écrasée, et le modèle n'est pas réentraîné automatiquement.
- **Licence** : CC BY 4.0 pour la base et les contributions, annoncée au-dessus du bouton d'envoi.

## Approches

1. **SQLite séparée et modération en ligne de commande : retenue.** Peu d'écritures, déjà employée ici et sur Seedwy.
2. GitHub : obligerait à créer un compte.
3. Formulaire de contact : ni historique ni champs contrôlés.
4. Page d'administration : un mot de passe et une surface d'attaque de plus.

## Hors périmètre

Réentraînement à partir des relectures, mesure de l'accord humain, relecture des indicateurs de message (I1 à I4), mise en ligne.
