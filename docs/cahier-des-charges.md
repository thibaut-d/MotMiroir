# MotMiroir — Cahier des charges

**Un mot de recul avant d'envoyer**

Cadrage du 14 décembre 2026, refondu le 17 décembre 2026. Le démonstrateur aide à écrire en français dans des situations potentiellement difficiles. Il doit permettre d’évaluer ce qu’un petit régresseur et un classifieur exécutés dans le navigateur apportent, à faible consommation d’énergie. Il montre ensuite ce qu’un LLM choisi par l’auteur peut faire de plus. Le logiciel, ses choix d’architecture et ses expériences ont vocation à être présentés ouvertement. Les archives restent privées. L’ancien nom, ses visuels et le code d’autres contributeurs ne sont pas repris tels quels.

## 0. Positionnement

Le projet historique était une application de communication non violente (CNV). MotMiroir en est une refonte. Son objet est l’écriture dans les situations potentiellement difficiles, pas l’apprentissage d’une méthode. La CNV reste une source majeure, mais elle n’est plus le cadre unique. Les catégories de problèmes, l’échelle du score et les conseils s’appuient sur plusieurs approches de la communication interpersonnelle et des compétences psychosociales. Un corpus de connaissances sourcé documente ces approches, leurs apports, leurs limites et les preuves disponibles. Il sert à remettre en question le cadre historique avant chaque décision de conception. Les annotations historiques restent un point de départ à réviser, pas une référence.

## 1. Expérience attendue

**Accueil proposé**

> Un message délicat à écrire ? Écrivez-le ici. Les phrases colorées en rouge méritent peut-être une relecture. Cliquez dessus pour voir pourquoi et un conseil. Vous choisissez ce que vous voulez changer.
>
> Deux petits modèles analysent vos phrases sur cet appareil, sans compte ni clé. Pour aller plus loin, vous pouvez demander l’avis d’un LLM de votre choix. Avant tout envoi, vous verrez l’extrait, le fournisseur et qui paie l’appel.

1. Ouvrir une page sans compte, choisir un exemple fictif ou écrire dans une zone de texte. Montrer la taille du modèle avant le premier téléchargement. La saisie et la copie restent disponibles pendant le chargement.
2. Après une pause, analyser uniquement les phrases modifiées. Préserver le curseur, les accents et les sauts de ligne. Associer chaque réponse à la révision analysée, ignorer une réponse devenue obsolète.
3. Colorer chaque phrase au-dessus du seuil d’intervention dans une nuance de rouge d’autant plus soutenue que le score est élevé. Les phrases sous le seuil restent sans couleur. Le niveau doit rester perceptible sans couleur, par exemple par l’épaisseur du soulignement et dans la liste accessible aux lecteurs d’écran.
4. Au clic ou au clavier, ouvrir une seule carte à la fois. Elle affiche la ou les catégories de problème retenues par le classifieur et un conseil générique pour chacune. Les catégories qualifient la phrase, jamais la personne. L’auteur peut modifier, ignorer, copier son texte ou tout effacer. Aucune note globale du message, aucune réécriture automatique, aucun envoi à un destinataire.
5. Une limite clairement posée peut rester ferme. Si le contexte manque, que le passage cite quelqu’un ou que le modèle hésite, préférer le silence. Une phrase colorée sans catégorie suffisamment sûre affiche un conseil général de relecture plutôt qu’une catégorie incertaine. Un modèle entraîné au niveau phrase souligne la phrase entière tant que la localisation des mots n’a pas été validée.
6. La carte propose un retour volontaire et un bouton distinct pour demander l’avis du LLM. Les deux sont indépendants. Une panne réseau laisse l’éditeur et le modèle déjà chargé fonctionnels.

## 2. Architecture proposée

```text
Hors ligne   Corpus humain → séparation par groupes → augmentation du train
             → révision humaine → entraînement → modèle compact + vocabulaire

Connaissances Approches documentées et sourcées → catégories, échelle, conseils
Navigateur   Éditeur → phrases modifiées → Web Worker → régresseur → nuance de rouge
                                                     → classifieur → catégories + conseils
LLM          Extrait confirmé avec budget projet → relais plafonné → fournisseur
             Extrait confirmé avec clé personnelle → fournisseur directement
Retours      Vote volontaire → compteurs agrégés du projet
```

**Application statique.** Poids, polices, scripts et vocabulaire de même origine. Tester d’abord la référence historique à n-grammes et une petite tête de classification. Vérifier la parité entre Python et le navigateur sur des exemples fictifs avant de choisir l’export. Comparer WASM et une implémentation plus simple selon la compatibilité, le poids et la latence. Versionner ensemble le prétraitement, le vocabulaire, le modèle, les seuils et les conseils. Mettre en cache ces seuls éléments. Ne pas conserver les brouillons après fermeture.

**IA locale.** Le régresseur attribue à chaque phrase un score de difficulté potentielle. Il détermine si la phrase est colorée et la nuance de rouge. Il part de la note historique de non-violence de 0 à 5, dont la définition sera revue à la lumière du corpus de connaissances. Le classifieur multi-étiquettes attribue à la phrase une ou plusieurs catégories de problème, par exemple une généralisation, un reproche ou une intention prêtée à autrui. La liste des catégories reste à définir à partir de plusieurs approches. Les étiquettes historiques `tips` servent de point de départ. Calibrer les seuils sur validation. En cas d’incertitude, s’abstenir. Rédiger un conseil générique, court et relu par des personnes pour chaque catégorie, sans reprendre telles quelles les formulations historiques. Supprimer les répétitions.

