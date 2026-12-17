# Taxonomies du traitement automatique des langues (TAL)

> Fiche du corpus de connaissances MotMiroir · rédigée le 2026-12-17 · niveau de preuve : sans objet

## En bref

Depuis le début des années 2010, la linguistique computationnelle construit des corpus annotés et des classifieurs pour repérer automatiquement des formulations jugées impolies, toxiques, insultantes, condescendantes ou annonciatrices d’un conflit. Ce n’est pas une méthode de communication mais un ensemble de taxonomies, de guides d’annotation et de mesures, conçus surtout pour la modération des espaces publics en ligne : Wikipédia, Reddit, Twitter, commentaires de presse. Les travaux fondateurs sont anglophones : le modèle computationnel de la politesse de Danescu-Niculescu-Mizil et ses collègues [DANESCU-NICULESCU-MIZIL-2013], les jeux de données de Jigsaw sur les attaques personnelles et la toxicité [WULCZYN-2017 ; BORKAN-2019], la distinction entre discours de haine et langage offensant [DAVIDSON-2017], les corpus de condescendance [WANG-2019 ; PEREZ-ALMENDROS-2020] et les conversations qui dérapent [ZHANG-2018]. Des ressources francophones existent, notamment sur la cyberagression entre adolescents et le sexisme [OLLAGNIER-2022 ; CHIRIL-2020]. Ces travaux classent sans conseiller. Leur apport principal pour MotMiroir tient à leurs catégories détectables, à leurs échelles de score et aux mesures d’accord entre annotateurs, qui montrent quelles catégories des personnes reconnaissent de façon fiable.

## Modèle

**Principe commun.** Une catégorie est définie dans un guide d’annotation. Des personnes, souvent des travailleurs de plateformes de micro-tâches (Amazon Mechanical Turk, CrowdFlower devenu Figure Eight), étiquettent des textes. On mesure leur accord, on agrège leurs jugements, puis on entraîne un modèle à reproduire l’étiquette agrégée. La catégorie vaut donc ce que vaut l’accord humain qui la fonde. Les auteurs comparent d’ailleurs souvent leur modèle à un annotateur humain plutôt qu’à une vérité absolue [WULCZYN-2017 ; PRICE-2020].

**Politesse computationnelle.** Danescu-Niculescu-Mizil et ses collègues ont fait noter des requêtes adressées entre éditeurs de Wikipédia et entre utilisateurs de Stack Exchange : 4 353 et 6 604 requêtes annotées, chacune par cinq personnes, sur une échelle continue [DANESCU-NICULESCU-MIZIL-2013, p. 251-252]. Les notes sont normalisées par annotateur, puis moyennées. Le score obtenu va de l’impoli au poli. Les auteurs dérivent de la théorie de Brown et Levinson une vingtaine de stratégies repérables automatiquement, comme la gratitude, la déférence, les excuses, l’indirection, les atténuateurs (*hedges*) et les modaux contrefactuels. Ils mesurent ensuite l’association de chacune avec la politesse perçue [DANESCU-NICULESCU-MIZIL-2013, p. 252-254]. Leur classifieur atteint 83,8 % d’exactitude sur Wikipédia contre 86,7 % pour des humains, et 78,2 % contre 80,9 % sur Stack Exchange [DANESCU-NICULESCU-MIZIL-2013, p. 255].

**Attaques personnelles et toxicité (Jigsaw).** L’équipe Jigsaw et Wikimedia a fait étiqueter plus de 100 000 commentaires de pages de discussion de Wikipédia, chacun par au moins dix personnes, pour la présence d’une attaque personnelle [WULCZYN-2017]. L’étiquette peut rester une proportion : un commentaire jugé attaquant par 7 annotateurs sur 10 reçoit 0,7. Le score du modèle s’interprète alors comme la part prévue de lecteurs qui y verraient une attaque [WULCZYN-2017]. L’API Perspective a généralisé cette logique. La toxicité y est définie comme un commentaire grossier, irrespectueux ou déraisonnable, susceptible de faire quitter une discussion [JIGSAW-SD]. L’API propose aussi des attributs comme toxicité sévère, attaque identitaire, insulte, grossièreté et menace [PERSPECTIVE-SD]. Le jeu Civil Comments compte environ 1,8 million de commentaires notés pour la toxicité sur quatre niveaux : très toxique, toxique, difficile à dire, non toxique. Environ 450 000 sont aussi annotés pour les identités mentionnées [BORKAN-2019]. Google a annoncé l’arrêt de l’API Perspective, qui reste active jusqu’au 31 décembre 2026 [JIGSAW-2026].

