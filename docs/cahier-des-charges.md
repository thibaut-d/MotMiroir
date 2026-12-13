# MotMiroir — Cahier des charges

**Un mot de recul avant d'envoyer**

Cadrage du 14 décembre 2026. Prototype de recherche francophone destiné à recueillir des retours sur une aide à la relecture. Le logiciel, ses choix d’architecture et ses expériences ont vocation à être présentés ouvertement. Les archives conservent leurs restrictions d’origine.

## 1. Expérience attendue

**Accueil proposé**

> Vous hésitez à envoyer un message après un désaccord ? Écrivez-le ici. Les passages soulignés ouvrent une question ou un conseil. Vous choisissez ce que vous voulez changer.
>
> L’analyse se fait dans votre navigateur. Vous pouvez demander un second avis à un service externe. Ce prototype évolue grâce à vos retours, y compris quand une remarque tombe à côté.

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

Navigateur   Éditeur → découpage local → Web Worker → modèle → carte de conseil
                 │                                        │
                 └── clic et confirmation → second avis   └── vote volontaire
Serveur      Relais plafonné du projet                    Compteurs agrégés
```

**Application statique.** Poids, polices, scripts et vocabulaire de même origine. Tester d’abord la référence historique à n-grammes et une petite tête de classification. Vérifier la parité entre Python et le navigateur sur des exemples fictifs avant de choisir l’export. Comparer WASM et une implémentation plus simple selon la compatibilité, le poids et la latence. Versionner ensemble le prétraitement, le vocabulaire, le modèle, les seuils et les conseils. Mettre en cache ces seuls éléments. Ne pas conserver les brouillons après fermeture.

**Conseils locaux.** Associer aux catégories retenues des questions courtes relues par des personnes. Supprimer les répétitions. Une phrase peut être jugée incertaine sans demander automatiquement un avis distant.

**Retours.** Choix « Utile », « Hors sujet », « Trop intrusif », « Je préfère ma formulation » et « Il manque un conseil ». Avant l’envoi, afficher les seuls champs admis, à savoir version, catégorie, type de conseil et vote. Valider ces valeurs côté serveur avec des listes fermées. Rejeter les champs supplémentaires. Agréger sans enregistrer le texte, sa signature, la réponse, la clé ou un identifiant persistant du rédacteur. Désactiver la journalisation des corps de requêtes. Prévoir un canal séparé pour le signalement de bugs sur exemple fictif.

## 3. Second avis facultatif

Désactivé par défaut. Sur action explicite, afficher l’extrait exact, le fournisseur, le mode de paiement et l’information que le texte quitte l’appareil. Permettre de réduire ou masquer l’extrait avant confirmation. N’envoyer aucune autre phrase. Traiter le texte sélectionné comme du contenu à lire. Demander une remarque courte, restituer du texte brut et ne jamais remplacer le brouillon.

| Mode | Fonctionnement et limites |
|---|---|
| Local | Aucun appel de génération. Sans clé ni compte. |
| Budget du projet | Clé exclusivement côté serveur. Code d’invitation pour le pilote. Limites de fréquence, d’extrait et de réponse, plafond mensuel collectif en euros et quota par code. Réserver atomiquement le coût maximal avant l’appel, régulariser selon l’usage et empêcher une double facturation en cas de répétition. Afficher quota restant et remise à zéro en UTC. Bloquer les appels si le prix ou le solde est inconnu. |
| Clé personnelle | Appel direct au fournisseur uniquement si son interface autorise cet usage. Privilégier des jetons temporaires. Sinon, indiquer les risques d’une clé exposée au code de la page et recommander une clé dédiée plafonnée. Mémoire de session uniquement, effacement à la demande, aucun transit par le serveur du projet. Désactiver ce mode si les conditions techniques ne sont pas réunies. |

Aucun passage automatique d’un budget à l’autre. En cas de quota atteint, de délai dépassé ou de refus, conserver le texte et revenir aux suggestions locales. Les montants, fournisseurs et modèles seront choisis après mesure des coûts sur des exemples fictifs.

## 4. Livraison par étapes

| Étape | Critère de réception |
|---|---|
| Données | Vérifier les droits, documenter la provenance, reproduire l’audit, constituer un test humain gelé. |
| Démo locale | Saisie, annotation, désactivation des conseils, navigation clavier et copie sur ordinateur et téléphone. Après chargement, l’analyse reste utilisable hors connexion. Aucun brouillon dans le réseau ou le stockage. |
| Recherche | Comparer les modèles et les conseils sur les mêmes cas. Publier le protocole, les coûts, les échecs et les limites dans « Comment ça marche ». |
| Pilote | Recueillir des votes facultatifs sans texte. Vérifier les deux budgets, l’annulation, le plafond sous requêtes concurrentes, la panne et l’effacement de la clé. |
| Ouverture | Revoir la licence, les droits sur les poids et exemples, les journaux, les dépendances et la présence de secrets dans l’historique avant publication. |

## 5. Sobriété

Quantifier le coût initial du téléchargement et de l’augmentation du corpus. Mesurer le cache, les recalculs évités et le coût par conseil utile. Ne publier de réduction carbone qu’avec une méthode de comparaison documentée. Voir le [protocole](evaluation.md).

Hors du premier périmètre figurent la messagerie, les comptes publics, l’historique de conversations, le suivi des destinataires et la rédaction intégrale par IA.
