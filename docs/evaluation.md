# Comment savoir si une remarque aide ?

Le prototype distingue la détection d’un passage, l’utilité de la remarque proposée et la décision finale de l’auteur. La note historique ne mesure pas à elle seule l’utilité d’un conseil.

## 1. Corpus humain

Le [contrôle de reprise](reprise.md) sert de point de départ. Examiner les désaccords sans effacer les annotations initiales. Grouper les traductions, citations, phrases quasi identiques et variantes d’une même conversation. Si l’information existe, tenir compte des auteurs. Affecter les groupes entiers à l’entraînement, la validation ou au test avant la génération. Conserver un manifeste privé versionné et vérifier l’absence de chevauchement.

Geler un test humain de formulations neutres, demandes fermes, reproches, généralisations, propos rapportés, ironie et langage familier. Faire annoter indépendamment par deux lecteurs un sous-ensemble de cas difficiles : les cas difficiles et les paires de fermeté de la [taxonomie](taxonomie.md) en forment le noyau, élargi à une centaine de variantes écrites par des personnes. Aucune variante n’en est générée pour l’entraînement, et les résultats sur ce sous-ensemble sont publiés à part. Distinguer « utile de relever », « laisser tel quel » et « contexte insuffisant ». Conserver les désaccords. Dans le démonstrateur, ce test est d’abord annoté par deux LLM ; les relectures humaines viennent ensuite de l’outil collaboratif, et le test gelé est relu en priorité. Les résultats publiés disent quelle part du test a été relue par des personnes. Les [six cas fictifs](../tests/cas-fr.json) sont des tests de conception, pas une mesure de généralisation.

## 2. Les données synthétiques aident-elles ?

Comparer avec le même prétraitement, modèle compact, budget d’apprentissage et plusieurs graines fixes.

| Lot | Variation |
|---|---|
| A | Données humaines seules |
| B | Même corpus avec suréchantillonnage des catégories rares |
| C | Données humaines plus variantes synthétiques validées |

Générer des exemples fictifs à partir de catégories et de consignes revues. Ne jamais transmettre un brouillon utilisateur, le jeu de test ou des conversations historiques. Produire des paires minimales, par exemple une généralisation accusatoire et une indication d’horaire partageant le mot « toujours ». Documenter modèle, version, paramètres, consigne, coût, origine et décision de relecture. Écarter doublons et voisins du test sans utiliser ses étiquettes. Faire vérifier les catégories par des humains.

Régler les seuils sur validation à un taux de fausses alertes comparable. Mesurer précision, rappel et F1 par catégorie, abstention et fausses alertes sur demandes fermes et phrases neutres. Pour la régression historique, calculer séparément l’erreur absolue moyenne en points sur 5. Documenter les tailles de chaque groupe et les écarts entre graines. Si C ne fait pas mieux que B, ne pas maintenir la génération par défaut.

## 3. Quels conseils conserver ?

Comparer d’abord un score appris directement, un score composite calculé à partir des critères et leur combinaison sur les mêmes phrases, avec le même répertoire de catégories et de conseils et à taux de fausses alertes comparable. Mesurer la part des passages pertinents qui reçoivent une catégorie juste et un conseil jugé utile par les lecteurs. Compter aussi les interventions inutiles et les occasions manquées. Cette comparaison doit permettre de juger l’aide locale indépendamment du recours à un service externe.

Sur des passages fictifs fixes, comparer le résultat local, catégories et conseils, et les réponses de deux LLM avec le même contexte et la même limite de sortie. Conserver aussi une option « aucun conseil ». Masquer la provenance, randomiser l’ordre et autoriser les égalités. Faire noter l’utilité, la fidélité à l’intention, la présence de jugement, les intentions inventées et les réécritures imposées. Mesurer le taux de préférence et le coût par conseil utile, avec numérateurs et dénominateurs. Signaler les cas où aucun conseil ne convient.

Un essai volontaire en ligne mesure une autre chose. Les personnes qui demandent un avis distant ont fait un choix. Leurs votes ne suffisent pas à établir la supériorité du LLM. Conserver les résultats du pilote séparément, sans reconstruire les messages.

## 4. Mesures techniques et publication

- Rejouer une séquence fixe de saisie et de corrections dans l’éditeur, analyse désactivée puis activée. Répéter à luminosité et conditions réseau constantes. Mesurer l’énergie consommée sur l’appareil en joules par séance, publier l’instrument utilisé, la dispersion et l’écart entre les deux modes. Séparer premier chargement et modèle en cache. Si seules les durées sont disponibles, indiquer que l’énergie reste inconnue. Une mesure sur l’appareil exclut les centres de données des fournisseurs.

- Sur un téléphone modeste et un ordinateur, mesurer poids transféré à froid et à chaud, mémoire, durée du premier chargement et latences p50/p95. Vérifier la parité entre l’inférence locale et la référence sur des phrases fictives.
- Pour un scénario de rédaction identique, compter les recalculs et appels réseau. Comparer local seul, LLM à la demande et une référence théorique d’appel par phrase. Donner le coût initial d’augmentation, les jetons et le coût marginal. Éviter toute conclusion carbone sans mesure adaptée.
- À chaque modification, rejouer les cas difficiles. Conserver version du corpus, empreinte du modèle, seuil, version de la consigne, résultats et causes des écarts. Tester à part la variabilité de nouveaux appels externes.
- Présenter publiquement hypothèse, protocole, effectifs, résultats, exemple d’échec et décision. Les résultats restent à mesurer. Publier uniquement les éléments dont les droits de diffusion sont établis.

## Banc commun des modes

La page propose plusieurs modes de relecture. Après tout changement d'un modèle, d'un réglage ou du calcul, relancer `python -m entrainement.banc mesurer` : qualité et vitesse de chaque mode, sur les mêmes phrases. `tests/test_banc.py` refuse un banc périmé. Ce banc sert à voir un recul ; l'adoption demande toujours un contrôle neuf. Voir [la règle](superpowers/specs/2026-12-31-deux-vitesses-design.md).
