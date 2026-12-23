# MotMiroir — Cahier des charges

**Un mot de recul avant d'envoyer**

Cadrage du 14 décembre 2026, refondu le 17 décembre 2026. Le démonstrateur aide à écrire en français dans des situations potentiellement difficiles. Il doit permettre d’évaluer ce qu’un petit modèle exécuté dans le navigateur apporte, à faible consommation d’énergie, pour scorer et classer les phrases. Il montre ensuite ce qu’un LLM choisi par l’auteur peut faire de plus. Le logiciel, ses choix d’architecture et ses expériences ont vocation à être présentés ouvertement. Les archives restent privées. L’ancien nom, ses visuels et le code d’autres contributeurs ne sont pas repris tels quels.

## 0. Positionnement

Le projet historique était une application de communication non violente (CNV). MotMiroir en est une refonte. Son objet est l’écriture dans les situations potentiellement difficiles, pas l’apprentissage d’une méthode. La CNV reste une source majeure, mais elle n’est plus le cadre unique. Les critères de problème, le score et les conseils s’appuient sur plusieurs approches de la communication interpersonnelle et des compétences psychosociales. Un corpus de connaissances sourcé documente ces approches, leurs apports, leurs limites et les preuves disponibles. Il sert à remettre en question le cadre historique avant chaque décision de conception. Les annotations historiques restent un point de départ à réviser, pas une référence. Les familles, critères, atouts et niveaux de gravité sont définis dans la [taxonomie](taxonomie.md), qui sert aussi de guide d’annotation. Un message n’a pas à suivre une méthode : MotMiroir n’exige aucune structure, ni celle de la CNV ni une autre.

## 1. Expérience attendue

**Accueil proposé**

> Un message délicat à écrire ? Écrivez-le ici. Les phrases colorées en rouge méritent peut-être une relecture. Cliquez dessus pour voir pourquoi et un conseil. Vous choisissez ce que vous voulez changer.
>
> Un petit modèle analyse vos phrases sur cet appareil, sans compte ni clé. Pour aller plus loin, vous pouvez demander l’avis d’un LLM de votre choix. Avant tout envoi, vous verrez l’extrait, le fournisseur et qui paie l’appel.

1. Ouvrir une page sans compte, choisir un exemple fictif ou écrire dans une zone de texte. Un menu facultatif indique le registre du message : proche, professionnel ou formel ; par défaut, « non précisé ». Montrer la taille du modèle avant le premier téléchargement. La saisie et la copie restent disponibles pendant le chargement.
2. Après une pause, analyser uniquement les phrases modifiées. Préserver le curseur, les accents et les sauts de ligne. Associer chaque réponse à la révision analysée, ignorer une réponse devenue obsolète.
3. Colorer chaque phrase au-dessus du seuil d’intervention dans une nuance de rouge d’autant plus soutenue que le score est élevé. Les phrases sous le seuil restent sans couleur. Dès qu’un critère est présent, la phrase reste soulignée : les atouts éclaircissent la teinte sans la faire disparaître. La sous-affirmation (demande floue, effacement) est soulignée dans une autre teinte, hors du score rouge, car elle signale le risque de ne rien obtenir et non celui de blesser. Le niveau doit rester perceptible sans couleur, par exemple par l’épaisseur du soulignement et dans la liste accessible aux lecteurs d’écran.
4. Au clic ou au clavier, ouvrir une seule carte à la fois. Elle affiche le ou les critères retenus, avec leur famille, et un conseil générique pour chacun. Les critères qualifient la phrase, jamais la personne. Les atouts repérés ne s’affichent pas dans la première version. Les indicateurs de message, comme la sécheresse ou l’accumulation de griefs, s’affichent dans un bandeau discret sous l’éditeur, sans couleur ni chiffre, seulement lorsqu’ils sont repérés ; un clic ouvre leur conseil. Ils n’influencent pas la couleur des phrases. L’auteur peut modifier, ignorer, copier son texte ou tout effacer. Aucune note globale du message, aucune réécriture automatique, aucun envoi à un destinataire.
5. Une limite clairement posée peut rester ferme. Si le contexte manque, que le passage cite quelqu’un ou que le modèle hésite, préférer le silence. Une phrase colorée sans critère suffisamment sûr affiche un conseil général de relecture plutôt qu’un critère incertain. Un modèle entraîné au niveau phrase souligne la phrase entière tant que la localisation des mots n’a pas été validée.
6. La carte propose un retour volontaire et un bouton distinct pour demander l’avis du LLM. Les deux sont indépendants. Une panne réseau laisse l’éditeur et le modèle déjà chargé fonctionnels.

