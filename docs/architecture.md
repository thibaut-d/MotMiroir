# De la phrase au conseil

[Consignes](../AGENTS.md) · [Travail ouvert](todo.md) · [Évaluation](evaluation.md)

| Responsabilité | Sources à suivre | Vérification |
| --- | --- | --- |
| Définir les problèmes que l’on cherche à repérer | [Taxonomie](taxonomie.md), [cahier des charges](cahier-des-charges.md) | Comparer un cas signalé et une phrase proche qui doit rester neutre. |
| Transformer le texte | [Python](../entrainement/pretraitement.py) et [navigateur](../app/modele.js) | [Prétraitement](../tests/test_pretraitement.py) puis [parité](../tests/test_parite_js.py) |
| Produire et interpréter les sorties | [Entraînement](../entrainement/entrainer.py), [calibrage](../entrainement/calibrage.py), [inférence](../entrainement/inference.py) | [Calibrage](../tests/test_calibrage.py) et [inférence](../tests/test_inference.py) |
| Rattraper les insultes que le modèle ne connaît pas, après l’inférence | [Règle](../entrainement/injures.py), [liste](../entrainement/injures.json) et [navigateur](../app/modele.js) | [Injures](../tests/test_injures.py) et [seuil sans destinataire](../tests/test_seuil.py) |
| Lever l’alerte sur un compliment court, après l’inférence | [Règle](../entrainement/eloges.py), [liste](../entrainement/eloges.json) et [navigateur](../app/modele.js) | [Éloges](../tests/test_eloges.py) |
| Relire la phrase entière, corriger la couleur et les raisons, dans un processus séparé | [Modèle de langue](../entrainement/langue.py), [export du modèle français](../entrainement/langue_francaise.py), [navigateur](../app/langue/client.js) | [Mélange](../tests/test_langue.py) et [découpage](../tests/test_langue_js.py) |
| Choisir qui relit et comparer les modes | [Modes](../app/modes.js), [préférences](../app/preferences.html), [banc commun](../entrainement/banc.py), [règle](superpowers/specs/2026-12-31-deux-vitesses-design.md) | [Banc à jour](../tests/test_banc.py) et [modes](../tests/navigateur/modes-essais.js) |
| Présenter une remarque et permettre sa révision | [Avis](../app/avis.js), [éditeur](../app/editeur.js), [page](../app/page.js) | [Avis](../tests/test_avis_js.py) et [éditeur](../tests/test_editeur_js.py) |
| Examiner une demande d’aide distante | [Consigne](../serveur/consigne.py), [fournisseurs](../serveur/fournisseurs.py) | [Service](../tests/test_service.py) et [fournisseurs](../tests/test_fournisseurs.py) avec réponses simulées |

Pour un écart navigateur/Python, retrouver la première divergence avant de recalibrer. Contrôler successivement les entrées, les transformations, le modèle chargé, les seuils et le rendu. Un changement de sélection des conseils peut changer le résultat visible à prédiction identique.
