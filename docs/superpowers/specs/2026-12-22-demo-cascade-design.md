# Démo publique « petit modèle d'abord, LLM en second recours » : conception

Rédigé le 22 décembre 2026. Les choix marqués *(choix de Claude)* sont des propositions que le porteur peut corriger. Les autres ont été décidés par lui.

## Intention

Le porteur est ingénieur en IA. Cette démo est une pièce de son portfolio, qu'il diffusera sur LinkedIn. Elle montre en pratique une architecture en cascade :

1. un petit modèle tourne en permanence dans le navigateur et donne déjà des retours utiles, gratuitement et sans rien envoyer ;
2. un LLM, cher, n'intervient qu'à la demande, comme second recours.

Ce n'est **pas un duel** entre les deux modèles. Le visiteur doit comprendre la démarche et pouvoir l'essayer lui-même. On ne sait pas ce que les visiteurs de LinkedIn vont essayer : la page doit donc montrer quelque chose d'intéressant sans qu'ils aient à écrire.

Ce document remplace, pour la démo, les parties du [cahier des charges](../../cahier-des-charges.md) qui le contredisent : pas de clé personnelle, deux fournisseurs au lieu de quatre, pas de vote dans cette version.

## Objectifs

- En moins de 10 secondes, sans écrire, un visiteur voit le petit modèle colorer des phrases et donner un conseil.
- En écrivant, il reçoit un retour à la fin de chaque phrase.
- Il peut demander l'avis du LLM et voir ce que ce second recours confirme, corrige ou ajoute.
- Il comprend la démarche, ses résultats mesurés et ses limites en deux minutes de lecture.
- Le coût mensuel ne dépasse jamais 10 $.
- La démo reste utilisable quand le budget est épuisé.

## Non-objectifs

- Comparer les scores des deux modèles, ou proclamer un gagnant.
- Réécrire le message de l'auteur.
- Comptes, historique, votes, base collaborative, indicateurs de message (I1 à I4), version anglaise.
- Réentraîner ou régler le modèle léger.

## Anti-objectifs

- Un appel au LLM que le visiteur n'a pas demandé.
- Une clé API visible dans le navigateur, le dépôt ou les journaux.
- Le texte d'un visiteur enregistré ou journalisé par nous.
- Une réponse enregistrée présentée comme un appel en direct.
- Une promesse non mesurée, notamment sur l'énergie ou le carbone.
- Cacher que les données d'entraînement et leurs étiquettes viennent de LLM.

## Approches envisagées

1. **Tout en direct** : chaque demande appelle un LLM, exemples compris. Simple, mais les exemples videraient le budget pour redonner la même réponse.
2. **Sans serveur** : réponses enregistrées, et copier-coller du prompt pour le reste. Gratuit, mais pénible sur téléphone et peu parlant.
3. **Mixte.** *Retenue par le porteur.* Les exemples non modifiés affichent une vraie réponse enregistrée et datée. Un texte écrit ou modifié déclenche un appel. Budget épuisé, le copier-coller prend le relais.

## Ce que voit le visiteur

Page en français, conçue d'abord pour un téléphone, avec thème clair et sombre.

```
┌──────────────────────────────────────────────┐
│ MotMiroir                                    │
│ Un petit modèle relit dans votre navigateur. │
│ Un LLM n'intervient que si vous le demandez. │
│                                              │
│ [Collègue] [Couple] [Voisin] [Client] [Vide] │
│ ┌──────────────────────────────────────────┐ │
│ │ Tu es toujours en retard. ▒▒▒▒▒▒▒▒▒▒▒▒▒  │ │
│ │ On peut en parler ce soir ?              │ │
│ └──────────────────────────────────────────┘ │
│ ▸ Généralisation · Reproche                  │
│   Décrivez une situation précise plutôt      │
│   que « toujours ».                          │
│                                              │
│ 2 phrases relues ici · 0 $ · rien envoyé     │
│ ──────────────────────────────────────────── │
│ [ Demander l'avis du LLM ]                   │
│ Le message part chez Anthropic, ou chez      │
│ OpenAI en secours. 3 avis restants.          │
├──────────────────────────────────────────────┤
│ Comment ça marche                            │
└──────────────────────────────────────────────┘
```

### Étape 1 : le petit modèle, en continu