## 2. Architecture proposée

```text
Connaissances Approches documentées et sourcées → taxonomie (familles, critères,
             atouts, gravités) → guide d’annotation, conseils, pondération
Données      Phrases inventées ou réécrites → annotation par LLM → relecture humaine
             → base collaborative publique → séparation par groupes → test gelé
Hors ligne   Base annotée → entraînement → modèle compact + vocabulaire + pondération
Navigateur   Éditeur → phrases modifiées → Web Worker → modèle local
             → critères et gravités par phrase → score composite → nuance de rouge
             → critères retenus → conseils ; message entier → indicateurs de message
LLM          Extrait confirmé avec budget projet → relais plafonné → fournisseur
             Extrait confirmé avec clé personnelle → fournisseur directement
Retours      Vote volontaire → compteurs agrégés du projet
```

**Application statique.** Poids, polices, scripts et vocabulaire de même origine. Tester d’abord la référence historique à n-grammes et une petite tête de classification. Vérifier la parité entre Python et le navigateur sur des exemples fictifs avant de choisir l’export. Comparer WASM et une implémentation plus simple selon la compatibilité, le poids et la latence. Versionner ensemble le prétraitement, le vocabulaire, le modèle, les seuils et les conseils. Mettre en cache ces seuls éléments. Ne pas conserver les brouillons après fermeture.

**IA locale.** Le modèle local se suffit à lui-même pour scorer et classer : le LLM n’est jamais nécessaire.
- **Critères.** Pour chaque phrase, il estime la gravité, de 0 à 3, de chaque critère de la [taxonomie](taxonomie.md). Une phrase peut porter plusieurs critères. Les critères sont regroupés en familles. On affiche la famille seule quand le critère fin n’est pas assez sûr.
- **Atouts.** Il estime aussi la présence des atouts, par exemple un fait observable, un ressenti dit comme sien ou une demande claire et ouverte.
- **Indicateurs de message.** Sur le message entier, il estime des indicateurs propres, comme la sécheresse, l’accumulation de griefs ou la présence de tiers en copie.
- **Score composite.** Le score de la phrase, compris entre 0 et 1, combine les critères, leurs gravités et les atouts. Chaque critère a sa pondération, et chaque niveau de gravité pèse différemment. Le score n’est pas une somme : un seul critère grave peut suffire à le porter très haut. Les atouts le font baisser sans l’annuler. La sous-affirmation et les indicateurs de message n’y entrent pas. La règle d’agrégation et les pondérations seront étudiées une fois la taxonomie stabilisée. On comparera un score calculé à partir des critères et un score appris directement.
- **Fermeté.** Un refus, une demande maintenue ou un droit rappelé ne font pas monter le score. Des paires d’exemples tests le vérifient.
- **Registre.** Le modèle reçoit le registre choisi : proche (couple, famille, amis), professionnel (collègues, hiérarchie, clients) ou formel (administration, entreprise, inconnu). Il modifie la gravité de quelques critères, comme la sécheresse, le conseil non sollicité, l’ironie ou l’annonce d’une démarche. Par défaut, « non précisé » juge pour un lecteur ordinaire. Le rapport de force et une spécialisation plus fine viendront plus tard.
- **Seuils.** Les calibrer sur validation. En cas d’incertitude, s’abstenir.
- **Conseils.** Rédiger pour chaque critère un conseil générique, court et relu par des personnes, sans reprendre telles quelles les formulations historiques. Supprimer les répétitions.
- **Étiquettes historiques.** Les étiquettes `tips` ne servent qu’à faire correspondre les critères aux anciennes données.

