# MotMiroir — Cahier des charges

**Un mot de recul avant d'envoyer**

Cadrage du 14 décembre 2026. Le démonstrateur doit permettre d’évaluer ce qu’un petit régresseur et un classifieur exécutés dans le navigateur apportent à la relecture en français, à faible consommation d’énergie. Mesurer ensuite le bénéfice supplémentaire d’un avis externe facultatif. Le logiciel, ses choix d’architecture et ses expériences ont vocation à être présentés ouvertement. Les archives restent privées. L’ancien nom, ses visuels et le code d’autres contributeurs ne sont pas repris tels quels.

## 1. Expérience attendue

**Accueil proposé**

> Vous hésitez à envoyer un message après un désaccord ? Écrivez-le ici. Les passages soulignés ouvrent une question ou un conseil. Vous choisissez ce que vous voulez changer.
>
> Deux petits modèles analysent vos phrases sur cet appareil, sans compte ni clé. Pour aller plus loin, vous pouvez envoyer un extrait de votre choix à un service externe. Avant tout envoi, vous verrez l’extrait, le fournisseur et qui paie l’appel.

1. Ouvrir une page sans compte, choisir un exemple fictif ou écrire dans une zone de texte. Montrer la taille du modèle avant le premier téléchargement. La saisie et la copie restent disponibles pendant le chargement.
2. Après une pause, analyser uniquement les phrases modifiées. Préserver le curseur, les accents et les sauts de ligne. Associer chaque réponse à la révision analysée, ignorer une réponse devenue obsolète.
3. Souligner discrètement les passages concernés. Au clic ou au clavier, ouvrir une seule remarque à la fois. Proposer une liste accessible aux lecteurs d’écran. Le sens doit rester perceptible sans couleur.
4. Expliquer une interprétation possible en une question courte. L’auteur peut modifier, ignorer, copier son texte ou tout effacer. Aucune note globale, aucune étiquette sur la personne, aucune réécriture automatique, aucun envoi à un destinataire.
5. Une limite clairement posée peut rester ferme. Si le contexte manque, que le passage cite quelqu’un ou que le modèle hésite, préférer le silence. Un modèle entraîné au niveau phrase souligne la phrase entière tant que la localisation des mots n’a pas été validée.
6. La carte propose un retour volontaire et un bouton distinct pour un conseil externe. Les deux sont indépendants. Une panne réseau laisse l’éditeur et le modèle déjà chargé fonctionnels.

## 2. Architecture proposée

```text
Hors ligne   Corpus humain → séparation par groupes → augmentation du train
             → révision humaine → entraînement → modèle compact + vocabulaire

Navigateur   Éditeur → phrases modifiées → Web Worker → régresseur + classifieur
                                                        → question ou silence
Second avis  Extrait confirmé avec budget projet → relais plafonné → fournisseur
             Extrait confirmé avec clé personnelle → fournisseur directement
Retours      Vote volontaire → compteurs agrégés du projet
```

**Application statique.** Poids, polices, scripts et vocabulaire de même origine. Tester d’abord la référence historique à n-grammes et une petite tête de classification. Vérifier la parité entre Python et le navigateur sur des exemples fictifs avant de choisir l’export. Comparer WASM et une implémentation plus simple selon la compatibilité, le poids et la latence. Versionner ensemble le prétraitement, le vocabulaire, le modèle, les seuils et les conseils. Mettre en cache ces seuls éléments. Ne pas conserver les brouillons après fermeture.

**Conseils locaux.** Le régresseur estime la note historique de non-violence de 0 à 5. Cette estimation interne aide à décider s’il faut intervenir. Le classifieur identifie un motif possible, par exemple une généralisation ou une intention prêtée à autrui. Vérifier les annotations disponibles pour ces motifs et les compléter si nécessaire. Calibrer les seuils sur validation. En cas d’incertitude, s’abstenir. Rédiger pour les catégories retenues de nouvelles questions courtes, sans reprendre telles quelles les formulations historiques, et les faire relire par des personnes. Supprimer les répétitions.

**Retours.** Choix « Utile », « Hors sujet », « Trop intrusif », « Je préfère ma formulation » et « Il manque un conseil ». Avant l’envoi, afficher les seuls champs admis, à savoir version, catégorie, type de conseil et vote. Valider ces valeurs côté serveur avec des listes fermées. Rejeter les champs supplémentaires. Agréger sans enregistrer le texte, sa signature, la réponse, la clé ou un identifiant persistant du rédacteur. Désactiver la journalisation des corps de requêtes. Prévoir un canal séparé pour le signalement de bugs sur exemple fictif.