- La page s'ouvre sur un exemple déjà analysé.
- Une phrase est analysée quand elle est terminée (point, « ? », « ! », « … », retour à la ligne) ou après une pause de frappe de 1,2 s *(choix de Claude)*. Tant qu'elle est en cours, elle n'est pas colorée. Il n'y a pas de bouton.
- Les phrases sont colorées dans la zone de saisie elle-même *(choix de Claude)*, avec les teintes et le soulignement de la sous-affirmation déjà définis. Le curseur, la sélection, le collage et le clavier du téléphone ne sont pas perturbés.
- Sous la zone, une carte par phrase signalée : libellé des critères et conseil générique. Toucher une phrase met sa carte en avant.
- Les conseils partent des « Conseil générique » de la [taxonomie](../../taxonomie.md). Quand seule la famille est connue, le conseil est celui de la famille, à écrire. Sans critère, un conseil général de relecture.
- Si rien n'est signalé, la page le dit simplement, sans féliciter ni garantir que tout va bien.
- Un choix facultatif du registre : non précisé, proche, professionnel, formel.

### Étape 2 : le LLM, sur demande

- Un bouton, inactif tant que la zone est vide. À côté : « Le message part chez Anthropic, ou chez OpenAI en secours », et le nombre d'avis restants. Le clic vaut accord pour cet envoi, secours compris *(choix de Claude)*.
- **Exemple non modifié** : la réponse enregistrée s'affiche aussitôt, avec « réponse enregistrée le … avec Claude Sonnet 5.5, sans appel ».
- **Texte écrit ou modifié** : un appel, qui porte sur tout le message.
- En un seul appel, le LLM reçoit le message découpé, le registre et ce que le petit modèle a trouvé. Il rend :
  - pour chaque phrase : signalement confirmé, fausse alerte, ou problème manqué par le petit modèle, avec les critères de la même grille et une remarque d'une phrase ;
  - un conseil adapté au message entier, en trois phrases au plus.
- L'affichage reprend les mêmes phrases et dit ce que le second avis change : « confirmé », « fausse alerte du petit modèle », « manqué par le petit modèle ». Aucun total ni score comparé.
- Le LLM ne propose pas de texte de remplacement. Le brouillon n'est jamais modifié.
- Modifier le texte après coup garde l'avis affiché, marqué comme portant sur la version précédente.

### Quand il n'y a plus d'avis disponible

Quota du visiteur atteint, budget épuisé ou panne des deux fournisseurs : la page dit lequel, et propose :
1. copier un prompt complet, qui contient la même consigne et le message ;
2. le coller dans son propre LLM ;
3. coller la réponse dans la page, qui l'affiche exactement comme un avis reçu en direct, avec la mention « réponse que vous avez collée ».

Une réponse illisible donne une erreur claire et laisse le texte collé en place. Ce parcours est aussi accessible à tout moment par un lien discret *(choix de Claude)*, pour qui préfère son LLM.

### Le compteur

Une ligne discrète *(choix de Claude, approuvé avec la maquette)* : nombre d'analyses faites dans le navigateur, puis « appeler le LLM à chaque phrase terminée aurait coûté environ X $ ». X est le nombre d'analyses de phrases terminées, multiplié par le coût moyen mesuré d'un appel. La formule est expliquée dans « Comment ça marche ».

### Comment ça marche

Sur la même page, sous l'outil. En termes compréhensibles par un ingénieur qui ne connaît pas le projet :
1. l'idée de la cascade, avec un schéma ;
2. d'où viennent les données : messages fictifs écrits et étiquetés par des LLM, selon une grille de 32 critères ;
3. le petit modèle : sac de mots, 851 Ko, environ 0,15 ms par phrase, parité Python et JavaScript ;
4. ce qui a marché et ce qui a échoué, avec les chiffres du [rapport](../../../entrainement/README.md) : variantes LLM gardées, synonymes et paires minimales refusés, confirmation par la tête générale ;
5. les limites : 73 % des phrases problématiques repérées et 8 % de fausses alertes, en validation croisée sur des messages fictifs. Les chiffres du test gelé (86 % et 20 %) sont donnés aussi, avec la précision qu'ils datent d'avant les deux dernières règles d'affichage ; le test n'est pas remesuré *(choix de Claude)*. L'outil suit une grille, il ne sait pas comment une personne recevra le message ;
6. pourquoi on ne note pas Claude avec ces données : ses modèles ont écrit les étiquettes ;
7. confidentialité, coûts, code source.

## Exemples

Cinq messages courts, un par situation : collègue, couple, voisin, client, et un message banal sans problème. Ils sont choisis pour être parlants, et la page le dit *(choix de Claude)*. Le premier est une réussite du petit modèle. Au moins un montre une erreur que le LLM corrige, et c'est dit. Ils sont écrits pour la démo : aucun ne vient du test gelé ni des phrases de contrôle. Les réponses enregistrées viennent d'appels réels, faits avec le même code que la production, sans choisir la meilleure de plusieurs réponses.

## Budget et limites