**Haine et langage offensant.** Davidson et ses collègues séparent trois classes dans des tweets : discours de haine, langage seulement offensant, ni l’un ni l’autre. La haine est définie comme un langage qui exprime la haine envers un groupe visé ou cherche à le dénigrer, l’humilier ou l’insulter [DAVIDSON-2017, p. 1]. Sur 24 802 tweets, seuls 5 % sont jugés haineux par la majorité des annotateurs. Les mots grossiers ne suffisent donc pas à signaler la haine [DAVIDSON-2017, p. 2].

**Conversations « saines » et « malsaines ».** Price et ses collègues, en lien avec Jigsaw, élargissent la notion de toxicité. Environ 44 000 commentaires de presse canadienne sont étiquetés « sain » ou « malsain », avec six sous-attributs binaires : hostile ; antagoniste, insultant, provocateur ou trolleur ; méprisant (*dismissive*) ; condescendant ou paternaliste ; sarcastique ; généralisation injuste [PRICE-2020, p. 114-115]. Ces attributs se recouvrent souvent. L’annotation est donc multi-étiquettes.

**Condescendance.** TalkDown part de paires commentaire-réponse de Reddit où la réponse cite un passage du commentaire et l’accuse de condescendance. Des annotateurs vérifient si la réponse juge bien ce passage condescendant [WANG-2019, p. 3711-3712]. Wang et Potts soulignent que la condescendance n’est souvent pas ouvertement négative et peut contenir des éloges peu sincères. Elle repose sur un conflit de présupposés sur le statut des deux interlocuteurs [WANG-2019, p. 3711]. *Don’t Patronize Me!* annote plus de 10 000 paragraphes de presse anglophone parlant de groupes vulnérables. Les auteurs y décrivent un langage paternaliste souvent inconscient et bien intentionné. Les passages repérés sont classés en sept catégories, regroupées en trois familles : le sauveur (rapport de pouvoir déséquilibré, solution superficielle), l’expert (présupposition, voix d’autorité) et le poète (métaphore, compassion, misère valorisée) [PEREZ-ALMENDROS-2020, p. 5891 et 5894-5895].

**Conversations qui dérapent.** Zhang et ses collègues construisent 1 270 conversations de pages de discussion de Wikipédia, appariées par page : la moitié restent civiles, l’autre moitié commencent civilement puis aboutissent à une attaque personnelle [ZHANG-2018, p. 1353]. Ils cherchent dans le seul premier échange des signes du dérapage à venir. Ils utilisent les stratégies de politesse et des « types d’amorce » extraits sans supervision [ZHANG-2018, p. 1354-1355].

**Travaux francophones.** Chiril et ses collègues annotent environ 12 000 tweets français pour le sexisme. Ils distinguent l’assertion adressée à la cible, l’assertion descriptive à la troisième personne et le récit d’un acte sexiste subi [CHIRIL-2020, sections 3 et 4]. CyberAgressionAdo recueille des conversations de groupe agressives, jouées par des lycéens de 16 à 18 ans dans un jeu de rôle encadré. Les annotations couvrent le rôle de l’auteur, la cible, la présence de haine, le type de violence verbale (blâme, injure, menace, dénigrement, autre) et l’humour [OLLAGNIER-2022, p. 869-871]. La version 2 ajoute des couches pragmatiques : intention du message (attaque, défense, contre-discours, incitation, manipulation de type *gaslighting*…) et contexte [OLLAGNIER-2024a]. La version large réunit 5 789 messages annotés sur six couches, publiée dans le numéro 65(3) de la revue TAL consacré au discours de haine [OLLAGNIER-2024b ; BATTISTELLI-2024]. Un ensemble agrégé réunit cinq jeux français sur la haine, soit 18 071 messages, dont CyberAgressionAdo et le corpus de Chiril [TONNEAU-2024].

