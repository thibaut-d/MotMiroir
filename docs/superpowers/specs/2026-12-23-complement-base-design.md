# Compléter la base avant un nouveau modèle : conception et règle

23 décembre 2026. Demandé par le porteur après l'[essai du corpus historique](2026-12-22-corpus-historique-design.md). Règle fixée avant l'écriture des phrases et avant toute mesure.

## Pourquoi

Le corpus de 2021 améliore le modèle en moyenne, mais fait perdre 28 points sur les questions accusatrices (E2) et 13 sur les phrases de plus de 20 mots. Il contient quatre fois plus de questions anodines que de questions à problème, et presque aucune longue phrase à problème.

## Données ajoutées

Phrases fictives, une par entrée, écrites par des agents qui ne connaissent ni le modèle ni ses erreurs. [Consignes](../../../donnees/v1/complement/consignes.md).

| Type | Problème | Anodine | Contrôle (problème / anodine) |
|---|---|---|---|
| Question | 100 | 80 | 50 / 50 |
| Esquive explicite, ou report daté | 30 | 30 | |
| Phrase de 21 à 45 mots | 90 | 70 | 50 / 50 |

- **Apprentissage** : deux rédacteurs, 200 phrases chacun. **Contrôle** : un troisième rédacteur, 200 phrases.
- **Second contrôle** : 100 phrases à problème et 100 anodines du corpus historique, tirées parmi celles d'apprentissage. Elles et leurs quasi-doublons quittent l'apprentissage. L'ancien contrôle n'est pas réutilisé et reste hors de l'apprentissage.
- **Annotation** à l'aveugle par d'autres agents, tout mélangé. Une phrase est retenue si l'annotation confirme le statut : au moins un critère de A à F ou H, ou aucun critère.
- Une phrase d'apprentissage identique ou presque (80 % de mots communs) à une phrase de contrôle est retirée.
- Les contrôles ne sont pas lus avant la mesure. Les phrases du corpus restent hors de Git.

## Deux variantes, un seul passage au contrôle

- **V1** : modèle en place, corpus historique (poids total égal à la base) et complément (poids 1 par phrase).
- **V2** : comme V1, mais les questions anodines du corpus sont allégées pour peser autant que ses questions à problème. Même chose pour les phrases de plus de 20 mots.

Les 25 plis servent à choisir : parmi les variantes qui remplissent les conditions 1 à 3, celle au meilleur objectif. Elle seule est mesurée sur les contrôles. Si aucune ne les remplit, les contrôles ne sont pas utilisés.

## Règle de décision

Référence : le modèle en place (`N+llm+citations`). Adoption si toutes les conditions sont réunies :

1. 25 plis : l'objectif ne baisse pas de plus de 0,01 en moyenne ;
2. 25 plis : les fausses alertes n'augmentent pas de plus de 1 point en moyenne ;
3. 25 plis, **garde-fou par type** : aucun groupe d'au moins 20 phrases à problème ne perd plus de 5 points de repérage. Groupes : chaque critère de A à F ou H, les questions, et les longueurs 1-6, 7-12, 13-20 et 21 mots ou plus ;
4. contrôle historique, problèmes : au moins 75 % repérés, et pas plus de 2 points de moins que la référence ;
5. contrôle historique, anodines : au plus 15 % colorées, et au moins 10 points de moins que la référence ;
6. contrôle fictif : ni les questions ni les longues phrases à problème ne perdent plus de 5 points de repérage, et ni les questions ni les longues phrases anodines ne sont colorées plus de 5 points de plus ;
7. modèle compressé : 1,5 Mo au plus.

Une phrase est repérée si sa teinte n'est pas « aucune ». Contrôles en registre « non précisé ». Le test gelé n'est pas remesuré.

## Limites

- Le garde-fou porte sur une vingtaine de groupes, certains de 20 à 30 phrases : il peut refuser un bon modèle par hasard. C'est le prix accepté pour ne plus cacher un recul derrière une moyenne.
- Rédaction, étiquettes et contrôle fictif viennent de LLM.

## Premier essai : refusé sur les plis, contrôles non ouverts

396 phrases d'apprentissage retenues sur 400. Les deux variantes remplissent les conditions 1 et 2 et manquent la condition 3 : E2 −25 et −12 points, phrases de plus de 20 mots −12 et −10, F1 −8 et −10. Les contrôles n'ont été ni mesurés ni lus ; ils restent valables.

## Second essai : 3 000 phrases de plus

Demandé par le porteur le 23 décembre 2026. Écrit avant la rédaction.

