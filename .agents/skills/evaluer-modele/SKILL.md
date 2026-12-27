---
name: evaluer-modele
description: Comparer deux versions du modèle de MotMiroir, contrôler les régressions et préparer une décision d’adoption.
---

# Évaluer une évolution du modèle

1. Lire [le protocole](../../../docs/evaluation.md) et la [dernière décision](../../../docs/todo.md). Fixer la référence, la population, les seuils et les critères avant de comparer.
2. Vérifier la séparation des groupes de phrases apparentées. Un contrôle déjà consulté peut servir à la régression. Réserver des groupes inédits pour la décision finale.
3. Comparer les mêmes entrées et le même réglage de destinataire. Ventiler les faux positifs, les problèmes manqués et les raisons ajoutées à tort par catégorie et longueur. Donner les effectifs et les dénominateurs. Examiner aussi les cas anodins.
4. Suivre la [chaîne de calcul](../../../docs/architecture.md) jusqu’au navigateur. Distinguer parité des prédictions, seuil de couleur et choix des explications. Relever les tests exécutés et les vérifications manquantes.
5. Restituer les gains, les reculs et les critères manqués. Si le porteur accepte une exception, conserver son périmètre et sa date. Une exception passée ne modifie pas les critères du prochain essai.