**Retours.** Choix « Utile », « Hors sujet », « Trop intrusif », « Je préfère ma formulation » et « Il manque un conseil ». Avant l’envoi, afficher les seuls champs admis, à savoir version, critère, type de conseil et vote. Valider ces valeurs côté serveur avec des listes fermées. Rejeter les champs supplémentaires. Agréger sans enregistrer le texte, sa signature, la réponse, la clé ou un identifiant persistant du rédacteur. Désactiver la journalisation des corps de requêtes. Prévoir un canal séparé pour le signalement de bugs sur exemple fictif.

## 3. LLM facultatif

Désactivé par défaut. Il montre ce qu’un LLM choisi par l’auteur peut faire de plus que l’IA locale, sur la même phrase ou le même extrait. Sur action explicite, afficher l’extrait exact, le fournisseur, le mode de paiement et l’information que le texte quitte l’appareil. Permettre de réduire ou masquer l’extrait avant confirmation. N’envoyer aucune autre phrase. Traiter le texte sélectionné comme du contenu à lire. Transmettre au LLM les critères, gravités et score locaux pour qu’il les confirme, les nuance ou les complète. Demander une remarque courte, restituer du texte brut et ne jamais remplacer le brouillon. Afficher la réponse à côté du résultat local.

| Mode | Fonctionnement et limites |
|---|---|
| Local | Aucun appel de génération. Sans clé ni compte. |
| Budget du projet | Pour la démonstration. Clés exclusivement côté serveur. Appliquer ensemble un plafond mensuel global en euros, partagé entre fournisseurs, et un quota mensuel d’appels par utilisateur. Sans compte, l’utilisateur est approché par l’empreinte de son adresse IP. Limiter aussi la fréquence et les tailles d’extrait et de réponse. |
| Clé personnelle | À la charge de l’auteur, accessible dès le départ. Appel direct depuis son navigateur au fournisseur sélectionné. Aucun transit ni stockage de cette clé sur les serveurs de MotMiroir. |

**Fournisseurs visés.** OpenAI, Google Gemini, Mistral et Anthropic. Vérifier pour chacun la possibilité d’un appel direct depuis le navigateur avant d’activer le mode personnel. Si ce trajet est indisponible, l’indiquer sans proposer de transmettre la clé au relais.

**Gestion par l’auteur.** Par défaut, garder la clé en mémoire jusqu’à la fermeture de l’onglet. Proposer « Mémoriser dans ce navigateur » sur choix explicite, en expliquant que le code exécuté par la page peut alors lire la clé. Recommander une clé dédiée plafonnée. « Oublier ma clé » efface la copie locale et la valeur en mémoire. Exclure les clés des URL, journaux, rapports d’erreur et votes.

**Contrôle du budget partagé.** Réserver en une opération le coût maximal et une unité du quota IP avant l’appel. Régulariser selon l’usage et éviter les doubles débits sur répétition. Bloquer l’appel si le prix ou le solde est inconnu. Conserver pour le quota un compteur par empreinte à clé secrète de l’adresse IP, limité à la période du quota, sans IP brute dans les journaux. Afficher le quota disponible et sa date de renouvellement mensuel en UTC. Fixer les montants et les modèles après mesure sur exemples fictifs.

Si une limite est atteinte, expliquer laquelle et proposer de poursuivre en local ou de choisir une clé personnelle. Aucun changement de financement ni nouvel envoi sans confirmation, même si une clé est mémorisée. Une erreur laisse le brouillon et les conseils locaux intacts.

## 4. Base d’apprentissage collaborative

La base d’apprentissage est publique et construite à plusieurs, par des IA et par des personnes. C’est un premier pilote de base d’apprentissage collaborative, adapté à ce projet. L’entraînement, l’évaluation et la base restent ouverts à l’examen.

**Contenu.** La base ne contient que des phrases et des messages courts publiables :
- inventés ;
- générés ;
- ou réécrits à partir du corpus historique.

Les extraits de conversations privées et toute donnée personnelle en sont exclus. Aucun propos haineux n’est affiché comme exemple. Chaque élément indique sa provenance : inventé par une personne, généré par un modèle (lequel et dans quelle version) ou réécrit.