- **Rédaction** : 15 rédacteurs, 200 phrases chacun, chacun ses sujets. [Consignes](../../../donnees/v1/complement/ajout/consignes.md). Par lot : 60 questions à problème et 20 anodines, 53 longues à problème et 27 anodines, 27 ironiques ou à sous-entendu, 13 compliments ou remerciements sincères.
- **Étiquettes partielles** : l'intention du rédacteur n'instruit que la tête générale (« pose problème » ou non). Les critères précis restent inconnus, donc masqués.
- **Vérification** : 300 phrases tirées au hasard, à parts égales dans les six types, annotées à l'aveugle. Un type confirmé à moins de 90 % est écarté en entier.
- **Retrait** des doublons, des quasi-doublons entre lots, et de toute phrase proche d'une phrase de contrôle ou de la base hors apprentissage.
- **Règle de décision** : les sept conditions ci-dessus, inchangées, et les mêmes contrôles, ouverts une seule fois. Les variantes, notamment le poids du corpus de 2021, seront fixées ici avant la mesure.
- **Limite de la condition 3** : deux séries de variantes auront été comparées sur les mêmes plis, ce qui rend les chiffres des plis un peu optimistes. Les contrôles, eux, restent neufs.

### Variantes du second essai, fixées avant la mesure

Analyse exploratoire sur les mêmes plis, avec les seules 396 phrases du complément : au dixième de son poids, le corpus de 2021 ne fait plus perdre 5 points à aucun type ; au quart et au-delà, E2, F1 et les longues phrases les perdent. Trois variantes en sont tirées. Toutes gardent le complément (poids 1 par phrase) et le corpus équilibré.

| Variante | Poids total du corpus | Poids total de l'ajout |
|---|---|---|
| `N+llm+ajout-a` | 0,1 fois la base | 0,5 fois la base |
| `N+llm+ajout-b` | 0,1 fois la base | 1 fois la base |
| `N+llm+ajout-c` | 0,5 fois la base | 1 fois la base |

La meilleure en objectif parmi celles qui remplissent les conditions 1 à 3 passe seule aux contrôles.

### Second essai : refusé sur les plis, contrôles non ouverts

295 intentions confirmées sur 300 ; 2 989 phrases retenues. Les questions, E2 et les longues phrases ne reculent plus de 5 points. Les trois variantes manquent la condition 3 sur l'ironie : F1 −12,3, −10,6 et −11,5 points (et A4 −5,3 et −8,0 pour les deux premières).

**Cause.** Les phrases perdues commencent par « bravo », « merci d'avoir », « super idée » : les 195 compliments sincères apprennent au modèle que ces mots sont anodins. Sur une passe des plis (47 phrases F1) : 28 repérées par le modèle en place, 21 par la variante c, 26 par la même sans les compliments sincères.

## Troisième essai, une seule variante, fixée avant sa mesure

`N+llm+ajout-d` : la variante c sans le type « sincere ». Mêmes sept conditions, mêmes contrôles, toujours fermés. Elle est inspirée par les plis qui la jugent : la condition 3 est donc optimiste pour elle, et seuls les contrôles tranchent sans biais. Contrepartie attendue : des compliments sincères restent colorés à tort. En cas d'échec, on s'arrête et le modèle en place reste.

### Troisième essai : refusé sur les plis, contrôles non ouverts

`N+llm+ajout-d` remplit les conditions 1 et 2 : objectif +0,031 [+0,015 ; +0,047], fausses alertes −3,4 points [−5,8 ; −0,9], soit 7,9 % → 4,5 %. Elle manque la condition 3 sur un seul groupe, C3 : −6,0 points pour 5 permis. C3 compte 20 phrases vues chacune cinq fois : l'écart est de 6 passages sur 100, un de trop. F1 est à −2,6, E2 à 0, les questions à +1,4, les phrases de 21 mots et plus à −1,3, celles de 6 mots au plus à +11,6.

La règle s'applique : le modèle en place reste. Les contrôles restent fermés et neufs.

## Décision du porteur : pas d'exception, on enrichit encore

23 décembre 2026. Le porteur refuse toute baisse de performance et demande de continuer à enrichir la base. L'arrêt prévu après le troisième essai est donc levé par lui. Les contrôles restent fermés. Écrit avant la rédaction des nouvelles phrases.

## Quatrième essai : enrichissement ciblé

**Données.** Six rédacteurs, 200 phrases chacun, sur les types en recul ou trop rares. Par lot : culpabilisation (C3) 45, ironie (F1) 45, sous-entendu (F2) 20, exigence (D3) 25, généralisation (B3) 25, et 40 anodines qui leur ressemblent, sauf à l'ironie. [Consignes](../../../donnees/v1/complement/cible/consignes.md).