**Renvoi.** La détection automatique des distorsions cognitives (pensée tout ou rien, lecture de pensée, étiquetage…) relève aussi du TAL. Elle est traitée dans la fiche `distorsions-cognitives`.

## Ce que l’approche juge problématique dans une formulation

Les exemples sont inventés. Les termes entre parenthèses sont ceux des auteurs. Plusieurs catégories viennent de corpus publics et sont signalées comme telles.

| Phénomène (terme des auteurs) | Définition ou signal selon la source | Exemple fictif |
|---|---|---|
| Question directe dans une requête (*direct question*) | Associée à une politesse perçue plus faible [DANESCU-NICULESCU-MIZIL-2013, p. 254] ; plus fréquente au début des conversations qui dérapent [ZHANG-2018, p. 1355] | « Pourquoi le devis n’est toujours pas envoyé ? » |
| Deuxième personne en début de phrase (*2nd person start*) | Perçue comme impolie, à l’inverse du « vous » inséré dans une tournure indirecte [DANESCU-NICULESCU-MIZIL-2013, p. 254] ; signe de dérapage [ZHANG-2018, p. 1355] | « Tu aurais dû prévenir avant. » |
| « S’il te plaît » en tête de phrase (*please start*) | Signale une injonction directe ; la politesse paraît alors peu sincère [DANESCU-NICULESCU-MIZIL-2013, p. 253-254] | « S’il vous plaît, rangez vos poubelles. » |
| Marqueur de factualité (*factuality*) | Associé à l’impolitesse, à l’opposé des atténuateurs [DANESCU-NICULESCU-MIZIL-2013, p. 253-254] | « En fait, le règlement est clair. » |
| Lexique négatif (*negative lexicon*) | Abîme la relation, politesse perçue plus faible [DANESCU-NICULESCU-MIZIL-2013, p. 253-254] | « Votre réponse est franchement décevante. » |
| Toxicité (*toxicity*) | Commentaire grossier, irrespectueux ou déraisonnable qui pousse à quitter la discussion [JIGSAW-SD] | « Ton avis, franchement, on s’en passe. » |
| Attaque personnelle (*personal attack*) | Attaque dirigée contre un participant à la discussion [WULCZYN-2017 ; ZHANG-2018] | « Tu es vraiment le roi des incapables. » |
| Insulte, grossièreté, menace (*insult*, *profanity*, *threat*) | Attributs distincts de la toxicité dans l’API Perspective [PERSPECTIVE-SD] | « Recommencez et vous le regretterez. » |
| Langage offensant sans haine (*offensive language*) | Termes injurieux sans viser un groupe ; à distinguer de la haine [DAVIDSON-2017] | « Quelle journée pourrie, ce chantier. » |
| Discours de haine, attaque identitaire (*hate speech*, *identity attack*) | Haine ou dénigrement d’un groupe ou d’une personne pour son identité [DAVIDSON-2017 ; PERSPECTIVE-SD] | « Chez vous, on ne sait pas se tenir, c’est culturel. » |
| Hostile ; antagoniste ou provocateur (*hostile* ; *antagonistic, insulting, provocative or trolling*) | Commentaires agressifs ou qui cherchent à blesser ou provoquer [PRICE-2020] | « Continue comme ça, on verra bien qui rira. » |
| Méprisant (*dismissive*) | Balaie la contribution de l’autre, même implicitement [PRICE-2020, p. 119] | « Bon, ce n’est pas le sujet, passons. » |
| Condescendant, paternaliste (*condescending*, *patronising*) | Présuppose un statut supérieur, parfois sous un éloge peu sincère [WANG-2019, p. 3711 ; PRICE-2020] | « Je vais reprendre lentement, ce n’est pas si compliqué. » |
| Sarcastique (*sarcastic*) | Le sens dérisoire repose sur ce que l’auteur juge évidemment faux [PRICE-2020, p. 121] | « Bravo pour l’organisation, vraiment impeccable. » |
| Généralisation injuste (*unfair generalisation*) | Attribution abusive d’un trait à tout un ensemble [PRICE-2020] | « Les propriétaires ne pensent qu’à l’argent. » |
| Paternalisme envers un groupe vulnérable (*patronizing and condescending language*) | Sauveur, expert ou poète : pouvoir déséquilibré, présupposition, voix d’autorité, compassion appuyée [PEREZ-ALMENDROS-2020] | « Ces familles ont tant besoin qu’on leur montre l’exemple. » |
| Blâme de la victime (*blaming*) | Faire croire à la cible qu’elle est responsable de l’agression subie [OLLAGNIER-2022, p. 871] | « Si tu ne t’étais pas plainte, on t’aurait laissée tranquille. » |
| Injure (*name-calling*) | Langage dénigrant qui atteint l’estime de soi [OLLAGNIER-2022, p. 871] | « Espèce de bon à rien. » |
| Dénigrement (*denigration*) | Remarques dures, non constructives, destinées à faire se sentir mal [OLLAGNIER-2022, p. 871] | « Avec ton niveau, tu ferais mieux de te taire. » |
| Agression voilée (*covert aggression*) | Agression par ironie, sarcasme, question rhétorique, euphémisme ou exagération [OLLAGNIER-2024a] | « Tu es sûr d’avoir lu le contrat, toi ? » |