## 3. Second avis facultatif

Désactivé par défaut. Sur action explicite, afficher l’extrait exact, le fournisseur, le mode de paiement et l’information que le texte quitte l’appareil. Permettre de réduire ou masquer l’extrait avant confirmation. N’envoyer aucune autre phrase. Traiter le texte sélectionné comme du contenu à lire. Demander une remarque courte, restituer du texte brut et ne jamais remplacer le brouillon.

| Mode | Fonctionnement et limites |
|---|---|
| Local | Aucun appel de génération. Sans clé ni compte. |
| Budget du projet | Clés exclusivement côté serveur. Appliquer ensemble un plafond mensuel global en euros, partagé entre fournisseurs, et un quota d’appels par adresse IP. Limiter aussi la fréquence et les tailles d’extrait et de réponse. |
| Clé personnelle | À la charge de l’auteur, accessible dès le départ. Appel direct depuis son navigateur au fournisseur sélectionné. Aucun transit ni stockage de cette clé sur les serveurs de MotMiroir. |

**Fournisseurs visés.** OpenAI, Google Gemini, Mistral et Anthropic. Vérifier pour chacun la possibilité d’un appel direct depuis le navigateur avant d’activer le mode personnel. Si ce trajet est indisponible, l’indiquer sans proposer de transmettre la clé au relais.

**Gestion par l’auteur.** Par défaut, garder la clé en mémoire jusqu’à la fermeture de l’onglet. Proposer « Mémoriser dans ce navigateur » sur choix explicite, en expliquant que le code exécuté par la page peut alors lire la clé. Recommander une clé dédiée plafonnée. « Oublier ma clé » efface la copie locale et la valeur en mémoire. Exclure les clés des URL, journaux, rapports d’erreur et votes.

**Contrôle du budget partagé.** Réserver en une opération le coût maximal et une unité du quota IP avant l’appel. Régulariser selon l’usage et éviter les doubles débits sur répétition. Bloquer l’appel si le prix ou le solde est inconnu. Conserver pour le quota un compteur par empreinte à clé secrète de l’adresse IP, limité à la période du quota, sans IP brute dans les journaux. Afficher le quota disponible et sa date de renouvellement en UTC. Fixer les montants, la période par IP et les modèles après mesure sur exemples fictifs.

Si une limite est atteinte, expliquer laquelle et proposer de poursuivre en local ou de choisir une clé personnelle. Aucun changement de financement ni nouvel envoi sans confirmation, même si une clé est mémorisée. Une erreur laisse le brouillon et les conseils locaux intacts.

## 4. Livraison par étapes

| Étape | Critère de réception |
|---|---|
| Données | Documenter la provenance, réannoter ou réécrire les parties douteuses, reproduire l’audit, constituer un test humain gelé. |
| Démo locale | Saisie, annotation, désactivation des conseils, navigation clavier et copie sur ordinateur et téléphone. Après chargement, l’analyse reste utilisable hors connexion. Aucun brouillon dans le réseau ou le stockage. |
| Recherche | Comparer les modèles et les conseils sur les mêmes cas. Publier le protocole, les coûts, les échecs et les limites dans « Comment ça marche ». |
| Pilote | Tester le quota d’une IP pendant qu’une autre reste éligible, puis le plafond global sous appels concurrents de plusieurs IP et fournisseurs. Vérifier le renouvellement et l’absence de bascule automatique. Avec une clé fictive, contrôler les destinations réseau, les journaux, la mémorisation facultative et l’effacement après rechargement. Tester les votes sans texte, l’annulation et les pannes. |
| Ouverture | Revoir la licence, les droits sur les poids et exemples, les journaux, les dépendances, l’absence de l’ancien nom et de ses visuels, et la présence de secrets dans l’historique avant publication. |

## 5. Sobriété

Quantifier le coût initial du téléchargement et de l’augmentation du corpus. Mesurer le cache, les recalculs évités et le coût par conseil utile. Ne publier de réduction carbone qu’avec une méthode de comparaison documentée. Voir le [protocole](evaluation.md).

Hors du premier périmètre figurent la messagerie, les comptes publics, l’historique de conversations, le suivi des destinataires et la rédaction intégrale par IA.