**Jeu de mesure.** Un septième rédacteur écrit 300 phrases : C3 60, F1 60, F2 40, D3 40, B3 40, anodines 60. Elles n'entrent jamais dans l'apprentissage. Raison : dans la base, une seule phrase C3 pèse 5 points, ce qui ne permet pas de voir une petite baisse. Ce jeu sert au choix ; les contrôles restent seuls juges à la fin.

**Étiquettes.** L'intention donne le statut (« pose problème ») et le critère visé avec sa famille ; le reste est inconnu, donc masqué. 40 phrases par type sont annotées à l'aveugle. Statut confirmé à moins de 90 % : type écarté. Critère retrouvé à moins de 60 % : seul le statut est gardé. Le jeu de mesure est annoté en entier ; seules ses phrases au statut confirmé comptent.

**Variantes.** Celle du troisième essai, plus ces phrases, réunies à l'ajout et de même poids par phrase : `N+llm+ajout-e` (poids total 1 fois la base) et `N+llm+ajout-f` (1,5 fois).

**Condition 3, durcie :**
- sur les plis, aucun groupe d'au moins 40 phrases ne perd plus de 2 points, et aucun groupe de 20 à 39 phrases plus de 5 points (une phrase y pèse 2,5 à 5 points) ;
- sur le jeu de mesure, aucun des cinq types ne repère moins de phrases que le modèle en place, et les anodines ne sont pas plus colorées.

Les autres conditions ne changent pas. La tolérance de 2 points correspond au bruit de la mesure, pas à une baisse acceptée.

### Quatrième essai : refusé de peu, contrôles non ouverts

Tous les types sont confirmés à l'aveugle (98 % des statuts au moins, 85 % des critères au moins). 1 196 phrases d'apprentissage, 297 de mesure.

| | Variante e | Variante f |
|---|---|---|
| Objectif, 25 plis | +0,037 | +0,037 |
| Fausses alertes, 25 plis | −3,2 points | −3,0 points |
| 21 mots et plus (75 phrases) | **−4,3 points** | **−3,7 points** |
| Autres groupes d'au moins 40 phrases, pire | −1,0 | −1,3 |
| Groupes de 20 à 39 phrases, pire (H2) | −4,0 | −4,0 |

Jeu de mesure, phrases repérées, modèle en place puis e puis f : B3 37, 40, 40 sur 40 ; C3 53, **52, 52** sur 59 ; D3 31, 32, 32 sur 40 ; F1 44, 52, 53 sur 60 ; F2 31, 31, 31 sur 38 ; anodines colorées 23, 15, 13 sur 60.

Condition 3 manquée par les longues phrases et par une phrase C3.

## Cinquième essai : longues phrases polies

Écrit avant la rédaction. Sur une passe des plis, les deux modèles repèrent 55 longues phrases à problème sur 75. Les quatre perdues sont longues et polies : condescendance, conseil imposé, jugement ou reproche discret noyé dans une phrase courtoise.

- **Données** : trois rédacteurs, 200 phrases chacun. Par lot : condescendance (A4) 40, évaluation (B1) 30, reproche discret (C1) 30, conseil imposé (D5) 20, culpabilisation (C3) 30, grossièreté sans cible (H2) 15, anodines longues et courtoises 35. [Consignes](../../../donnees/v1/complement/cible2/consignes.md).
- **Tri et étiquettes** : comme au quatrième essai, 40 phrases vérifiées par type (toutes si le type en compte moins de 40).
- **Variantes** : e et f plus ces phrases, `N+llm+ajout-g` (poids total de l'ajout : 1 fois la base) et `N+llm+ajout-h` (1,5 fois).
- **Règle** : celle du quatrième essai, inchangée, avec le même jeu de mesure. Il a déjà servi une fois : seuls des décomptes en ont été lus. Les contrôles restent fermés.

### Résultat sur les plis : la variante g est retenue pour les contrôles

Les sept types sont confirmés à l'aveugle (97 % des statuts au moins, 82 % des critères au moins). 597 phrases retenues sur 600.

| | Variante g | Variante h |
|---|---|---|
| Objectif | +0,043 [+0,022 ; +0,064] | +0,040 |
| Fausses alertes | −3,5 points [−5,8 ; −1,2] | −3,6 points |
| 21 mots et plus (2 points permis) | −1,9 | **−2,1** |
| Pire groupe de 20 à 39 phrases (5 permis) | −0,8 (E2) | −1,6 (E2) |
| Jeu de mesure | accepté | **refusé** (C3 : 52 contre 53) |

Jeu de mesure, modèle en place puis g : B3 37, 40 ; C3 53, 53 ; D3 31, 32 ; F1 44, 51 ; F2 31, 31 ; anodines colorées 23, 15 sur 60.

Réserve : la marge sur les longues phrases est mince (0,1 point), et c'est le cinquième essai sur les mêmes plis. Les contrôles, jamais ouverts, servent à départager un vrai gain d'un réglage sur ces plis. Seule g y est soumise, une seule fois.

### Contrôles ouverts le 23 décembre 2026 : refusé, conditions 5 et 7 manquées

Une seule ouverture, pour g seule. Phrases colorées, modèle en place puis g :

| Contrôle | En place | g | Verdict |
|---|---|---|---|
| Historique, à problème | 72 sur 90 (80 %) | 81 (90 %) | 4 : remplie |
| Historique, anodines | 43 sur 97 (44 %) | 23 (24 %) | **5 : manquée** (15 % au plus) |
| Fictif, questions à problème | 42 sur 50 | 49 | 6 : remplie |
| Fictif, questions anodines | 19 sur 50 | 8 | 6 : remplie |
| Fictif, longues à problème | 46 sur 50 | 46 | 6 : remplie |
| Fictif, longues anodines | 25 sur 48 | 4 | 6 : remplie |
| Taille compressée | 851 Ko (avec lexiques) | 1 595 260 octets | **7 : manquée** (1,5 Mo au plus) |

Aucune mesure des contrôles ne recule. Le modèle n'est pas adopté : la règle demandait les sept conditions. Ces contrôles ont servi et ne sont plus neufs ; un nouvel essai demandera un contrôle neuf.

## Décision du porteur : adopter g, allégée, si elle reste aussi bonne

Le 23 décembre 2026, le porteur accepte d'adopter g malgré la condition 5 manquée (24 % des anodines historiques colorées pour 15 % visés, contre 44 % aujourd'hui). **C'est un écart à la règle fixée d'avance**, décidé après avoir vu les contrôles. L'objectif de 15 % reste à atteindre.