Le *français* pose des questions que ces corpus anglophones ne traitent pas. Les traits « deuxième personne » de Danescu-Niculescu-Mizil ne distinguent pas « tu » et « vous », qui portent en français une part de la politesse. L’adaptation de ces traits au français est une lecture des rédacteurs, non un résultat publié.

## Ce qu’elle conseille

Ces travaux classent sans conseiller. Ils décrivent ce que des lecteurs perçoivent comme impoli, toxique ou condescendant, mais ne proposent ni démarche ni formulation de remplacement. Danescu-Niculescu-Mizil et ses collègues montrent par exemple que la gratitude, la déférence, l’indirection et les modaux contrefactuels (« pourriez-vous ») vont de pair avec une politesse perçue plus forte [DANESCU-NICULESCU-MIZIL-2013, p. 253-254]. C’est une corrélation observée sur des requêtes en ligne, pas une recommandation. Le modèle de Perspective est explicitement présenté comme inadapté à une modération entièrement automatique : des humains doivent corriger ses erreurs [JIGSAW-SD]. Price et ses collègues mentionnent, parmi les usages possibles, des systèmes qui incitent les utilisateurs à des échanges plus sains, sans en tester aucun [PRICE-2020, p. 114].

Une branche voisine étudie en revanche la **reformulation automatique** :

- **Transfert de politesse.** Madaan et ses collègues réécrivent des phrases non polies en phrases polies en préservant le sens. Leur méthode repère d’abord les marqueurs de style, puis génère la phrase cible. Elle est évaluée automatiquement et par des humains sur la grammaticalité, la conservation du sens et le transfert de style [MADAAN-2020].
- **Détoxification.** ParaDetox réunit plus de 10 000 phrases toxiques anglaises et leurs paraphrases neutres écrites par des personnes. Les modèles entraînés sur ces paires dépassent les méthodes non supervisées [LOGACHEVA-2022]. SynthDetoxM produit 16 000 paires en allemand, français, espagnol et russe, réécrites par des LLM en apprentissage à quelques exemples. Des modèles entraînés sur ces données synthétiques font mieux que sur des paires humaines multilingues [MOSKOVSKIY-2025].

Illustration des rédacteurs, non tirée des corpus : « Ton rapport est nul, refais-le. » deviendrait *Ton rapport mérite d’être repris ; peux-tu le revoir d’ici jeudi ?* Ces travaux évaluent la neutralité du style et la conservation du sens. Ils ne mesurent pas l’effet de la reformulation sur le destinataire.

## Gradation

Ces travaux proposent plusieurs façons de graduer, qui ne mesurent pas la même chose.

