# Travailler sur MotMiroir

L’auteur garde la main sur son texte. Distinguer une alerte, la pertinence du conseil et la décision de réécrire. Commencer par `git status --short`, la demande et [le travail ouvert](docs/todo.md). Préserver les fichiers des autres sessions.

## Choisir le contexte

| Question | Où vérifier |
| --- | --- |
| Que promet le produit ? | [Cahier des charges](docs/cahier-des-charges.md), [taxonomie](docs/taxonomie.md) et décision correspondante dans [les spécifications](docs/superpowers/specs/) |
| Comment une phrase devient-elle une alerte ? | [Carte du système](docs/architecture.md), prétraitement, inférence puis affichage |
| Faut-il retenir un modèle ? | [Protocole](docs/evaluation.md) et [revue du modèle](.agents/skills/evaluer-modele/SKILL.md) |
| Peut-on réutiliser un élément historique ? | [Provenance et droits](docs/reprise.md) et [confidentialité](README.md#confidentialité) |

Le document [sur le score](docs/score.md) est une proposition. Pour reprendre un plan, contrôler que ses prérequis existent et distinguer décision du porteur, hypothèse et mesure. Écrire dans le suivi existant, sans créer un second TODO à la racine.

## Vérifier et transmettre

- Lire le test du comportement visé. Depuis la racine, `python -m unittest discover -s tests` couvre la suite. La démonstration `python outils/audit_corpus.py --demo` utilise des phrases fictives.
- Ne pas copier de message utilisateur, de clé ni de contenu des archives dans une conversation, un rapport ou un jeu de tests. Utiliser des exemples inventés. Distinguer calcul local et envoi à un fournisseur.
- Pour une revue seule, restituer preuves et limites sans écrire de fichiers. Pour une modification, relever le résultat des contrôles, le prochain geste et les incertitudes. Distinguer modèle évalué, adopté et effectivement déployé. Ne déduire aucune autorisation de déploiement d’une décision antérieure.