**Annotation.** En V1, un LLM annote tout le prototype en suivant la taxonomie : critères, familles, gravités, atouts et indicateurs de message. Chaque annotation garde son auteur : le modèle et la version du guide, ou le relecteur. Le démonstrateur se contente de cette annotation LLM, contrôlée par une double annotation indépendante (deux modèles) et par des lots de vérification ciblés. Il n’y a pas d’annotation humaine préalable : la relecture humaine vient ensuite par l’outil de relecture, et la base s’améliore avec les contributions. L’accord entre humains et LLM sera mesuré critère par critère quand assez de relectures auront été acceptées.

**Outil de relecture.** Toute personne peut :
- parcourir la base ;
- donner un avis sur une annotation ;
- laisser un commentaire libre ;
- proposer une autre classification : critères, gravités, atouts.

Les mainteneurs acceptent ou refusent chaque proposition, et la décision est tracée. Une annotation n’est jamais écrasée : l’historique reste consultable. Le jeu de test gelé est relu à part. Il n’est pas modifié par des propositions publiques tant qu’une version d’évaluation est en cours.

**Publication.** La base est versionnée et publiée avec :
- son guide d’annotation ;
- sa licence ;
- ses statistiques d’accord ;
- le taux d’acceptation des propositions ;
- ses limites.

**Décidé le 23 décembre 2026** ([conception](superpowers/specs/2026-12-23-comprendre-contribuer-design.md)).
- La base et les contributions sont sous licence CC BY 4.0.
- Les contributeurs n’ont pas de compte. Le pseudonyme est facultatif.
- Une proposition et son commentaire restent privés jusqu’à la décision du porteur.
- Un visiteur peut aussi proposer une phrase ou un message ([conception](superpowers/specs/2026-12-23-nommer-experience-propositions-design.md)). Un tri automatique met en quarantaine les propos haineux et les menaces graves, qu’un humain relit. Un lien secret remplace le compte.
- Toute contribution est tenue pour suspecte : elle ne modifie ni la base ni le modèle sans décision.

**À décider.**
- Le choix du ou des LLM d’annotation, et leur coût.

## 5. Livraison par étapes

| Étape | Critère de réception |
|---|---|
| Connaissances | Documenter et sourcer la CNV, les approches apparentées et les autres approches de communication interpersonnelle et de compétences psychosociales. En déduire la taxonomie (familles, critères, gravités, atouts, indicateurs de message), le guide d’annotation, les conseils et la règle du score composite, avec leurs justifications. |
| Données | Constituer la base publiable : phrases inventées, générées ou réécrites, avec leur provenance. Annoter toute la taxonomie par LLM, avec double annotation et mesure de l’accord entre modèles. Ouvrir l’outil de relecture et de propositions. Geler un jeu de test, annoté par LLM et relu en priorité par les contributeurs. |
| Démo locale | Saisie, annotation, désactivation des conseils, navigation clavier et copie sur ordinateur et téléphone. Après chargement, l’analyse reste utilisable hors connexion. Aucun brouillon dans le réseau ou le stockage. |
| Recherche | Comparer les modèles, les conseils locaux et les réponses des LLM sur les mêmes cas. Publier le protocole, les coûts, les échecs et les limites dans « Comment ça marche ». |
| Pilote | Tester le quota d’une IP pendant qu’une autre reste éligible, puis le plafond global sous appels concurrents de plusieurs IP et fournisseurs. Vérifier le renouvellement et l’absence de bascule automatique. Avec une clé fictive, contrôler les destinations réseau, les journaux, la mémorisation facultative et l’effacement après rechargement. Tester les votes sans texte, l’annulation et les pannes. |
| Ouverture | Revoir la licence, les droits sur les poids et exemples, les journaux, les dépendances, l’absence de l’ancien nom et de ses visuels, et la présence de secrets dans l’historique avant publication. |

## 6. Sobriété

Quantifier le coût initial du téléchargement et de l’augmentation du corpus. Mesurer le cache, les recalculs évités et le coût par conseil utile. Ne publier de réduction carbone qu’avec une méthode de comparaison documentée. Voir le [protocole](evaluation.md).

Hors du premier périmètre figurent la messagerie, les comptes publics de l’éditeur, l’historique de conversations, le suivi des destinataires, la rédaction intégrale par IA et l’enseignement d’une méthode de communication particulière.