- **Score continu moyen.** La politesse est une moyenne de notes normalisées par annotateur. Les extrêmes sont fiables : les cinq annotateurs s’accordent sur le caractère poli ou impoli de 62 % des requêtes du quart le moins poli et de 51 % du quart le plus poli sur Wikipédia. Au milieu, l’accord tombe à 3 à 8 % [DANESCU-NICULESCU-MIZIL-2013, p. 252]. Les auteurs n’entraînent donc leur classifieur que sur les quarts extrêmes.
- **Proportion de lecteurs.** Chez Jigsaw, le score d’un commentaire prédit la part de lecteurs qui y verraient une attaque ou une toxicité [WULCZYN-2017]. Un score élevé signifie un accord large, pas une violence plus forte. La toxicité sévère est un attribut distinct, moins sensible aux formes légères comme un juron employé positivement [PERSPECTIVE-SD].
- **Niveaux ordinaux.** Civil Comments distingue « très toxique » et « toxique » [BORKAN-2019]. *Don’t Patronize Me!* combine les notes de deux annotateurs (absent, limite, net) en une échelle de 0 à 4. Le désaccord partiel y devient un degré intermédiaire [PEREZ-ALMENDROS-2020, p. 5896].
- **Cible et adresse.** Chiril et ses collègues ordonnent les assertions selon qu’elles s’adressent à la personne visée, la décrivent à la troisième personne ou rapportent un acte subi. Ils jugent que la troisième personne a probablement un impact moindre que la deuxième, et que le récit d’un acte sexiste n’est pas sexiste [CHIRIL-2020, sections 3 et 4]. Davidson et ses collègues distinguent l’offense diffuse de la haine qui vise un groupe [DAVIDSON-2017].
- **Escalade.** Dans les conversations qui dérapent, les marqueurs directs du premier message s’accentuent quand l’interlocuteur répond en repoussant [ZHANG-2018, p. 1356-1357]. Le risque tient à la dynamique de l’échange autant qu’à une phrase.
- **Rapport de statut.** Une même phrase peut être amicale entre pairs et condescendante d’un client envers un employé [WANG-2019, p. 3711].

Lecture des rédacteurs, à confirmer : on peut ordonner les signaux du plus discret au plus lourd. On aurait d’abord les marqueurs de directivité (question directe, « tu » initial), puis le mépris, le sarcasme et la condescendance. Viendraient ensuite la généralisation injuste et l’insulte, enfin la menace et l’attaque identitaire. Aucun des travaux lus ne propose cet ordre commun.

## Limites et critiques