- **10 $ par mois au total, jamais plus.** Claude Sonnet 5.5 d'abord, puis GPT Sol quand la part de Sonnet est épuisée. Répartition : 5 $ chacun *(choix de Claude : sans part réservée, Sonnet consommerait tout et Sol ne servirait jamais)*.
- Sol prend aussi le relais si Sonnet est en panne ou refuse de répondre, dans la limite de sa part.
- **3 avis par adresse IP et par mois.** Un appel qui échoue n'est pas décompté du quota du visiteur.
- Avant chaque appel, le coût maximal possible est réservé en une seule opération avec le quota ; après l'appel, il est remplacé par le coût réel. Des appels simultanés ne peuvent donc pas dépasser le budget.
- Message limité à 1 500 caractères et 20 phrases pour le LLM *(choix de Claude)*. Le petit modèle n'a pas cette limite.
- Mois calendaire en UTC. Montants, répartition, quota et modèles sont des réglages, modifiables sans toucher au code.
- Deuxième garde-fou : un plafond de dépense chez chaque fournisseur, réglé par le porteur.

**Limite connue** : des collègues derrière la même adresse IP partagent le quota.

## Vie privée

- Étape 1 : aucun texte ne quitte l'appareil.
- Étape 2 : le message passe par notre relais, qui ne l'enregistre pas et ne le journalise pas, puis va chez Anthropic ou OpenAI, selon leurs conditions. La page le dit à côté du bouton.
- L'adresse IP n'est gardée que sous forme d'empreinte à clé secrète, effacée à la fin du mois.
- Compteurs anonymes et agrégés, sans texte *(choix de Claude)* : exemples ouverts, avis enregistrés vus, appels, prompts copiés. Ils diront au porteur ce que les visiteurs essaient, sans savoir ce qu'ils écrivent. Pas de cookie ni d'outil de mesure d'audience.

## Architecture

Un seul projet Cloudflare Workers sert les fichiers statiques et le relais. Offre gratuite.

```
Navigateur  textarea colorée → découpage → modèle léger → cartes et conseils
                 │ (clic seulement)
Worker      POST /api/avis → contrôle de l'entrée → compteur (Durable Object)
                 → Anthropic, sinon OpenAI → contrôle de la réponse → JSON
            GET /api/etat  → avis restants, budget disponible ou non
```

- **Page** : JavaScript sans framework ni étape de construction, comme `app/` aujourd'hui. Le modèle est chargé en différé ; la saisie marche avant qu'il soit prêt. Pas de Web Worker : une phrase prend 0,15 ms *(choix de Claude)*.
- **Consigne partagée** : une seule source pour la consigne, la grille condensée et le schéma de réponse, utilisée par le relais, le prompt à copier et l'enregistrement des exemples. La grille est tirée de la taxonomie.
- **Relais** : les bibliothèques officielles d'Anthropic et d'OpenAI, avec réponse structurée selon le schéma. Effort de réflexion bas, longueur de réponse plafonnée. Le message est présenté comme un texte à lire : ce qu'il contient n'est jamais une instruction.
- **Compteur** : un Durable Object unique, pour que réservation et quota soient atomiques.
- Toute réponse de LLM, y compris collée, est contrôlée contre le schéma et affichée comme du texte brut.
- Clés : secrets Cloudflare, saisis par le porteur. Un mode simulé, sans clé, sert aux tests et au développement.

## Vérification

- Tests du modèle léger inchangés et toujours verts.
- Page : fin de phrase, pause, phrase en cours non colorée, curseur conservé, collage d'un long texte, téléphone de 360 px, clavier et lecteur d'écran, thème sombre.
- Relais, avec fournisseurs simulés : quota par IP, budget sous 50 appels simultanés, passage de Sonnet à Sol, panne des deux, réponse invalide, entrée trop longue, changement de mois, aucune trace du texte dans les journaux.
- Message qui tente de détourner la consigne : la réponse reste dans le schéma.
- Vrais appels : 10 messages d'essai pour mesurer le coût moyen et la durée, puis l'enregistrement des exemples. Moins de 1 $ au total.

## Mise en ligne

Le porteur crée le compte Cloudflare, saisit les clés, règle les plafonds chez les fournisseurs et donne son accord avant la mise en ligne. L'adresse gratuite `*.workers.dev` suffit pour commencer.

Le dépôt GitHub est privé aujourd'hui. Pour un portfolio, le lien vers le code suppose de le rendre public, avec une licence : **décision du porteur, hors de cette réalisation**. Sans cela, la page ne propose pas de lien vers le code.

## Ce qui est laissé au réalisateur

- Le style visuel précis, dans l'esprit sobre de la démo actuelle, et la rédaction finale des textes.
- La technique de coloration dans la zone de saisie.
- Le contenu exact des exemples, de la consigne et du schéma.
- L'organisation des fichiers et l'outillage de test.
- La version exacte de GPT Sol, à vérifier dans la documentation d'OpenAI.