Allègement, fixé avant la mesure : `N+llm+ajout-g-leger3` (poids sous 0,03 retirés, deux décimales) ; si elle échoue, `-leger2` (0,02). Adoption si :

1. conditions 1 à 3 durcies remplies sur les 25 plis, face au modèle en place ;
2. jeu de mesure : aucun type sous le modèle en place, pas plus d'anodines colorées ;
3. contrôles, déjà ouverts, employés comme simple vérification : aucune ligne moins bonne que le modèle en place ;
4. 1,5 Mo compressé au plus.

### Versions allégées : refusées toutes les deux

Phrases de plus de 20 mots : −2,1 points pour `-leger3`, −2,4 pour `-leger2`, 2 permis. Sur 375 passages, cela fait 8 et 9 repérages perdus, contre 7 pour g. Le reste est rempli (882 224 et 1 065 390 octets ; jeu de mesure accepté ; aucune ligne des contrôles sous le modèle en place).

### g dans un format plus compact, sans changer un seul poids

Écrit avant la mesure. Le fichier de g range chaque poids avec son numéro de trait. En séparant les numéros (écarts successifs) et les poids (entiers, en millièmes), il passe de 1 595 260 à environ 768 000 octets compressés. Les poids et donc les réponses sont identiques : ce n'est pas une nouvelle variante.

Les plis ont mesuré g avant l'arrondi de l'export habituel (seuil 0,01, trois décimales). `N+llm+ajout-g-livre` mesure la version exacte à livrer. Adoption si elle remplit les quatre points ci-dessus, **limite de 2 points comprise**. Sinon, rien n'est adopté et la suite revient au porteur : aucun autre allègement ne sera essayé.

### Adopté dans la branche, pas encore en ligne

`N+llm+ajout-g-livre` remplit les quatre points : objectif +0,043 [+0,022 ; +0,063], fausses alertes −3,5 points [−5,8 ; −1,2], pire groupe −1,9 (21 mots et plus) ; jeu de mesure accepté ; aucune ligne des contrôles sous le modèle en place ; 767 520 octets au format compact, poids identiques.

Nom des critères, que la règle ne surveillait pas : F1 moyen de 0,33 à 0,38 ; 26 critères sur 32 progressent. Reculs : A5 −0,04, B5 −0,03, B4 −0,02, A3 −0,01 ; G1 et D3 ne bougent pas (−0,003 au plus).

Quatre des cinq exemples de la page changent d'analyse. Leurs réponses enregistrées doivent être refaites avant la mise en ligne ; d'ici là, `test_exemples_et_mesures_du_depot` échoue, comme prévu.

Le 23 décembre 2026, avec l'accord du porteur, les quatre exemples ont été renvoyés à GPT-6.1 Sol, une fois chacun : 1,56 centime en tout. La suite de tests passe en entier. Aucun exemple ne montre plus le LLM corriger une fausse alerte : « Tu es un amour d'avoir préparé le dîner hier. » n'est plus colorée. Ils montrent en revanche trois phrases manquées par le petit modèle et repérées par le LLM.