- **Accord faible sur les catégories subtiles.** Sur des tweets allemands, l’accord sur la présence d’un discours de haine va de α = 0,18 à 0,29, loin des seuils de 0,67 à 0,80 que recommande Krippendorff. Montrer une définition aux annotateurs ne l’améliore pas [ROSS-2016]. Les attributs de Price et ses collègues obtiennent α = 0,31 à 0,39, et la question « sain ou malsain » 0,26 [PRICE-2020, p. 119-120]. Les attaques personnelles de Wikipédia obtiennent α = 0,45 [WULCZYN-2017]. Une revue de 63 jeux de données note que l’accord est souvent faible, surtout au-delà d’une étiquette binaire, et que l’ironie, la calomnie et l’intention sont particulièrement difficiles à annoter [VIDGEN-2020].
- **Le désaccord n’est pas seulement du bruit.** Price et ses collègues jugent que l’alpha suppose à tort que tout désaccord réduit la fiabilité. Pour des attributs subjectifs, il reflète aussi des lectures raisonnables différentes [PRICE-2020, p. 119]. Ollagnier classe les désaccords en négligence, ambiguïté, information manquante et subjectivité. L’intention et le contexte relèvent plutôt de l’ambiguïté [OLLAGNIER-2024a].
- **Biais d’annotation et de modèle.** Des marqueurs de l’anglais afro-américain sont associés à la toxicité dans plusieurs corpus, et les modèles reproduisent ce biais [SAP-2019]. Les croyances et l’identité des annotateurs influencent leurs notes : les annotateurs plus conservateurs jugent moins toxique le langage anti-Noirs et plus toxique l’anglais afro-américain [SAP-2022]. Les premiers modèles de toxicité associaient à tort certains termes d’identité, comme « gay », à la toxicité [BORKAN-2019]. Un lexique de mots haineux classe mal la haine et sur-détecte l’offense [DAVIDSON-2017].
- **Dépendance au contexte.** La condescendance est souvent impossible à détecter dans un énoncé isolé ; ajouter le contexte améliore le modèle de 3 à 4 points de F1 [WANG-2019, p. 3712]. Dans le corpus de Price, les commentaires ont été jugés sans l’article ni la discussion [PRICE-2020, p. 121]. Un acte sexiste rapporté contient des mots sexistes sans être sexiste [CHIRIL-2020].
- **Des catégories pensées pour la modération publique.** Les sources sont Wikipédia, Reddit, Twitter et les commentaires de presse. La question posée est presque toujours celle d’un tiers : ce commentaire a-t-il sa place dans la discussion ? Le destinataire réel n’est pas interrogé. Les catégories d’identité et de haine visent des groupes, rarement la relation privée entre deux personnes. *Don’t Patronize Me!* porte sur des articles de presse, pas sur des messages.
- **Anglais d’abord, et des données jouées.** Presque tous les corpus fondateurs sont anglophones. Le corpus de Price limite ses annotateurs à certains pays anglophones [PRICE-2020, p. 121]. CyberAgressionAdo, la ressource française la plus proche de conversations privées, repose sur des jeux de rôle et ne compte que 19 conversations dans ses deux premières versions [OLLAGNIER-2022 ; OLLAGNIER-2024a].
- **Accords élevés à petite échelle.** Les accords les plus élevés viennent d’annotateurs formés, sur peu de données : κ supérieur à 0,9 pour CyberAgressionAdo, mesuré sur quatre conversations [OLLAGNIER-2022, p. 871], et κ = 0,71 à 0,72 pour le corpus de sexisme, sur 1 000 tweets [CHIRIL-2020, section 4]. Les couches d’intention n’atteignent que 0,46 au premier tour, puis 0,79 après révision du guide [OLLAGNIER-2024a].
- **Dépendance à une infrastructure privée.** L’API Perspective a servi d’étalon de la toxicité pendant des années, et Google la ferme fin 2026 [JIGSAW-2026]. Une étude de 241 articles relève des conclusions qui dépassaient ce que l’outil permettait, des résultats déplacés par des réentraînements silencieux et des écarts mesurables mais inexpliqués [HARTMANN-2026].

## Preuves disponibles

**Niveau retenu : sans objet.** Le barème porte sur l’efficacité d’une approche pour la communication ou les relations. Ces taxonomies ne sont pas des interventions : aucune étude ne teste si les éviter améliore un échange. Ce qui se mesure ici, c’est la **fiabilité** des catégories (des personnes s’accordent-elles à les reconnaître ?) et leur **validité** (le modèle reproduit-il ce jugement, le score prédit-il une conséquence réelle ?). Le tableau résume ces mesures.

| Corpus | Données | Accord entre annotateurs | Modèle et humains |
|---|---|---|---|
| Politesse [DANESCU-NICULESCU-MIZIL-2013] | 10 957 requêtes en anglais, 5 notes chacune | Corrélation par paires nettement supérieure au hasard ; accord unanime de 3 à 62 % selon le quart | 83,8 % contre 86,7 % (humains) sur Wikipédia |
| Attaques personnelles [WULCZYN-2017] | Plus de 100 000 commentaires, 10 notes chacun | α = 0,45 | Modèle comparé à un groupe d’annotateurs |
| Haine et offense [DAVIDSON-2017] | 24 802 tweets, au moins 3 notes | 92 % (indicateur de la plateforme) | Précision 0,44 et rappel 0,61 pour la haine |
| Haine, réfugiés [ROSS-2016] | Tweets allemands, deux groupes d’environ 25 et 31 participants | α = 0,18 à 0,29 | — |
| Conversations malsaines [PRICE-2020] | Environ 44 000 commentaires, 3 à 5 notes | α = 0,26 à 0,39 | AUC du modèle 0,64 à 0,84, celle d’un annotateur 0,62 à 0,76 |
| TalkDown [WANG-2019] | 4 992 paires annotées | κ de Fleiss = 0,593 | Macro-F1 d’environ 0,65 à 0,68 avec contexte |
| *Don’t Patronize Me!* [PEREZ-ALMENDROS-2020] | 10 637 paragraphes, 2 annotateurs et un arbitre | κ = 0,41 (0,61 sans les cas limites) ; 48 à 67 % selon la catégorie | F1 de 0,71 au mieux pour la détection |
| Conversations qui dérapent [ZHANG-2018] | 1 270 conversations | 67,8 % pour l’attaque finale ; 87,5 % pour le départ civil | 61,6 % (traits pragmatiques) contre 72 % (humains) |
| Sexisme en français [CHIRIL-2020] | 11 834 tweets, 5 annotateurs sur 1 000 | κ = 0,71 à 0,72 | — |
| CyberAgressionAdo v1 et v2 [OLLAGNIER-2022 ; OLLAGNIER-2024a] | 19 conversations jouées | κ > 0,9 (v1) ; 0,66 à 0,84 après révision (v2) | — |