**Retours.** Choix « Utile », « Hors sujet », « Trop intrusif », « Je préfère ma formulation » et « Il manque un conseil ». Avant l’envoi, afficher les seuls champs admis, à savoir version, catégorie, type de conseil et vote. Valider ces valeurs côté serveur avec des listes fermées. Rejeter les champs supplémentaires. Agréger sans enregistrer le texte, sa signature, la réponse, la clé ou un identifiant persistant du rédacteur. Désactiver la journalisation des corps de requêtes. Prévoir un canal séparé pour le signalement de bugs sur exemple fictif.

## 3. LLM facultatif

Désactivé par défaut. Il montre ce qu’un LLM choisi par l’auteur peut faire de plus que l’IA locale, sur la même phrase ou le même extrait. Sur action explicite, afficher l’extrait exact, le fournisseur, le mode de paiement et l’information que le texte quitte l’appareil. Permettre de réduire ou masquer l’extrait avant confirmation. N’envoyer aucune autre phrase. Traiter le texte sélectionné comme du contenu à lire. Transmettre au LLM les catégories et le score locaux pour qu’il les confirme, les nuance ou les complète. Demander une remarque courte, restituer du texte brut et ne jamais remplacer le brouillon. Afficher la réponse à côté du résultat local.

| Mode | Fonctionnement et limites |
|---|---|
| Local | Aucun appel de génération. Sans clé ni compte. |
| Budget du projet | Pour la démonstration. Clés exclusivement côté serveur. Appliquer ensemble un plafond mensuel global en euros, partagé entre fournisseurs, et un quota mensuel d’appels par utilisateur. Sans compte, l’utilisateur est approché par l’empreinte de son adresse IP. Limiter aussi la fréquence et les tailles d’extrait et de réponse. |
| Clé personnelle | À la charge de l’auteur, accessible dès le départ. Appel direct depuis son navigateur au fournisseur sélectionné. Aucun transit ni stockage de cette clé sur les serveurs de MotMiroir. |

**Fournisseurs visés.** OpenAI, Google Gemini, Mistral et Anthropic. Vérifier pour chacun la possibilité d’un appel direct depuis le navigateur avant d’activer le mode personnel. Si ce trajet est indisponible, l’indiquer sans proposer de transmettre la clé au relais.

**Gestion par l’auteur.** Par défaut, garder la clé en mémoire jusqu’à la fermeture de l’onglet. Proposer « Mémoriser dans ce navigateur » sur choix explicite, en expliquant que le code exécuté par la page peut alors lire la clé. Recommander une clé dédiée plafonnée. « Oublier ma clé » efface la copie locale et la valeur en mémoire. Exclure les clés des URL, journaux, rapports d’erreur et votes.

**Contrôle du budget partagé.** Réserver en une opération le coût maximal et une unité du quota IP avant l’appel. Régulariser selon l’usage et éviter les doubles débits sur répétition. Bloquer l’appel si le prix ou le solde est inconnu. Conserver pour le quota un compteur par empreinte à clé secrète de l’adresse IP, limité à la période du quota, sans IP brute dans les journaux. Afficher le quota disponible et sa date de renouvellement mensuel en UTC. Fixer les montants et les modèles après mesure sur exemples fictifs.

Si une limite est atteinte, expliquer laquelle et proposer de poursuivre en local ou de choisir une clé personnelle. Aucun changement de financement ni nouvel envoi sans confirmation, même si une clé est mémorisée. Une erreur laisse le brouillon et les conseils locaux intacts.

## 4. Livraison par étapes

| Étape | Critère de réception |
|---|---|
| Connaissances | Documenter et sourcer la CNV, les approches apparentées et les autres approches de communication interpersonnelle et de compétences psychosociales. En déduire les catégories, l’échelle du score et les conseils, avec leurs justifications. |
| Données | Documenter la provenance, réannoter ou réécrire les parties douteuses, reproduire l’audit, constituer un test humain gelé. |
| Démo locale | Saisie, annotation, désactivation des conseils, navigation clavier et copie sur ordinateur et téléphone. Après chargement, l’analyse reste utilisable hors connexion. Aucun brouillon dans le réseau ou le stockage. |
| Recherche | Comparer les modèles, les conseils locaux et les réponses des LLM sur les mêmes cas. Publier le protocole, les coûts, les échecs et les limites dans « Comment ça marche ». |
| Pilote | Tester le quota d’une IP pendant qu’une autre reste éligible, puis le plafond global sous appels concurrents de plusieurs IP et fournisseurs. Vérifier le renouvellement et l’absence de bascule automatique. Avec une clé fictive, contrôler les destinations réseau, les journaux, la mémorisation facultative et l’effacement après rechargement. Tester les votes sans texte, l’annulation et les pannes. |
| Ouverture | Revoir la licence, les droits sur les poids et exemples, les journaux, les dépendances, l’absence de l’ancien nom et de ses visuels, et la présence de secrets dans l’historique avant publication. |

## 5. Sobriété

Quantifier le coût initial du téléchargement et de l’augmentation du corpus. Mesurer le cache, les recalculs évités et le coût par conseil utile. Ne publier de réduction carbone qu’avec une méthode de comparaison documentée. Voir le [protocole](evaluation.md).

Hors du premier périmètre figurent la messagerie, les comptes publics, l’historique de conversations, le suivi des destinataires, la rédaction intégrale par IA et l’enseignement d’une méthode de communication particulière.