Plusieurs points ressortent :

- **Le jugement humain est un plafond bas pour les catégories subtiles.** Pour la condescendance et le mépris, un annotateur pris seul obtient une AUC de 0,68 à 0,72 face aux autres. Le modèle fait parfois mieux, sauf pour le sarcasme [PRICE-2020, p. 121].
- **La validité prédictive est modeste mais réelle.** Le premier échange d’une conversation permet de deviner, mieux que le hasard, si elle tournera à l’attaque. Les humains y parviennent dans 72 % des cas, un modèle à 61,6 % [ZHANG-2018, p. 1357]. Les politesses de départ annoncent donc un risque, sans le déterminer.
- **Validité sociale.** Les éditeurs de Wikipédia les plus polis ont plus de chances d’être élus administrateurs, et deviennent moins polis une fois élus [DANESCU-NICULESCU-MIZIL-2013, p. 256-257].
- **Ce qui n’a jamais été mesuré dans les travaux lus.** La réception par le destinataire réel d’un message privé. L’effet sur cette réception d’une phrase reformulée selon ces catégories. L’accord d’annotateurs francophones sur la condescendance, le mépris ou le sarcasme en français. La seule étude du corpus qui mesure une réaction de destinataires, la défensive prévue face à un message écrit, ne relève pas du TAL [ROGERS-2018].

## Intérêt pour MotMiroir

Cette section est une interprétation des rédacteurs, distincte de ce que disent les sources.

**Pour les catégories.** Les catégories de Price et ses collègues sont les plus proches de ce que MotMiroir veut signaler : mépris, condescendance, sarcasme, généralisation injuste, hostilité et provocation. Elles visent la formulation plutôt que l’interdit, et sont multi-étiquettes comme le classifieur prévu [PRICE-2020]. Le blâme de la victime, le dénigrement et l’agression voilée de CyberAgressionAdo sont aussi pertinents pour les messages privés [OLLAGNIER-2022 ; OLLAGNIER-2024a]. En revanche, l’attaque identitaire, la haine et la grossièreté visent la modération publique. Elles seront rares dans un brouillon privé, et un juron entre proches n’est pas forcément un problème. Leur α de 0,26 à 0,45 dans les meilleurs cas incite à garder peu de catégories, bien définies, et à mesurer l’accord sur le corpus de MotMiroir avant de les retenir.

**Pour le score.** Trois enseignements :
- un score défini comme la part de lecteurs gênés, à la manière de Jigsaw, est plus facile à annoter et à interpréter qu’une intensité absolue [WULCZYN-2017] ;
- la zone intermédiaire est la moins fiable [DANESCU-NICULESCU-MIZIL-2013, p. 252], ce qui justifie le choix du cahier des charges de rester silencieux sous le seuil et de s’abstenir en cas de doute ;
- l’adresse directe à la deuxième personne et la cible (la personne, un groupe, un fait rapporté) modulent la difficulté [CHIRIL-2020 ; DAVIDSON-2017].
Les marqueurs de Danescu-Niculescu-Mizil, adaptés au français, pourraient servir de traits explicables au régresseur. Il faudrait alors vérifier sur des données françaises ce que font « tu » et « vous ».

**Pour les conseils.** Ces travaux n’en fournissent pas. Les stratégies associées à la politesse perçue (remercier, atténuer, poser la demande au conditionnel) peuvent inspirer des conseils génériques. Il faut toutefois les présenter comme des tendances observées, non comme des règles. La reformulation automatique, polie ou détoxifiée, relève du LLM facultatif : le cahier des charges exclut toute réécriture automatique par l’IA locale [MADAAN-2020 ; LOGACHEVA-2022 ; MOSKOVSKIY-2025].

**Ce qui ne s’applique pas à un message écrit privé.** L’annotation par des tiers anonymes ne dit pas comment le destinataire réel recevra le message. La prédiction du dérapage suppose une conversation suivie, alors que MotMiroir analyse un brouillon. Le cas du discours rapporté rejoint le cahier des charges : une phrase qui cite quelqu’un ne devrait pas être colorée comme si l’auteur la prenait à son compte [CHIRIL-2020].

**Accords et désaccords avec d’autres approches.**
- **Généralisation.** La généralisation injuste rejoint la généralisation exagérée repérée par la CNV et par les approches cognitives.
- **Pronom « tu ».** Le « tu » en début de phrase associé à l’impolitesse et au dérapage converge avec les études sur les messages en « je » et en « tu » [ROGERS-2018]. Le français complique la comparaison.
- **Atténuation.** Les atténuateurs sont associés à la politesse perçue [DANESCU-NICULESCU-MIZIL-2013]. Les approches d’affirmation de soi peuvent juger qu’une demande trop atténuée manque de clarté. C’est un désaccord potentiel à vérifier dans les fiches concernées.
- **Phénomènes propres au TAL.** Le sarcasme, le mépris et l’agression voilée sont peu nommés par les méthodes de communication. Les annotateurs de Price ne les associent pourtant guère au caractère malsain d’un commentaire [PRICE-2020, p. 119]. Leur place dans le score reste donc à discuter.
- **Absence du ressenti.** Ces taxonomies ignorent la qualité de l’expression émotionnelle, au cœur de la CNV ou de l’EFT. Elles ne classent que ce qui risque de heurter.

## Sources

- BATTISTELLI-2024 : résumé ou notice seulement (sommaire du numéro)
- BORKAN-2019 : partiellement lu (introduction, section sur le jeu de données)
- CHIRIL-2020 : partiellement lu (sections 3 et 4)
- DANESCU-NICULESCU-MIZIL-2013 : partiellement lu (sections 1 à 4, résultats de la section 5)
- DAVIDSON-2017 : partiellement lu (introduction, données, résultats)
- HARTMANN-2026 : résumé ou notice seulement
- JIGSAW-2026 : lu en entier
- JIGSAW-SD : partiellement lu (fiche du modèle de toxicité anglais)
- LOGACHEVA-2022 : résumé ou notice seulement
- MADAAN-2020 : résumé ou notice seulement
- MOSKOVSKIY-2025 : résumé ou notice seulement
- OLLAGNIER-2022 : partiellement lu (sections 4 et 5)
- OLLAGNIER-2024a : partiellement lu (résumé, introduction, section 3)
- OLLAGNIER-2024b : résumé ou notice seulement
- PEREZ-ALMENDROS-2020 : partiellement lu (sections 1 à 5)
- PERSPECTIVE-SD : résumé ou notice seulement
- PRICE-2020 : partiellement lu (sections 1 à 6)
- ROGERS-2018 : partiellement lu (méthodes, résultats, limites)
- ROSS-2016 : partiellement lu (méthodes et résultats)
- SAP-2019 : partiellement lu (résumé et introduction)
- SAP-2022 : résumé ou notice seulement
- TONNEAU-2024 : résumé ou notice seulement (fiche du jeu de données agrégé)
- VIDGEN-2020 : partiellement lu (environ les deux tiers de l’article)
- WANG-2019 : partiellement lu (sections 1 à 3)
- WULCZYN-2017 : partiellement lu (sections 1 à 4)
- ZHANG-2018 : partiellement lu (sections 1 à 7)

## À vérifier dans l’ouvrage

- Aucune source de cette fiche n’est un livre : rien à vérifier sur papier.
