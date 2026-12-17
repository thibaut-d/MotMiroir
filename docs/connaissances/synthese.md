# Synthèse transversale du corpus de connaissances

Rédigée le 2026-12-17, après les 26 fiches du dossier [approches](approches/), et à partir d’elles seulement.

## 1. Objet et mode d’emploi

Cette synthèse prépare trois décisions de conception de MotMiroir : la liste des catégories du classifieur multi-étiquettes, la définition et l’échelle du score du régresseur, et les pistes de conseils génériques associés à chaque catégorie. Elle **propose sans trancher**. Toutes les décisions reviennent au porteur du projet. La section 8 rassemble les principales, classées par importance ; les questions plus fines restent dans la section 6.

**Plan.** Le tableau des phénomènes (section 2) précède les accords et désaccords (3), ce qui est propre à l’écrit (4), l’échelle du score (5), les catégories candidates (6), la confrontation avec les étiquettes historiques (7) et les questions de décision (8).

**Conventions.**
- Les citations renvoient aux identifiants de [sources.md](sources.md). Une citation signale d’où vient l’information ; le statut de lecture de chaque source y est indiqué. Plusieurs sources ne sont connues que par un résumé : les fiches le signalent, et la synthèse n’en tire pas plus que les fiches.
- Les passages marqués **« Lecture des rédacteurs »** sont des interprétations, des regroupements ou des propositions. Ils ne sont pas affirmés par les sources.
- Tous les exemples sont inventés. Aucune phrase du corpus historique n’est reprise. Les contextes varient (couple, famille, travail, voisinage, administration), car toutes ces situations ont le même poids.
- Les noms des phénomènes et des catégories sont choisis pour ne relever d’aucune méthode particulière. Quand une approche a un terme propre, il figure dans la colonne qui lui est consacrée.
- Le niveau de preuve d’une catégorie suit le barème du [README](README.md) (A à D). Il ne reprend pas le niveau des approches qui l’appuient : il est tiré des études qui portent sur des formulations précises, comme le prévoit la [conception](../superpowers/specs/2026-12-17-corpus-connaissances-design.md).

**Une limite de fond.** Presque aucune étude du corpus ne mesure comment le destinataire réel reçoit un message écrit privé. L’étude la plus proche fait juger par 253 étudiants des messages d’ouverture de conflit écrits [ROGERS-2018]. Les autres preuves portent sur la performance après un retour [KLUGER-1996], sur des enfants [KAMINS-1999], sur des séances cliniques [MAGILL-2018], sur des commentaires publics jugés par des tiers [PRICE-2020] ou sur la lecture du ton [KRUGER-2005]. Aucun niveau de catégorie n’atteint donc A.

## 2. Tableau des phénomènes de formulation

Le tableau regroupe les phénomènes en huit familles. Pour chacun, il indique les approches qui le nomment, sous quel terme, et ce qu’elles conseillent. Les approches sont désignées par le nom court de leur fiche. Un phénomène peut appartenir à plusieurs familles : il n’est rangé que dans une.

Lecture des rédacteurs : le regroupement en familles et les noms neutres sont un choix de la synthèse. Les approches ne découpent pas toutes de la même façon, et certaines ne jugent pas des phrases mais des réponses, des interactions ou des pensées (voir la colonne « Remarque »).

### 2.1 Ce qui vise la personne plutôt que l’acte

| Phénomène | Approches et terme employé | Conseils proposés | Remarque |
|---|---|---|---|
| **Jugement ou étiquette sur la personne** (« tu es… » suivi d’un trait) | cnv : jugement moralisateur, étiquette statique [ROSENBERG-2015, p. 15-17 et 26-28] ; message-je-gordon : juger, étiqueter [GORDON-2018] ; gottman : critique du caractère [WILDE-2026] ; desc-affirmation-de-soi : viser la personne [CISSS-OUTAOUAIS-2024] ; eft-johnson : blâme qui réduit l’autre à ses défauts [JOHNSON-2008, p. 125] ; espere-salome : parler « sur » l’autre [ACLYON-2021] ; faber-mazlish : traiter de [JAIN-SD] ; negociation-raisonnee : personne mêlée au problème [GLASER-SD] ; conversations-cruciales : étiquette [KOLB-2026] ; feedback-sbi : jugement sur la personne, critique de la personne [CCL-2025 ; KAMINS-1999] ; radical-candor : attaque de la personne [SCOTT-2015] ; distorsions-cognitives : étiquetage [ROBINSON-2021] ; entretien-motivationnel : étiquette ou diagnostic [MILLER-2013, p. 8-10] ; cps-sante-publique-france : critique et jugement sur la personne [SPF-2025, p. 153-154] ; politesse-face : acte menaçant la face positive [BROWN-1987] ; taxonomies-tal : attaque personnelle [WULCZYN-2017] | Décrire un acte situé dans le temps [ROSENBERG-2015, p. 30-32 ; CCL-2025] ; décrire plutôt qu’accuser [JAIN-SD] ; dire « j’ai fait une erreur » plutôt que « je suis un idiot » [ROBINSON-2021] | Le phénomène le plus partagé du corpus |
| **Insulte, injure** | gottman : mépris [WILDE-2026] ; eft-johnson : étiquette, insulte [JOHNSON-2008, p. 123] ; dear-man-tcd : attaque [LINEHAN-2015a, fiche 6] ; politesse-face : impolitème [KERBRAT-ORECCHIONI-2010, p. 30-31] ; taxonomies-tal : insulte, injure [PERSPECTIVE-SD ; OLLAGNIER-2022, p. 871] ; cps-sante-publique-france : insulte, vocabulaire grossier [SPF-2025, p. 153-154] | Ne pas compter sur une formule de politesse pour neutraliser une attaque forte [KERBRAT-ORECCHIONI-2010, p. 14-15] | Une métaphore animale dégrade plus qu’une accusation de même force [KERBRAT-ORECCHIONI-2010, p. 31-32] |
| **Mépris, moquerie, rabaissement** | gottman : mépris, le plus destructeur des quatre cavaliers [WILDE-2026] ; conversations-cruciales : attaque, rabaissement [KOLB-2026] ; dear-man-tcd : mépris [LINEHAN-2015a, fiche 6] ; message-je-gordon : ridiculiser [GORDON-2018] ; radical-candor : agressivité odieuse [SCOTT-2015] ; taxonomies-tal : méprisant, dénigrement [PRICE-2020 ; OLLAGNIER-2022, p. 871] ; cps-sante-publique-france : intention de rabaisser [SPF-2025, p. 154] | Culture d’appréciation [GOTTMAN-INSTITUTE-2013] ; écrire sans se rabaisser ni rabaisser l’autre [VOS-2022, p. 3 et 26] | analyse-transactionnelle le rattache à une position de vie, lecture de la fiche à partir de [VOS-2022, p. 3] |
| **Condescendance, aide imposée** | taxonomies-tal : condescendant, paternaliste [WANG-2019, p. 3711 ; PRICE-2020 ; PEREZ-ALMENDROS-2020] ; message-je-gordon : louer, qui peut sembler condescendant [GORDON-2018] ; triangle-karpman : posture de Sauveur [EMERALD-2015] ; politesse-face : hyperpolitesse [KERBRAT-ORECCHIONI-2010, p. 7] | Proposer son aide par une question [EMERALD-2015] | La condescendance dépend du statut des interlocuteurs [WANG-2019, p. 3711] |
| **Comparaison dévalorisante** | cnv : comparaison [ROSENBERG-2015, p. 18-19] ; cps-sante-publique-france : vocabulaire dévalorisant par comparaison [SPF-2025, p. 153-154] | Aucun conseil propre | Le retour comparant aux autres ne modifie pas significativement l’effet du retour sur la performance, dans la méta-analyse [KLUGER-1996] |

### 2.2 Ce qui présente une interprétation comme une certitude

| Phénomène | Approches et terme employé | Conseils proposés | Remarque |
|---|---|---|---|
| **Conclusion présentée comme un fait** | cnv : évaluation mêlée à l’observation [ROSENBERG-2015, p. 26] ; conversations-difficiles : hypothèse de la vérité [CRC-SD] ; conversations-cruciales : histoire présentée comme un fait [KOLB-2026] ; feedback-sbi : opinion à la place du comportement [CCL-2025] ; faber-mazlish : communication évaluative plutôt qu’informative [MAGEAU-2022] ; taxonomies-tal : marqueur de factualité [DANESCU-NICULESCU-MIZIL-2013, p. 253-254] | Commencer par les faits, puis présenter sa conclusion comme une hypothèse [KOLB-2026] ; dire « je pense que » [ROSENBERG-2015, p. 30] ; passer de la certitude à la curiosité [CRC-SD] | Garder l’interprétation, mais la signaler comme telle [KOLB-2026] |
| **Intention, pensée ou motif prêtés à l’autre** | cnv : inférence présentée comme certaine [ROSENBERG-2015, p. 29-30] ; message-je-gordon : interpréter, diagnostiquer [GORDON-2018] ; approche-centree-personne : interpréter [ROGERS-1946] ; espere-salome : pensée prêtée [ACLYON-2021] ; negociation-raisonnee : intention déduite de ses craintes [GLASER-SD] ; conversations-difficiles : intention déduite de l’impact [CRC-SD] ; conversations-cruciales : histoire du méchant [PAHL-2021] ; distorsions-cognitives : lecture de pensée [ROBINSON-2021] ; dear-man-tcd : motif prêté [LINEHAN-2015a, fiche 5a] | Vérifier l’interprétation en la soumettant à l’autre [BECK-2025, p. 3] ; séparer l’impact de l’intention [CRC-SD] ; se demander pourquoi une personne raisonnable agirait ainsi [PAHL-2021] | À dommage égal, un tort jugé intentionnel paraît plus grave [AMES-2013] |
| **Généralisation, absolus** (« toujours », « jamais », « tout le monde ») | cnv : généralisation exagérée [ROSENBERG-2015, p. 31] ; gottman : généralisation [PANGANIBAN-2022] ; conversations-difficiles : absolus [CRC-SD] ; distorsions-cognitives : surgénéralisation [ROBINSON-2021] ; cps-sante-publique-france : généralisation [SPF-2025, p. 153-154] ; taxonomies-tal : généralisation injuste, à propos d’un groupe [PRICE-2020] | Donner la fréquence réelle [ROBINSON-2021] ; décrire un fait daté [ROSENBERG-2015, p. 30-32] | « Toujours » exact reste une observation [ROSENBERG-2015, p. 31] |
| **Prédiction sombre présentée comme certaine** | cnv : prédiction présentée comme certitude [ROSENBERG-2015, p. 30] ; distorsions-cognitives : erreur de prévision [ROBINSON-2021] ; feedback-sbi : retour décourageant [KLUGER-1996] | Présenter la crainte comme une crainte [ROSENBERG-2015, p. 30] | Le retour décourageant a un effet moyen négatif sur la performance [KLUGER-1996, tableau 2] |

### 2.3 Ce qui attribue la faute

| Phénomène | Approches et terme employé | Conseils proposés | Remarque |
|---|---|---|---|
| **Reproche, faute attribuée à l’autre** | conversations-difficiles : blâme [CRC-SD] ; negociation-raisonnee : blâmer l’autre pour le problème [GLASER-SD] ; distorsions-cognitives : blâme [ROBINSON-2021 ; BURNS-2008] ; faber-mazlish : blâmer, accuser [JAIN-SD] ; message-je-gordon : message-tu, juger ou blâmer [WIKIPEDIA-2026b ; GORDON-2018] ; desc-affirmation-de-soi : accusation en « tu » [YALE-2016] ; entretien-motivationnel : confrontation [MOYERS-2016] ; cps-oms : retour avec blâme [WHO-2003, p. 9] ; triangle-karpman : posture de Persécuteur [EMERALD-2015] ; taxonomies-tal : blâme de la victime [OLLAGNIER-2022, p. 871] | Parler de contribution plutôt que de faute, en commençant par la sienne [CRC-SD] ; prendre sa part [GOTTMAN-INSTITUTE-2013] ; parler de soi et de l’effet produit [GLASER-SD] ; message-je en trois parties [WIKIPEDIA-2026b] | Burns fait du blâme la cause principale des conflits, sur une base clinique [BURNS-2008] |
| **Émotion imputée à l’autre** (« tu me rends… ») | cnv : déni de responsabilité [ROSENBERG-2015, p. 19-20] ; espere-salome : ressenti transformé en reproche [ACLYON-2021] | Dire « je suis en colère » [ACLYON-2021] ; relier son sentiment à ce qui compte pour soi [BRINKERHOFF-SD] | |
| **Qui a commencé** (se présenter comme ne faisant que réagir) | palo-alto : ponctuation de la séquence [GRIFFIN-2015, p. 168-169] ; eft-johnson : cycle attaque-défense [JOHNSON-2008, p. 123-125] | Décrire le cercle plutôt que la cause [GRIFFIN-2015, p. 168-169] ; passer au « nous » [JOHNSON-2008, p. 124] | |
| **Défensive, contre-attaque** | gottman : défensive [WILDE-2026] ; desc-affirmation-de-soi : retourner l’attaque [CISSS-OUTAOUAIS-2024] ; eft-johnson : défense et contre-attaque [JOHNSON-2008, p. 123-124] ; conversations-cruciales : histoire de la victime [PAHL-2021] | Prendre sa part [GOTTMAN-INSTITUTE-2013] ; demander des précisions [CISSS-OUTAOUAIS-2024] | Concerne les réponses à un reproche |
| **Impuissance affichée, choix nié** | cnv : déni de responsabilité, par la procédure ou le rôle [ROSENBERG-2015, p. 19-20] ; conversations-cruciales : histoire de l’impuissance [PAHL-2021] ; triangle-karpman : posture de Victime [EMERALD-2015] ; dear-man-tcd : impuissance jouée [LINEHAN-2015a, fiche 7] | Reconnaître son choix [ROSENBERG-2015, p. 21] ; dire son besoin ou son objectif [JIMMINK-2025 ; EMERALD-2015] | Risque de disqualifier une plainte fondée (fiche `triangle-karpman`) |
| **Culpabilisation, reproche de dette** | cps-sante-publique-france : sermon, culpabilisation [SPF-2025, p. 153-154] ; message-je-gordon : moraliser [GORDON-2018] ; triangle-karpman : changement de rôle [KARPMAN-1968] | Aucun conseil propre | Le rattachement de « après tout ce que j’ai fait » au changement de rôle est une lecture de la fiche |

### 2.4 Ce qui contraint

| Phénomène | Approches et terme employé | Conseils proposés | Remarque |
|---|---|---|---|
| **Menace** (sanction, rupture, représailles) | cnv : exigence [ROSENBERG-2015, p. 22] ; message-je-gordon : avertir, menacer [GORDON-2018] ; faber-mazlish : menacer [JAIN-SD] ; negociation-raisonnee : pression psychologique [GLASER-SD] ; dear-man-tcd : menace, y compris voilée [LINEHAN-2015a, fiche 6] ; eft-johnson : menace d’abandon [JOHNSON-2008, p. 124] ; politesse-face : impolitème [KERBRAT-ORECCHIONI-2010, p. 30] ; taxonomies-tal : menace [PERSPECTIVE-SD ; OLLAGNIER-2022, p. 871] ; cps-sante-publique-france : menace [SPF-2025, p. 153-154] ; cps-oms : comportement agressif [WHO-1994, p. 48] | Dire les conséquences calmement, sans exagérer [LINEHAN-2015a, fiche 6] ; préférer les conséquences positives [CISSS-OUTAOUAIS-2024] ; nommer la tactique plutôt que la subir [GLASER-SD] | Les versions de DESC divergent sur les conséquences négatives [YALE-2016 ; CISSS-OUTAOUAIS-2024] |
| **Ultimatum, position non négociable** | negociation-raisonnee : marchandage de positions, à prendre ou à laisser [GLASER-SD] ; conversations-cruciales : contrôle [KOLB-2026] ; dear-man-tcd : demande sans ouverture [LINEHAN-2015a, fiche 5] ; palo-alto : complémentarité rigide [WATZLAWICK-1967] | Dire son intérêt, proposer des options, citer un critère extérieur [GLASER-SD] ; négocier [LINEHAN-2015a, fiche 5] | |
| **Ordre sec, injonction sans adoucissement** | message-je-gordon : ordonner [GORDON-2018] ; faber-mazlish : ordonner [JAIN-SD] ; politesse-face : acte direct sans réparation [BROWN-1987] ; palo-alto : prise de contrôle [ROGERS-1975] ; desc-affirmation-de-soi : demande déguisée en ordre [CISSS-OUTAOUAIS-2024] ; taxonomies-tal : question directe, « s’il vous plaît » initial [DANESCU-NICULESCU-MIZIL-2013, p. 253-254] ; communication-ecrite : directive brève et impersonnelle [ZORN-2021] | Requête au conditionnel avec justification [KERBRAT-ORECCHIONI-2010, p. 7 et 12-13] ; laisser la possibilité de refuser [CISSS-OUTAOUAIS-2024] | cps-sante-publique-france préfère l’impératif à la question, dans un cadre éducatif [SPF-2025, p. 154] |
| **Obligation, leçon de morale** (« tu dois », « tu aurais dû ») | cnv : langage d’obligation [ROSENBERG-2015, p. 19 et 23] ; message-je-gordon : moraliser [GORDON-2018] ; gottman : « tu aurais dû » [PANGANIBAN-2022] ; dear-man-tcd : « tu devrais », jugement moralisateur [LINEHAN-2015a, fiches 5 et 6] ; distorsions-cognitives : les « dois » [SHREEVASTAVA-2021] ; faber-mazlish : sermonner [JAIN-SD] | Dire « je veux » plutôt que « tu devrais » [LINEHAN-2015a, fiche 5] ; exprimer ses valeurs plutôt que condamner [ROSENBERG-2015, p. 17] | Un « dois » peut se passer du verbe devoir [SHREEVASTAVA-2021] |
| **Conseil non sollicité, autonomie niée** | message-je-gordon : conseiller [GORDON-2018] ; approche-centree-personne : conseiller [ROGERS-1957a] ; entretien-motivationnel : persuasion sans permission, réflexe correcteur, autonomie niée [MOYERS-2016 ; MILLER-2013, p. 6-8] ; cnv : obstacle à l’empathie [BRINKERHOFF-SD] | Demander la permission avant de conseiller ; rappeler que la décision revient à l’autre [MOYERS-2016] | Ces réponses ne bloquent que si l’autre est en difficulté [GORDON-2018 ; SPF-2025, p. 170-171] |

### 2.5 Ce qui répond mal à l’autre

| Phénomène | Approches et terme employé | Conseils proposés | Remarque |
|---|---|---|---|
| **Vécu de l’autre nié ou minimisé** | message-je-gordon : rassurer [GORDON-2018] ; approche-centree-personne : rassurer [ROGERS-1957a] ; faber-mazlish : nier le sentiment [KITAZAWA-2023] ; espere-salome : négation de l’émotion [ACLYON-2021] ; negociation-raisonnee : émotion niée [GLASER-SD] ; dear-man-tcd : minimisation [LINEHAN-2015a, fiche 6] ; cps-sante-publique-france : nier ou minimiser [SPF-2025, p. 153-154] ; taxonomies-tal : méprisant [PRICE-2020, p. 119] | Accueillir le sentiment avant de cadrer [KITAZAWA-2023 ; MAGEAU-2022] ; accepter sans approuver [ROGERS-1946] ; valider [LINEHAN-2015a, fiche 6] | Nier une émotion tend à l’intensifier [GLASER-SD] |
| **Question accusatrice ou rhétorique** (« pourquoi tu n’as pas… ») | gottman : question en « pourquoi » [PANGANIBAN-2022] ; message-je-gordon : questionner [GORDON-2018] ; conversations-difficiles : affirmation déguisée en question [CRC-SD] ; taxonomies-tal : question directe, agression voilée [ZHANG-2018, p. 1355 ; OLLAGNIER-2024a] ; entretien-motivationnel : questions fermées en rafale [MOYERS-2016] | Questions ouvertes [MILLER-2013, p. 11] | La question directe est plus fréquente au début des conversations qui dérapent [ZHANG-2018, p. 1355] |
| **Réponse à côté, silence, retrait** | analyse-transactionnelle : transaction croisée [JOHNSTON-SD] ; palo-alto : négation de l’autre, silence [WATZLAWICK-1967 ; GRIFFIN-2015, p. 166-167] ; gottman : retrait [WILDE-2026] ; eft-johnson : retrait [JOHNSON-2008, p. 126] ; conversations-cruciales : évitement [KOLB-2026] | Dire quand on reviendra sur le sujet [GOTTMAN-INSTITUTE-2013] | Une absence ne se voit pas dans une phrase |

### 2.6 Ce qui passe par l’indirect

| Phénomène | Approches et terme employé | Conseils proposés | Remarque |
|---|---|---|---|
| **Ironie, sarcasme** | gottman : mépris, blague sur un défaut [WILDE-2026 ; PANGANIBAN-2022] ; message-je-gordon : ironiser [GORDON-2018] ; conversations-cruciales : masquage [KOLB-2026] ; politesse-face : politesse feinte, polirudesse [SEKERCI-2023 ; KERBRAT-ORECCHIONI-2010, p. 8] ; communication-ecrite : ironie sans indice [KRUGER-2005] ; taxonomies-tal : sarcastique, agression voilée [PRICE-2020, p. 121 ; OLLAGNIER-2024a] ; cps-sante-publique-france : ton ironique [SPF-2025, p. 154] | Relire sa phrase sur le ton inverse [KRUGER-2005] ; réserver le courriel au contenu [BIANCHI-2006] | Rangé du côté du silence par conversations-cruciales [KOLB-2026], du mépris par gottman [WILDE-2026] |
| **Sous-entendu, allusion, fausse question** | desc-affirmation-de-soi : détour [CISSS-OUTAOUAIS-2024] ; espere-salome : fausse question [ACLYON-2021] ; conversations-difficiles : allusion [CRC-SD] ; dear-man-tcd : demande implicite [LINEHAN-2015a, fiche 5] ; analyse-transactionnelle : transaction cachée [JOHNSTON-SD] ; palo-alto : relation dissimulée sous le contenu [GRIFFIN-2015, p. 167] ; cps-sante-publique-france : sous-entendu [SPF-2025, p. 153] | Dire directement ce que l’on demande [CISSS-OUTAOUAIS-2024] ; parler de la relation quand c’est elle qui est en jeu [GRIFFIN-2015, p. 168] | |
| **Faux adoucissement** (« sans vouloir te vexer, mais… », compliment suivi de « mais ») | politesse-face : pseudo-adoucisseur [KERBRAT-ORECCHIONI-2010, p. 14-15] ; desc-affirmation-de-soi : compliment suivi de « mais » [CISSS-OUTAOUAIS-2024] | Ne pas compter sur un adoucisseur qui contredit le contenu [KERBRAT-ORECCHIONI-2010, p. 14-15] | La posture « et » de conversations-difficiles n’est pas vérifiée comme règle lexicale [CRC-SD] |
| **Tiers pris à témoin, « on » collectif** | espere-salome : « on » ou « nous » factice [ACLYON-2021] ; politesse-face : délocution [KERBRAT-ORECCHIONI-2010, p. 15] ; communication-ecrite : témoins en copie [ROMAIN-2016] ; radical-candor : critique publique, reproches d’un tiers transmis [SCOTT-2015] | Parler en son nom [ACLYON-2021] ; critiquer en privé [SCOTT-2015] | |

### 2.7 Ce qui n’affirme pas assez

| Phénomène | Approches et terme employé | Conseils proposés | Remarque |
|---|---|---|---|
| **Demande absente, floue ou négative** | cnv : demande vague ou négative [MANSKE-2019 ; BRINKERHOFF-SD] ; desc-affirmation-de-soi : demande vague, portant sur une attitude [CISSS-OUTAOUAIS-2024] ; dear-man-tcd : demande implicite [LINEHAN-2015a, fiche 5] ; cps-sante-publique-france : affirmation négative [SPF-2025, p. 153-156] ; feedback-sbi : langage vague [CCL-2025] ; cps-oms : besoins non exprimés [WHO-1994, p. 2] | Demande précise, concrète, faisable, à la forme affirmative [MANSKE-2019 ; SPF-2025, p. 155-157] | Relève de l’efficacité plutôt que de la difficulté à recevoir |
| **Effacement, excuses en cascade, autodévalorisation** | dear-man-tcd : excuses excessives [LINEHAN-2015a, fiche 7] ; desc-affirmation-de-soi : passivité, fausse excuse [CISSS-OUTAOUAIS-2024] ; process-communication : driver « fais plaisir » [BASTIANELLI-2013, p. 31] ; distorsions-cognitives : étiquetage de soi [ROBINSON-2021] | Refuser ou demander sans s’excuser à l’excès [LINEHAN-2015a, fiches 5 et 7] | L’autodévalorisation peut traduire une souffrance (fiche `distorsions-cognitives`) |
| **Critique enrobée jusqu’à disparaître** | radical-candor : empathie ruineuse, enrobage [SCOTT-2015 ; RADICAL-CANDOR-SD] ; conversations-cruciales : édulcoration [KOLB-2026] | Dire clairement le problème et pourquoi on le dit [SCOTT-2015] | Tension avec l’atténuation décrite par politesse-face [KERBRAT-ORECCHIONI-2010, p. 12-13] |

### 2.8 Formes propres au texte et à son organisation

| Phénomène | Approches et terme employé | Conseils proposés | Remarque |
|---|---|---|---|
| **Marques graphiques d’intensité** (majuscules, ponctuation répétée, grossièretés) | communication-ecrite : indices de *flaming* [TURNAGE-2007] | Dire l’importance par des mots (lecture de la fiche) | Seule cette fiche le traite |
| **Sécheresse, formules attendues absentes** | politesse-face : impolitesse par absence d’un marqueur attendu [KERBRAT-ORECCHIONI-2010, p. 7-8] ; communication-ecrite : message court, impersonnel, directif [ZORN-2021 ; ROMAIN-2016] | Ajouter une ouverture et une clôture (lecture de la fiche, non testée) | Se juge à l’échelle du message |
| **Sermon, accumulation de griefs, dispersion** | faber-mazlish : sermonner [JAIN-SD] ; dear-man-tcd : dispersion [LINEHAN-2015a, fiche 5] ; desc-affirmation-de-soi : sortir du sujet [CISSS-OUTAOUAIS-2024] ; cps-sante-publique-france : phrase trop longue, reproches accumulés [SPF-2025, p. 153] | Le dire en un mot [JAIN-SD] ; rester centré sur son objectif [LINEHAN-2015a, fiche 5] | Se juge à l’échelle du message |
| **Emoji ou ponctuation en décalage avec le texte** | communication-ecrite : emoji incongruent, point final dans un texto [HAND-2022 ; GUNRAJ-2016] | Aucun conseil testé | Normes propres au support [GUNRAJ-2016] |

### 2.9 Un cas à part : le jugement exprimé comme un ressenti

| Phénomène | Approches qui le jugent problématique | Approches qui ne le jugent pas problématique |
|---|---|---|
| **Ressenti qui contient une interprétation de l’acte d’autrui** (« je me sens rejeté », « j’ai l’impression que tu… ») | cnv : pseudo-sentiment, pensée déguisée en sentiment [ROSENBERG-2015, p. 41-43] ; critiques du message-je : opinion plutôt que sentiment [WIKIPEDIA-2026b] ; gottman : « je » qui contient un jugement ou une généralisation [WILDE-2013] ; espere-salome : « je pense que tu… » [ACLYON-2021] ; distorsions-cognitives : raisonnement émotionnel, quand le ressenti tient lieu de preuve [ROBINSON-2021] | eft-johnson : vocabulaire de la blessure légitime s’il est dit sans blâme [JOHNSON-2008, p. 132 et 139] ; le Gottman Institute recommande « je ne me sens pas entendu » [WILDE-2013] ; conversations-difficiles ne filtre pas le vocabulaire émotionnel [CRC-SD] ; le sentiment d’être rejeté est une expérience émotionnelle documentée [LEARY-1998] |

## 3. Accords, désaccords et phénomènes repérés par une seule approche

### 3.1 Accords forts

**Viser l’acte, pas la personne.** C’est le point le plus partagé : au moins seize fiches le formulent (tableau 2.1). Il est aussi le mieux étayé hors des approches : un retour qui détourne l’attention de la tâche vers le soi améliore moins la performance [KLUGER-1996, p. 254], et la critique de la personne suscite plus d’impuissance que celle de la démarche chez de jeunes enfants [KAMINS-1999]. Le conseil associé, décrire un acte situé, est commun à des approches sans filiation entre elles [ROSENBERG-2015, p. 30-32 ; CCL-2025 ; JAIN-SD ; ROBINSON-2021].

**La menace et l’ultimatum durcissent l’échange.** Dix fiches nomment la menace, quatre l’ultimatum, qu’elles viennent de la relation de couple, de la négociation, de la clinique, de la linguistique ou du TAL (tableau 2.4).

**Les absolus et la généralisation.** La généralisation est nommée par des approches relationnelles, cliniques et éducatives [ROSENBERG-2015, p. 31 ; PANGANIBAN-2022 ; CRC-SD ; ROBINSON-2021 ; SPF-2025, p. 153-154]. Gottman et la CNV s’accordent : un énoncé en « je » qui contient une généralisation reste un reproche [WILDE-2013 ; ROSENBERG-2015, p. 31].

**L’intention prêtée.** Neuf fiches la nomment (tableau 2.2). C’est l’un des rares phénomènes avec un appui expérimental sur son mécanisme : à dommage égal, un tort jugé intentionnel paraît plus grave, et l’effet passe par la motivation à blâmer [AMES-2013].

**Reconnaître le point de vue de l’autre aide.** Cet accord porte sur un conseil plutôt que sur un problème. Rogers, Gordon, l’entretien motivationnel, la TCD, la négociation raisonnée et *Difficult Conversations* le recommandent [ROGERS-1957a ; GORDON-SD ; MOYERS-2016 ; LINEHAN-2015a, fiche 6 ; GLASER-SD ; CRC-SD]. Le seul test sur des messages écrits montre qu’exprimer le point de vue de l’autre réduit la défensive attendue autant que le passage au « je » (ηp² = 0,59 dans les deux cas) [ROGERS-2018].

**Une même structure de message.** Plusieurs approches convergent vers un message qui commence par un fait observable, dit ce qu’il produit, puis formule une demande : le script DESC [YALE-2016], le message-je confrontant [WIKIPEDIA-2026b], SBI [CCL-2025], STATE [KOLB-2026], DEAR MAN [LINEHAN-2015a, fiche 5]. Lecture des rédacteurs : ces gabarits diffèrent sur le deuxième temps (sentiment, effet concret, impact, conclusion provisoire), ce qui laisse le choix du conseil ouvert.

### 3.2 Désaccords

| Sujet | Position A | Position B | Ce que cela change pour MotMiroir (lecture des rédacteurs) |
|---|---|---|---|
| **Ressenti qui contient une interprétation** | Pseudo-sentiment à traduire [ROSENBERG-2015, p. 41-43] | Expression légitime de la blessure si elle est dite sans blâme [JOHNSON-2008, p. 132 et 139 ; WILDE-2013] | Ne pas en faire une catégorie ; c’est le blâme associé qui compte (section 6, pistes écartées) |
| **Indirection et atténuation** | Les atténuateurs, l’indirection et le conditionnel vont avec la politesse perçue [DANESCU-NICULESCU-MIZIL-2013, p. 253-254 ; KERBRAT-ORECCHIONI-2010, p. 12-13] | La demande doit être directe et claire [CISSS-OUTAOUAIS-2024 ; LINEHAN-2015a, fiche 5 ; SCOTT-2015] | Distinguer l’adoucissement de la forme et l’effacement du fond |
| **Question ou impératif** | L’indirection et le conditionnel atténuent la requête [BROWN-1987 ; KERBRAT-ORECCHIONI-2010, p. 7] | Dans un cadre éducatif, la question brouille la demande [SPF-2025, p. 154] | Ne pas transposer la préférence pour l’impératif aux pairs ni aux institutions |
| **Écoute active en plein conflit** | Elle aide à se sentir compris [WEGER-2014 ; ROGERS-1957a] | Les couples stables reformulent rarement et l’écoute active ne prédit pas la réussite [UWASHINGTON-1998] ; conclusion jugée prématurée [STANLEY-2000] | Proposer la reformulation comme une option, pas comme une norme |
| **Fermeté de la demande** | Selon la situation, on peut ne pas accepter de refus [LINEHAN-2015a, fiche 8] | La demande se distingue de l’exigence par l’acceptation du refus [ROSENBERG-2015, p. 22] | La fermeté ne devrait pas être confondue avec l’hostilité (section 5.4) |
| **Colère exprimée** | La colère seule ne prédisait pas le divorce [UWASHINGTON-1998] ; on concède davantage à un négociateur en colère [VANKLEEF-2004] | La colère exprimée suscite plus d’hostilité que la détresse [KUBANY-1992] | Ne pas colorer « je suis en colère » comme une attaque, mais ne pas l’ignorer non plus |
| **Éloge et compliment** | Acte flatteur, donc poli [KERBRAT-ORECCHIONI-2010, p. 4-5] | L’éloge de la personne est moins utile et peut fragiliser [KLUGER-1996 ; KAMINS-1999] ; même positif, le jugement freine la confidence [ROGERS-1957a] | Ne pas colorer un compliment ; au plus, signaler un compliment suivi de « mais » |
| **Franchise ou prudence** | Le danger principal est le flou par gentillesse [SCOTT-2015] | Parler sur un mode tentatif [KOLB-2026] | Les deux visent l’évitement ; seule la combinaison franchise et respect est défendue |
| **Dire ses émotions au travail** | Oser la vulnérabilité au travail [ROSENBERG-2015, p. 39-40] ; nommer une émotion dans l’impact [CCL-2025] | Coût pour certaines personnes et exclusion des alexithymiques [PRASLOVA-2022] | Le conseil « dites ce que vous ressentez » devrait rester facultatif |
| **Où se situe la blessure** | Dans ce que le message fait au destinataire [ELLIOTT-2018 ; KUBANY-1992] | Le récepteur donne son sens au message et s’en blesse [ACLYON-2021] | Le score ne peut retenir que la première position |
| **Contribution de chacun** | Chercher sa part réduit le blâme [CRC-SD ; GOTTMAN-INSTITUTE-2013] | Inviter la victime d’un abus à chercher sa part serait inadapté (remarque des rédacteurs dans la fiche `conversations-difficiles`) | Conseil facultatif, jamais imposé |

### 3.3 Phénomènes repérés par une seule approche

| Phénomène | Approche | Intérêt possible (lecture des rédacteurs) |
|---|---|---|
| Bonne intention opposée à l’impact | conversations-difficiles [CRC-SD] | Utile pour les messages d’excuse ; plutôt pour le LLM |
| Injonction paradoxale (exiger une spontanéité ou un sentiment) | palo-alto [BATESON-1956 ; GRIFFIN-2015, p. 170] | Rare et difficile à détecter ; conseil possible dans la catégorie « demande » |
| Mérite et punition | cnv [ROSENBERG-2015, p. 22-23] | Se rattache à la menace ou au jugement moral |
| Pensée en tout ou rien | distorsions-cognitives [ROBINSON-2021] | Proche de l’ultimatum quand elle vise l’autre |
| Transmission des reproches d’un tiers | radical-candor [SCOTT-2015] | Plutôt pour le LLM |
| Réponse à côté de la question | analyse-transactionnelle [JOHNSTON-SD] | Suppose de connaître le message reçu |
| Mauvais canal pour le type du destinataire | process-communication [WIKIPEDIA-2026] | À écarter, selon les rédacteurs : typologie non validée [NASH-1984] |
| Urgence et surprécision comme signes de stress | process-communication [BASTIANELLI-2013, p. 31] | Indices secondaires au plus |
| Marques graphiques, emoji incongruent, point final, fautes de frappe | communication-ecrite [TURNAGE-2007 ; HAND-2022 ; GUNRAJ-2016 ; BLUNDEN-2020] | Traits du score plutôt que catégories |
| Discours rapporté (citer un propos sans le prendre à son compte) | taxonomies-tal [CHIRIL-2020] | Motif d’abstention, conforme au cahier des charges |
| Défensive comme catégorie distincte | gottman [WILDE-2026], avec un écho dans desc-affirmation-de-soi [CISSS-OUTAOUAIS-2024] | Peut se fondre dans « reproche » (blâme retourné) |

## 4. Spécificités de l’écrit

Les approches de communication interpersonnelle ont presque toutes été pensées pour l’oral et le dialogue. La fiche `communication-ecrite` et la fiche `politesse-face` apportent ce qui change quand le message est écrit.

### 4.1 Ce que l’écrit fait au message

- **L’auteur surestime la clarté de son ton.** Par courriel, des lecteurs n’identifient pas le sarcasme mieux que le hasard, alors que les auteurs s’attendent à être compris [KRUGER-2005]. Les amis ne comprennent pas mieux que des inconnus [KRUGER-2005 ; RIORDAN-2016]. Relire ses phrases sur le ton opposé à son intention fait disparaître l’excès de confiance [KRUGER-2005].
- **Le destinataire lit plus négativement que prévu.** C’est une proposition théorique pour les courriels de travail [BYRON-2008]. Une étude sur 276 courriels réels, déjà choisis parce qu’ils avaient affecté leur destinataire, trouve un écart avec des observateurs neutres. Il croît avec le pouvoir de l’auteur et un climat négatif [ZORN-2021 ; SILLARS-2021]. La même étude trouve que les traits du texte n’expliquent qu’une petite part de cette lecture [SILLARS-2021].
- **Un seul élément négatif colore tout le message** [WALTHER-2001].
- **La désinhibition.** L’absence de contact visuel est le premier facteur de désinhibition toxique dans une expérience à 142 participants [LAPIDOT-LEFLER-2012]. L’asynchronie fait partie des facteurs proposés par Suler [SULER-2004]. Le courriel favoriserait l’escalade d’un différend, selon un modèle théorique [FRIEDMAN-2003].
- **La relation se reconstruit pourtant par le texte avec le temps** [WALTHER-1992a ; WALTHER-1992b].
- **Les indices de substitution.** Les émoticônes servent d’indices d’interprétation et d’adoucisseurs dans des courriels professionnels [SKOVHOLT-2014]. Un emoji négatif adoucit une plainte écrite en français [RUYTENBEEK-2022]. Un emoji incongruent nuit à la clarté [HAND-2022]. Un point final rend une réponse brève moins sincère dans un texto [GUNRAJ-2016]. Les fautes de frappe amplifient l’émotion perçue [BLUNDEN-2020]. Majuscules, ponctuation répétée et grossièretés vont avec la perception d’hostilité [TURNAGE-2007].
- **La politesse doit être dite.** À l’écrit, les formules et les adoucisseurs portent seuls ce que l’intonation et les gestes portent à l’oral [ROMAIN-2016]. Leur absence fait monter la tension, comme la copie à des témoins [ROMAIN-2016]. L’omission d’une salutation attendue est une forme d’impolitesse [KERBRAT-ORECCHIONI-2010, p. 7-8].
- **La plainte écrite se gradue par ses composantes.** En français, le nombre et le type d’éléments explicités (grief, évaluation négative, responsable, demande de réparation) modifient la force et l’impolitesse perçues [RUYTENBEEK-2022].

### 4.2 Ce qui ne se transpose pas

Lecture des rédacteurs, d’après les sections « Intérêt pour MotMiroir » des fiches : l’écoute active, le changement de vitesse, la reformulation en temps réel, le disque rayé, la pause physiologique et l’observation des signes de perte de sécurité supposent un échange en direct. Le codage SPAFF combine visage, voix et mots [ROSS-2017] ; le diagnostic des états du moi s’appuie sur des indices non verbaux [BASTIANELLI-2013, p. 31]. Ces outils ne s’appliquent pas à une phrase écrite. Un message peut seulement annoncer une écoute (« dis-moi si j’ai mal compris ») ou proposer une suite.

### 4.3 Ce qui se transpose bien

- Deux approches recommandent explicitement l’écrit : DESC se prépare par écrit [YALE-2016], et Faber et Mazlish proposent le mot écrit quand la parole ne passe plus [JAIN-SD]. Rogers et ses collègues jugent aussi les résultats de leur étude surtout applicables à l’écrit [ROGERS-2018].
- La pause avant de répondre [GOTTMAN-INSTITUTE-2013] devient, à l’écrit, un délai avant l’envoi. C’est une transposition des rédacteurs, non testée.
- La structure en étapes (fait, effet, demande, question à l’autre) se prête mieux à un texte préparé qu’à une conversation (lecture des rédacteurs).

### 4.4 Conséquences pour MotMiroir

Lecture des rédacteurs :
- l’ironie et le sarcasme justifient une catégorie propre à l’écrit, à cause du risque de malentendu plus que de leur dureté ;
- les marques graphiques d’intensité sont des traits du score, repérables sans ambiguïté ;
- la sécheresse, l’absence de formules, les témoins en copie et l’accumulation de griefs se jugent au niveau du message, hors de portée d’un classifieur par phrase ; ils relèvent du LLM ou d’un indicateur global ;
- le pouvoir, la distance et l’histoire de la relation modulent fortement la lecture [ZORN-2021 ; HOLTGRAVES-1992] ; sans contexte fourni par l’auteur, le score mesure un potentiel, pas un effet.

## 5. Échelle du score

### 5.1 La note historique

Le corpus historique note chaque phrase de 0 (très difficile à recevoir) à 5 (sans difficulté). Les effectifs de l’export 0.0.2 sont tirés des agrégats documentés dans [docs/reprise.md](../reprise.md), sans aucune phrase.

| Note | 0 | 1 | 2 | 3 | 4 | 5 | Total |
|---|---:|---:|---:|---:|---:|---:|---:|
| Lignes | 1 651 | 2 182 | 2 129 | 112 | 3 998 | 1 229 | 11 301 |
| Part | 14,6 % | 19,3 % | 18,8 % | 1,0 % | 35,4 % | 10,9 % | 100 % |

La distribution est bimodale : 52,8 % des lignes de 0 à 2, 46,3 % de 4 à 5, et 1 % seulement à 3. L’audit interne relève que les notes divergentes d’une même formulation ne diffèrent presque toujours que d’un point, surtout entre 0 et 1, 4 et 5, 1 et 2 [reprise.md](../reprise.md). Il pose la question de savoir si la note 3 signifiait un contexte insuffisant plutôt qu’un niveau intermédiaire.

Lecture des rédacteurs : la note historique est orientée vers la « non-violence » (5 = sans difficulté). Le score de MotMiroir est orienté vers la difficulté (plus de rouge = plus difficile). L’inversion est triviale, mais elle doit être explicite dans le schéma de données.

### 5.2 Ce qui rend une phrase plus ou moins difficile à recevoir

Le tableau croise les sections « Gradation » des fiches. Il distingue les facteurs visibles dans une phrase de ceux qui ne le sont pas.

| Facteur | Effet selon les approches | Visible dans la phrase ? |
|---|---|---|
| **Cible : la personne plutôt que l’acte** | Alourdit [ROSENBERG-2015, p. 16-17 ; WILDE-2026 ; CISSS-OUTAOUAIS-2024 ; MAGEAU-2022] ; le retour qui menace l’estime de soi perd son effet (d = 0,08 contre 0,47) [KLUGER-1996, tableau 2] | Oui |
| **Atteinte à l’identité** (compétence, valeur, avenir) | Provoque des réactions fortes [CRC-SD] ; le retour décourageant a un effet moyen négatif (d = −0,14) [KLUGER-1996, tableau 2] | Oui |
| **Mépris au sommet** | Le mépris est présenté comme le plus destructeur [WILDE-2026] ; la métaphore animale dégrade davantage [KERBRAT-ORECCHIONI-2010, p. 31-32] | Oui, sauf l’ironie |
| **Menace, punition, ultimatum** | Alourdissent [ROSENBERG-2015, p. 22-23 ; GLASER-SD ; LINEHAN-2015a, fiche 6] | Oui |
| **Généralisation, certitude, intention prêtée** | Alourdissent, et se cumulent [ROSENBERG-2015, p. 31 ; CRC-SD ; PAHL-2021] | Oui |
| **Adresse directe** (« tu », 2e personne en tête) | Moins poli [DANESCU-NICULESCU-MIZIL-2013, p. 254] ; la 2e personne pèse sans doute plus que la 3e [CHIRIL-2020] | Oui, avec la complication du « tu » et du « vous » en français |
| **Adoucisseurs et durcisseurs** | Modulent la menace ; un faux adoucisseur aggrave [KERBRAT-ORECCHIONI-2010, p. 14-15] | Oui |
| **Marques graphiques** | Associées à l’hostilité perçue [TURNAGE-2007] | Oui |
| **Posture : accusation ou dévoilement** | Le passage de l’accusation au dévoilement de soi apaise [JOHNSON-2008, p. 124-127] | En partie (agent explicite, généralisation) |
| **Colère dite comme sienne** | Pas destructrice en soi [UWASHINGTON-1998], mais suscite plus d’hostilité que la détresse [KUBANY-1992] | Oui |
| **État du destinataire** | Une question ou un conseil ne bloquent que si l’autre est en difficulté [GORDON-2018] | Non |
| **Pouvoir, distance, imposition** | Modulent le poids de l’acte, de façon non additive [BROWN-1987 ; HOLTGRAVES-1992] ; le pouvoir de l’auteur aggrave la lecture négative [ZORN-2021] | Non, sauf contexte fourni |
| **Séquence et escalade** | La gravité dépend de la réponse à une prise de contrôle [GRIFFIN-2015, p. 169-170] ; les marqueurs s’accentuent quand l’autre repousse [ZHANG-2018, p. 1356-1357] | Non |
| **Statut et témoins** | Le même énoncé est jugé selon le statut et la présence de témoins [KERBRAT-ORECCHIONI-2010, p. 33] | Non, sauf copie visible |

Lecture des rédacteurs, à confirmer : en combinant les gradations proposées par les fiches (CNV, Gordon, Gottman, négociation, SPF, TAL), on obtient un ordre approximatif qui revient dans presque toutes, du plus léger au plus lourd :
1. formulation directe ou sèche, sans attaque (ordre, question directe) ;
2. plainte précise mais formulée en reproche, ou conclusion présentée comme un fait ;
3. généralisation, intention prêtée, leçon de morale, négation du vécu de l’autre ;
4. jugement sur la personne, comparaison dévalorisante, ironie blessante ;
5. mépris, insulte, menace, ultimatum.

Aucune source ne propose cet ordre commun. Il sert seulement à vérifier que des annotateurs placent des exemples inventés dans le même ordre.

### 5.3 La zone intermédiaire

Les données du TAL convergent avec la rareté de la note 3.
- Sur des requêtes notées pour la politesse, les cinq annotateurs s’accordent sur 62 % et 51 % des requêtes des quarts extrêmes, mais sur 3 à 8 % au milieu. Les auteurs n’entraînent leur classifieur que sur les quarts extrêmes [DANESCU-NICULESCU-MIZIL-2013, p. 252].
- Dans *Don’t Patronize Me!*, le désaccord partiel entre deux annotateurs devient un degré intermédiaire de l’échelle [PEREZ-ALMENDROS-2020, p. 5896].
- Chez Jigsaw, un score élevé signifie un accord large entre lecteurs, pas une violence plus forte [WULCZYN-2017].

Lecture des rédacteurs : la note historique semble avoir été utilisée comme une échelle à deux pôles, chacun gradué en interne. Trois options s’offrent :

| Option | Principe | Avantages | Inconvénients |
|---|---|---|---|
| **A. Garder 0 à 5, inversé** | Régression sur la note historique révisée | Réutilise le corpus | Apprend un milieu presque vide ; les écarts d’un point dominent le bruit |
| **B. Trois niveaux** | Sans difficulté (4-5), à relire (2), difficile (0-1) ; la note 3 et les désaccords forment une classe « incertain » | Plus fiable ; la classe incertaine nourrit l’abstention | Perd de la finesse dans la nuance de rouge |
| **C. Part de lecteurs gênés** | Chaque phrase est jugée par plusieurs annotateurs ; le score prédit la proportion de gênés [WULCZYN-2017] | Interprétable ; le milieu devient un vrai désaccord, donc une zone d’abstention | Demande une réannotation multiple |

Le cahier des charges veut une nuance de rouge d’autant plus soutenue que le score est élevé. Les options B et C restent compatibles : la nuance peut traduire la confiance ou la proportion, plutôt qu’une intensité absolue.

### 5.4 La fermeté n’est pas l’hostilité

Le cahier des charges demande qu’une limite clairement posée puisse rester ferme. Plusieurs fiches donnent les moyens de distinguer les deux axes.
- La TCD gradue la fermeté d’une demande sur dix niveaux, de ne rien demander à ne pas accepter de refus, et la tient pour légitime selon la situation [LINEHAN-2015a, fiche 8]. Elle traite à part ce qui abîme la relation : attaque, menace, jugement moralisateur, mépris [LINEHAN-2015a, fiche 6].
- La négociation raisonnée sépare les personnes du problème [GLASER-SD]. Les négociateurs prosociaux obtiennent de meilleurs résultats communs seulement quand leur résistance à céder est élevée [DEDREU-2000].
- La candeur radicale fait de la gentillesse qui se tait l’erreur la plus courante [SCOTT-2015].
- L’affirmation de soi a un coût social : elle peut réduire la sympathie [WILDMAN-1986] ou la considération [LOWE-1986] prêtées à son auteur. Les deux études divergent sur l’effet d’un commentaire empathique.
- La parole affirmée d’une femme provoque un rejet social plus fort, selon une enquête de l’entreprise qui diffuse *Crucial Conversations* [CRUCIAL-LEARNING-SD], et les critiques de personnalité visent davantage les femmes dans des évaluations [SNYDER-2014]. Ces deux sources ne sont pas des études publiées dans des revues.

Lecture des rédacteurs : un régresseur entraîné sur des jugements naïfs risque de colorer « je maintiens ma demande de remboursement » comme une agression, ou de colorer plus volontiers l’affirmation venant de certaines personnes. Trois garde-fous sont envisageables.
1. Dans le guide d’annotation, définir la difficulté par l’hostilité envers la personne et la pression illégitime (menace, ultimatum), pas par la fermeté du fond.
2. Constituer des paires d’exemples inventés, ferme et sans hostilité contre timide avec reproche, et vérifier que les annotateurs les classent dans le bon ordre. Elles serviraient aussi de test gelé.
3. Ne jamais colorer une phrase au seul motif qu’elle refuse, maintient ou rappelle un droit.

### 5.5 Le seuil d’abstention

Le cahier des charges prévoit de laisser sans couleur les phrases sous le seuil d’intervention, et de préférer le silence quand le contexte manque, que la phrase cite quelqu’un ou que le modèle hésite.

Arguments du corpus pour un seuil prudent :
- la zone intermédiaire est la moins fiable chez les humains [DANESCU-NICULESCU-MIZIL-2013, p. 252] ;
- les catégories subtiles obtiennent des accords faibles (α de 0,26 à 0,45) [PRICE-2020, p. 119-120 ; WULCZYN-2017] ;
- un propos rapporté contient des mots blessants sans l’être [CHIRIL-2020] ;
- le poids d’un acte dépend de facteurs absents de la phrase [HOLTGRAVES-1992 ; ZORN-2021].

Argument en sens inverse : les destinataires lisent un courriel qui les a affectés plus négativement que des observateurs neutres [ZORN-2021], comme Byron le proposait en théorie [BYRON-2008], et les auteurs surestiment la clarté de leur ton [KRUGER-2005]. Un seuil trop haut laisserait passer des phrases que l’auteur croit neutres.

Lecture des rédacteurs, à confirmer : fixer le seuil de couleur sur validation, à un niveau de précision élevé, par exemple pour que la grande majorité des phrases colorées soient jugées difficiles par la majorité des annotateurs. Fixer un second seuil, plus haut, pour afficher une catégorie plutôt que le conseil général de relecture. Placer en abstention les phrases entre guillemets ou introduites par un verbe de parole.

### 5.6 Proposition à discuter

Lecture des rédacteurs. Le score pourrait mesurer **le risque qu’un lecteur ordinaire reçoive la phrase comme une attaque ou une pression illégitime**, et non sa dureté absolue ni son écart à une méthode. Il serait :
- orienté vers la difficulté (inverse de la note historique) ;
- annoté par plusieurs personnes, au moins sur un échantillon, pour mesurer l’accord et distinguer la zone incertaine ;
- indifférent à la fermeté du fond et à l’expression d’une émotion comme sienne ;
- sensible aux facteurs visibles du tableau 5.2 ;
- muet sur la sous-affirmation (section 6, catégorie 10), qui relève d’un autre signal.

## 6. Catégories candidates

### 6.1 Principes de découpage

Le nombre de catégories doit rester limité. L’accord entre annotateurs est souvent faible, surtout au-delà d’une étiquette binaire, et l’ironie et l’intention sont particulièrement difficiles à annoter [VIDGEN-2020]. Il reste faible sur des attributs fins comme le mépris, la condescendance ou le sarcasme (α de 0,31 à 0,39) [PRICE-2020, p. 119-120]. Pour les distorsions cognitives, deux annotateurs ne s’accordent que sur 33,7 % des types, contre 61 % sur la seule présence d’une distorsion [SHREEVASTAVA-2021]. Montrer une définition aux annotateurs n’améliore pas l’accord sur la haine [ROSS-2016]. À l’inverse, des annotateurs formés atteignent des accords élevés sur peu de catégories bien définies, mais sur de petits échantillons [CHIRIL-2020, section 4 ; OLLAGNIER-2024a].

Lecture des rédacteurs : d’où quatre principes.
1. Définir chaque catégorie par ce qu’elle fait au destinataire, avec des marqueurs repérables dans la phrase.
2. Qualifier la phrase, jamais la personne, et éviter le vocabulaire d’une méthode dans l’interface.
3. Mesurer l’accord sur des exemples inventés avant d’adopter une catégorie, puis fusionner celles qui ne sont pas distinguées.
4. Séparer les catégories qui colorent en rouge (difficulté à recevoir) de celles qui signalent un message qui risque de ne rien obtenir.

Les dix candidates ci-dessous couvrent l’essentiel des phénomènes du tableau. La section 6.13 propose une version resserrée à six.

### 6.2 Catégorie 1 — Jugement sur la personne

**Définition.** La phrase attribue à l’autre un trait de caractère, de compétence ou de valeur, au lieu de décrire un acte. Elle inclut l’étiquette, l’insulte et la comparaison dévalorisante.

**Exemples inventés.**
- Travail : « Tu es incapable de tenir un délai. »
- Voisinage : « Vous êtes d’un sans-gêne rare. »
- Famille : « Ton frère, lui, sait se tenir à table. »

**Approches d’appui.** Seize fiches (tableau 2.1), dont cnv, gottman, feedback-sbi, distorsions-cognitives, entretien-motivationnel, politesse-face et taxonomies-tal.

**Niveau de preuve : B, fragile.** Justification : une expérience contrôlée compare des critiques portant sur la personne et sur la démarche, avec plus de réactions d’impuissance pour les premières [KAMINS-1999]. Une méta-analyse montre que les retours qui menacent l’estime de soi ou détournent l’attention vers le soi améliorent moins la performance [KLUGER-1996]. Des expériences par scénarios jugent les énoncés accusateurs en « tu » plus aversifs [KUBANY-1992 ; ROGERS-2018] ; elles manipulent le pronom et le blâme, pas l’étiquette sur la personne. Le niveau A n’est pas atteint : ces études portent sur des enfants, sur la performance ou sur des réactions anticipées, jamais sur la réception d’un message écrit privé par un adulte. L’étude de Kamins et Dweck n’est connue que par son résumé.

**Piste de conseil.** Décrire l’acte précis et daté qui pose problème, plutôt que ce que l’autre « est ». Exemple : *Le dossier devait partir lundi ; il est parti jeudi.*

**Questions ouvertes.**
- L’insulte forme-t-elle une catégorie à part ? Elle est un attribut distinct dans les outils de modération [PERSPECTIVE-SD], mais serait rare dans un brouillon privé (lecture de la fiche `taxonomies-tal`).
- Un jugement positif sur la personne est-il hors champ ? Le corpus suggère de ne pas le colorer (section 3.2).
- L’étiquette sur soi (« je suis nul ») est-elle exclue ? La fiche `distorsions-cognitives` le recommande, car elle peut traduire une souffrance.

### 6.3 Catégorie 2 — Mépris et condescendance

**Définition.** La phrase place l’auteur au-dessus de l’autre : moquerie, rabaissement, supériorité affichée, explication condescendante, aide imposée.

**Exemples inventés.**
- Administration : « Je vais vous réexpliquer lentement, ce n’est pourtant pas sorcier. »
- Couple : « Laisse, je m’en occupe, tu vas encore tout compliquer. »
- Travail : « Même un stagiaire aurait vu l’erreur. »

**Approches d’appui.** Sept fiches pour le mépris, quatre pour la condescendance (tableau 2.1).

**Niveau de preuve : C.** Justification : le mépris codé dans des interactions de couple réelles fait partie des signes qui prédisaient le divorce, dans des études observationnelles [UWASHINGTON-1998], non validées sur des échantillons indépendants [HEYMAN-2001]. Le codage par des observateurs formés est fiable (kappa moyen de 0,65 à 0,73) [ROSS-2017]. Aucune étude ne teste la réception d’une phrase méprisante écrite. Pour la condescendance, l’accord atteint κ = 0,593 sur des paires de Reddit [WANG-2019] et reste faible sur des commentaires de presse [PRICE-2020, p. 119-120].

**Piste de conseil.** Écrire d’égal à égal : retirer ce qui compare le niveau de l’autre au sien, et proposer l’aide par une question plutôt que l’imposer. Exemple : *Veux-tu qu’on regarde ensemble le formulaire ?*

**Questions ouvertes.**
- La condescendance dépend du statut des interlocuteurs [WANG-2019, p. 3711]. Peut-elle être annotée hors contexte ?
- Fusionner avec la catégorie 1 si les annotateurs ne les distinguent pas ?

### 6.4 Catégorie 3 — Généralisation

**Définition.** La phrase transforme un fait ou quelques faits en règle : « toujours », « jamais », « à chaque fois », « tout le monde », « comme d’habitude », ou un trait attribué à tout un groupe.

**Exemples inventés.**
- Famille : « Tu oublies systématiquement l’anniversaire de maman. »
- Voisinage : « Comme d’habitude, personne n’a sorti les poubelles. »
- Administration : « Vos services ne répondent jamais aux courriers. »

**Approches d’appui.** cnv [ROSENBERG-2015, p. 31], gottman [PANGANIBAN-2022], conversations-difficiles [CRC-SD], distorsions-cognitives [ROBINSON-2021], cps-sante-publique-france [SPF-2025, p. 153-154], taxonomies-tal [PRICE-2020].

**Niveau de preuve : C.** Justification : consensus de six fiches d’origines différentes, sans étude qui compare la réception d’une phrase généralisante et de la même phrase datée. La généralisation injuste envers un groupe est annotée avec un accord faible [PRICE-2020, p. 119-120]. Les données TAL sur les distorsions portent sur des textes où l’auteur parle de lui-même [SHREEVASTAVA-2021].

**Piste de conseil.** Remplacer l’absolu par les faits et leur fréquence réelle. Exemple : *C’est la deuxième fois ce mois-ci que…*

**Questions ouvertes.**
- Un « toujours » exact est une observation [ROSENBERG-2015, p. 31] : le classifieur peut-il s’abstenir quand l’exactitude est plausible ?
- Les généralisations sur un groupe (« les propriétaires… ») relèvent-elles de la même catégorie ou d’un signal de discrimination à traiter à part ?

### 6.5 Catégorie 4 — Interprétation présentée comme une certitude

**Définition.** La phrase affirme comme un fait ce qui est une interprétation : intention ou pensée prêtée à l’autre, conclusion livrée sans les faits qui la fondent, prédiction sombre présentée comme certaine.

**Exemples inventés.**
- Travail : « Vous m’avez écarté de la réunion pour me décrédibiliser. »
- Couple : « Tu te fiches complètement de ce que je ressens. »
- Voisinage : « Vous avez planté cette haie exprès pour nous cacher le soleil. »

**Approches d’appui.** Neuf fiches pour l’intention prêtée et six pour la conclusion présentée comme un fait (tableau 2.2).

**Niveau de preuve : C.** Justification : le mécanisme est étayé par des expériences, puisque prêter une intention aggrave la gravité perçue d’un tort [AMES-2013]. Ces expériences ne testent pas la réception d’un message qui prête une intention. L’étude n’est connue que par son résumé. La lecture de pensée est l’une des distorsions les plus faciles à classer automatiquement [SHREEVASTAVA-2021], ce qui est un argument de faisabilité, pas de preuve.

**Piste de conseil.** Séparer ce que l’on a constaté de ce que l’on en conclut, puis présenter la conclusion comme une question. Exemple : *Je n’étais pas invité à la réunion. Je me demande si c’est un oubli ; peux-tu me dire ce qu’il en est ?*

**Questions ouvertes.**
- Inclure la prédiction (« tu vas tout rater ») ou la laisser hors champ quand elle porte sur l’auteur ?
- « J’ai l’impression que tu cherches à m’humilier » : l’atténuation par « j’ai l’impression » suffit-elle à sortir de la catégorie ? Le corpus est partagé (section 2.9).

### 6.6 Catégorie 5 — Reproche et faute attribuée

**Définition.** La phrase désigne l’autre comme responsable d’un problème ou de son propre ressenti, sans reconnaître d’autre cause ni sa propre part : « c’est ta faute », « à cause de vous », « tu me rends… », « c’est toi qui as commencé ». Elle inclut le blâme retourné en réponse à un reproche et la culpabilisation.

**Exemples inventés.**
- Famille : « Si la fête est gâchée, c’est entièrement ta faute. »
- Couple : « Tu me mets dans un état pas possible. »
- Travail : « Je ne fais que réagir à ton courriel de lundi. »

**Approches d’appui.** Dix fiches pour le reproche, plus celles qui traitent l’émotion imputée, la question de qui a commencé et la défensive (tableau 2.3).

**Niveau de preuve : B, fragile.** Justification : deux études font juger des formulations manipulées. Les énoncés accusateurs en « tu » sont jugés plus aversifs que les énoncés affirmés en « je » [KUBANY-1992]. Dans des messages écrits de conflit, les formulations en « je » sont jugées moins susceptibles de provoquer la défensive (ηp² = 0,59) [ROGERS-2018]. Un essai randomisé montre qu’un style d’aidant confrontant, qui inclut le blâme, suscite plus de résistance [MILLER-1993]. Les réserves sont fortes : réactions anticipées, étudiants ou lycéens, manipulation du pronom plutôt que du blâme lui-même, contexte clinique pour le troisième essai. Les études de Kubany et de Miller ne sont connues que par leur résumé. Bippus et Young ne trouvent pas de différence entre messages-je et messages-tu pour les émotions négatives, selon une source secondaire [BIPPUS-2005].

**Piste de conseil.** Dire l’effet produit sur soi plutôt que la faute de l’autre, et mentionner sa propre part si elle existe. Exemple : *Le retard du traiteur m’a mise en difficulté ; j’aurais dû confirmer la date par écrit, moi aussi.*

**Questions ouvertes.**
- Le conseil de chercher sa part doit rester facultatif : il serait déplacé face à un harcèlement ou à une erreur de service (fiche `conversations-difficiles`).
- Fusionner avec la catégorie 1 ? Le reproche vise un événement, le jugement vise la personne ; les annotateurs feront-ils la différence ?

### 6.7 Catégorie 6 — Menace et ultimatum

**Définition.** La phrase annonce une sanction, une rupture ou des représailles pour obtenir quelque chose, ou ferme toute discussion (« à prendre ou à laisser », « point final »).

**Exemples inventés.**
- Voisinage : « Encore une fête et je préviens toute la résidence. »
- Couple : « Si tu pars ce week-end, ne compte plus sur moi. »
- Administration : « C’est votre dernière chance avant que je saisisse la presse. »

**Approches d’appui.** Dix fiches pour la menace, quatre pour l’ultimatum (tableau 2.4).

**Niveau de preuve : C.** Justification : consensus large d’approches de familles différentes, et attribut distinct dans les outils de modération [PERSPECTIVE-SD]. Aucune étude du corpus ne compare la réception d’une demande avec et sans menace. Les expériences proches portent sur la colère, pas sur la menace, et vont en sens contraires [VANKLEEF-2004 ; KUBANY-1992].

**Piste de conseil.** Dire calmement la conséquence prévue, sans la présenter comme une punition, et laisser une issue. Exemple : *Sans réponse d’ici le 15, je transmettrai le dossier au médiateur. Je préfère qu’on trouve une solution avant.*

**Questions ouvertes.**
- Où passe la frontière entre l’annonce d’une conséquence légitime et la menace ? La TCD admet les conséquences dites sans exagérer [LINEHAN-2015a, fiche 6] ; les versions de DESC divergent [YALE-2016 ; CISSS-OUTAOUAIS-2024]. Un guide d’annotation devra trancher avec des paires d’exemples.
- La menace de rupture dans le couple [JOHNSON-2008, p. 124] et la mise en demeure administrative ont-elles le même poids ?

### 6.8 Catégorie 7 — Injonction et leçon

**Définition.** La phrase dicte à l’autre ce qu’il doit faire, penser ou ressentir : ordre sec, « tu dois », « tu aurais dû », leçon de morale, conseil non sollicité, décision prise à sa place.

**Exemples inventés.**
- Famille : « Tu devrais quand même appeler ta grand-mère plus souvent. »
- Travail : « Tu aurais dû prévenir le client avant de partir. »
- Entre amis : « Quitte ce travail, c’est évident que tu y perds ta santé. »

**Approches d’appui.** Sept fiches pour l’ordre sec, six pour l’obligation et la leçon, quatre pour le conseil non sollicité (tableau 2.4).

**Niveau de preuve : B, fragile.** Justification : un essai randomisé auprès de 42 buveurs à problème montre qu’un style directif et confrontant suscite plus de résistance [MILLER-1993]. Des méta-analyses de processus relient les comportements non conformes de l’aidant, dont la persuasion sans permission, à plus de discours de défense du statu quo, avec des effets faibles (r = 0,07 à 0,16) et corrélationnels [MAGILL-2014 ; MAGILL-2018]. Une expérience montre que des étudiants qui reçoivent une écoute active se sentent mieux compris que ceux qui reçoivent des conseils, sans différence de satisfaction [WEGER-2014]. Ces études portent sur l’oral, en clinique ou en laboratoire. Elles ne sont connues que par leur résumé.

**Piste de conseil.** Dire ce que l’on souhaite (« j’aimerais que… ») plutôt que ce que l’autre « doit », et demander avant de conseiller. Exemple : *Est-ce que tu veux mon avis sur ce travail, ou plutôt que je t’écoute ?*

**Questions ouvertes.**
- Le conseil non sollicité ne pose problème que si l’autre exprime une difficulté [GORDON-2018 ; SPF-2025, p. 170-171]. Sans le message reçu, le classifieur le verra-t-il ?
- L’ordre sec est-il un problème entre proches qui s’écrivent brièvement ? La politesse dépend des normes de l’échange [KERBRAT-ORECCHIONI-2010, p. 6-8].
- Séparer l’ordre (forme) de la leçon de morale (fond) si l’accord le permet ?

### 6.9 Catégorie 8 — Vécu de l’autre nié ou minimisé

**Définition.** La phrase conteste ou réduit ce que l’autre dit ressentir ou vivre : « ce n’est rien », « tu exagères », « il n’y a pas de quoi », réassurance qui clôt la discussion.

**Exemples inventés.**
- Couple : « Tu ne vas pas en faire un drame, c’était une blague. »
- Travail : « Franchement, il n’y a pas de quoi se sentir visé. »
- Famille : « Arrête, tu n’as aucune raison d’être triste. »

**Approches d’appui.** message-je-gordon, approche-centree-personne, faber-mazlish, espere-salome, negociation-raisonnee, dear-man-tcd, cps-sante-publique-france, taxonomies-tal (tableau 2.5).

**Niveau de preuve : C.** Justification : consensus de huit fiches, appuyé indirectement par une expérience où la reformulation fait mieux se sentir compris qu’un conseil ou un simple accusé de réception [WEGER-2014], et par l’effet favorable, dans des messages écrits, de la mention du point de vue de l’autre [ROGERS-2018]. Ces études testent le conseil inverse, pas la négation elle-même. L’attribut « méprisant » est annoté avec un accord faible [PRICE-2020, p. 119-120].

**Piste de conseil.** Reconnaître ce que l’autre vit avant de donner son point de vue, sans forcément l’approuver. Exemple : *Je comprends que ma remarque t’ait blessé. Ce n’était pas mon intention, et je m’en excuse.*

**Questions ouvertes.**
- Comme la catégorie 7, elle concerne surtout une réponse. MotMiroir permettra-t-il de coller le message reçu ?
- La réassurance bienveillante (« ne t’inquiète pas ») doit-elle être colorée ? Le corpus suggère que non, sauf si elle clôt la discussion (lecture des rédacteurs).

### 6.10 Catégorie 9 — Ironie et sous-entendu

**Définition.** Le reproche passe par l’indirect : ironie, sarcasme, faux compliment, question rhétorique, allusion, « on » collectif ou tiers pris à témoin. Le sens réel diffère du sens apparent.

**Exemples inventés.**
- Travail : « Merci pour ta réponse, toujours aussi rapide. »
- Voisinage : « Certains ont de la chance de pouvoir dormir jusqu’à midi. »
- Famille : « Tout le monde ici trouve que tu exagères un peu. »

**Approches d’appui.** gottman, message-je-gordon, conversations-cruciales, politesse-face, communication-ecrite, taxonomies-tal, desc-affirmation-de-soi, espere-salome, analyse-transactionnelle, cps-sante-publique-france (tableau 2.6).

**Niveau de preuve : B, pour le risque de malentendu.** Justification : dans une série d’expériences, les auteurs surestiment la part de leurs messages ironiques ou sérieux que le lecteur comprendra ; dans l’une d’elles, les lecteurs n’identifient pas le sarcasme par courriel mieux que le hasard [KRUGER-2005]. Une réplication partielle confirme l’excès de confiance [RIORDAN-2016]. Le niveau tombe à C pour l’hostilité perçue : le sarcasme est l’attribut où un modèle fait moins bien que les annotateurs [PRICE-2020, p. 121], et l’ironie fait partie des catégories les plus difficiles à annoter [VIDGEN-2020].

**Piste de conseil.** Dire directement ce qui pose problème : l’ironie ne se lit pas à l’écrit. Exemple : *J’attendais ta réponse mardi ; ce retard m’a gênée pour la suite.*

**Questions ouvertes.**
- L’ironie est difficile à annoter [VIDGEN-2020], et la condescendance, autre forme indirecte, est souvent indétectable dans un énoncé isolé [WANG-2019, p. 3712]. Faut-il la confier au LLM et garder au classifieur les marqueurs explicites (« bravo pour… », « merci pour ta réponse… » suivis d’un trait négatif) ?
- L’humour complice entre proches doit-il rester hors champ ? Les auteurs surestiment l’effet comique perçu [KRUGER-2005].

### 6.11 Catégorie 10 — Demande effacée ou floue

**Définition.** Le message ne dit pas clairement ce que l’auteur veut, ou l’efface : demande absente, implicite, vague ou formulée en négatif ; excuses en cascade ; critique noyée dans les précautions ; refus par fausse excuse.

**Exemples inventés.**
- Travail : « Désolé de déranger encore, ce n’est sûrement pas important, mais peut-être… »
- Colocation : « Ce serait bien que les choses changent un peu ici. »
- Administration : « Je ne sais pas trop si c’est possible, pardon de demander. »

**Approches d’appui.** Six fiches pour la demande floue, quatre pour l’effacement, deux pour la critique enrobée (tableau 2.7).

**Niveau de preuve : C.** Justification : consensus d’experts, sans étude sur la réception d’une demande floue. Une méta-analyse montre qu’une formation à la communication affirmée améliore la prise de parole d’infirmières face aux erreurs [CHEN-2023b], ce qui porte sur la formation, pas sur une formulation. Deux études plus anciennes vont plutôt dans l’autre sens : l’affirmation peut coûter de la sympathie ou de la considération [WILDMAN-1986 ; LOWE-1986].

**Piste de conseil.** Dire en une phrase ce que l’on demande, précisément, sans s’excuser de le demander. Exemple : *Pourriez-vous me confirmer d’ici vendredi que mon dossier est complet ?*

**Questions ouvertes.**
- Cette catégorie ne relève pas de la « difficulté à recevoir » : faut-il la sortir du rouge, l’afficher autrement, ou la confier au LLM qui voit le message entier ?
- Les excuses en cascade et l’autodévalorisation touchent à l’estime de soi de l’auteur. Les signaler pourrait paraître intrusif (fiche `distorsions-cognitives`).
- Faut-il la retenir pour éviter qu’un outil qui ne signale que la dureté pousse vers l’effacement, comme le craignent les fiches `desc-affirmation-de-soi` et `radical-candor` ?

### 6.12 Pistes écartées ou à conditions

Ces pistes sont proposées à l’écart par les rédacteurs ; la décision revient au porteur du projet.

| Piste | Raison (lecture des rédacteurs) |
|---|---|
| **Pseudo-sentiment** comme catégorie | Désaccord net entre approches [ROSENBERG-2015, p. 41-43 ; JOHNSON-2008, p. 132 et 139 ; WILDE-2013] ; aucune étude ne valide la catégorie (fiche `cnv`). Le problème réel, le blâme ou l’intention prêtée, est couvert par les catégories 4 et 5. La règle d’annotation reste à écrire, comme le note l’audit dans [reprise.md](../reprise.md). |
| **Composantes manquantes** (sentiment, besoin, demande en quatre temps) | Relèvent de la complétude d’un message selon une méthode, pas d’un problème de la phrase. Le gabarit en quatre temps est jugé artificiel par des praticiens [KASHTAN-2012 ; PRASLOVA-2022]. |
| **Distorsions centrées sur l’auteur** | Elles visent la détresse de l’auteur, pas la relation ; l’accord sur leur type est faible [SHREEVASTAVA-2021]. |
| **Rôles du triangle dramatique, états du moi, types de personnalité** | Aucune validité démontrée pour décrire des messages [KARPMAN-1968 ; NASH-1984 ; BRAJOVIC-CAR-2013, p. 39] ; leur vocabulaire étiquette la personne. |
| **Marques graphiques d’intensité** | Traits du score plutôt que catégorie [TURNAGE-2007]. |
| **Sécheresse, formules absentes, témoins en copie, sermon** | Se jugent au niveau du message ; plutôt pour le LLM ou un indicateur global [ROMAIN-2016 ; ZORN-2021]. |
| **Haine et attaque identitaire** | Pensées pour la modération publique [DAVIDSON-2017] ; rares dans un brouillon privé, mais à exclure de tout exemple affiché. |

### 6.13 Une version resserrée

Lecture des rédacteurs : si l’accord mesuré est faible, les dix catégories peuvent se ramener à six.

| Catégorie resserrée | Regroupe | Niveau |
|---|---|---|
| Attaque de la personne | 1 et 2 | B fragile pour le jugement, C pour le mépris |
| Généralisation et certitude | 3 et 4 | C |
| Reproche | 5 | B, fragile |
| Pression | 6 et 7 | C pour la menace, B fragile pour l’injonction |
| Écoute manquée | 8 | C |
| Indirect | 9 | B pour le malentendu |

Dans les deux versions, les rédacteurs proposent de laisser la catégorie 10 hors du rouge ; ce point reste à décider (section 6.11 et question 1 de la section 8).

### 6.14 Récapitulatif

| N° | Catégorie | Niveau | Repérable dans la phrase | Colorerait en rouge (proposition) |
|---|---|---|---|---|
| 1 | Jugement sur la personne | B, fragile | Oui | Oui |
| 2 | Mépris et condescendance | C | Souvent | Oui |
| 3 | Généralisation | C | Oui, lexical | Oui |
| 4 | Interprétation présentée comme une certitude | C | Souvent | Oui |
| 5 | Reproche et faute attribuée | B, fragile | Oui | Oui |
| 6 | Menace et ultimatum | C | Oui | Oui |
| 7 | Injonction et leçon | B, fragile | Oui, mais dépend du contexte | Oui |
| 8 | Vécu de l’autre nié ou minimisé | C | Oui, surtout en réponse | Oui |
| 9 | Ironie et sous-entendu | B (malentendu) ; C (hostilité) | Difficile | À décider |
| 10 | Demande effacée ou floue | C | En partie | À décider |

## 7. Confrontation avec les étiquettes historiques

**Avertissement.** Les rédacteurs ne connaissent que les noms des colonnes et leurs effectifs, d’après les agrégats publiés dans [reprise.md](../reprise.md), section « Étiquettes historiques ». Le sens attribué ci-dessous à chaque étiquette est déduit de son nom : c’est une lecture des rédacteurs, à vérifier dans le guide d’annotation historique. Plusieurs noms sont ambigus.

### 7.1 Étiquettes `tip_*`

| Étiquette (lignes) | Sens supposé | Sort proposé | Catégorie candidate |
|---|---|---|---|
| `tip_generalisation` (1 979) | Généralisation | **Garder** | 3 |
| `tip_reproach` (1 938) | Reproche | **Garder** | 5 |
| `tip_labelling` (1 559) | Étiquette sur la personne | **Garder**, renommer | 1 |
| `tip_comparison` (226) | Comparaison | **Fusionner** | 1 |
| `tip_interpretation` (349) | Interprétation, intention prêtée | **Garder**, renommer | 4 |
| `tip_fact` (2 163) | Fait mêlé d’évaluation | **Fusionner**, à vérifier | 4 ou 1 |
| `tip_morality` (1 688) | Jugement moral, leçon | **Fusionner** | 7, ou 1 si c’est un jugement de valeur sur la personne |
| `tip_deserves` (133) | Mérite et punition | **Fusionner** | 6 ou 7 |
| `tip_demand` (72) | Exigence | **Fusionner** | 6 |
| `tip_unsolicited` (982) | Conseil non sollicité | **Fusionner** | 7 |
| `tip_denial` (362) | Déni de responsabilité, ou pseudo-sentiment selon l’audit | **Réviser** | 5 pour « tu me rends » ; pas de catégorie pour le pseudo-sentiment |
| `tip_sacrifice` (68) | Sacrifice invoqué, reproche de dette | **Fusionner** | 5 |
| `tip_provocation` (1 055) | Provocation, sarcasme, mépris ? | **Réviser**, sens ambigu | 2 ou 9 |
| `tip_duality` (5) | Pensée en tout ou rien ? | **Supprimer** (trop rare) | 6 si ultimatum |
| `tip_why` (768) | Question en « pourquoi » ? Ou raison absente ? | **Réviser**, sens ambigu | 7 ou 4 |
| `tip_feeling` (1 951), `tip_selfempathy` (525), `tip_empathy` (893) | Sentiment à exprimer, auto-empathie, empathie | **Sortir du classifieur** : composantes d’une méthode | Pistes de conseil ou LLM ; `tip_empathy` peut nourrir la catégorie 8 |
| `tip_need` (338) | Besoin à exprimer | **Sortir du classifieur** | LLM |
| `tip_clarity` (849), `tip_action` (802), `tip_activity` (820), `tip_positive` (547), `tip_negative` (310), `tip_realistic` (828), `tip_unrealistic` (32), `tip_objective` (85) | Qualités d’une demande : claire, concrète, positive, réaliste | **Fusionner** | 10, hors rouge |
| `tip_dialogue` (301) | Inviter au dialogue | **Sortir du classifieur** | Piste de conseil |
| `tip_person`, `tip_where`, `tip_when`, `tip_howmany`, `tip_thismany`, `tip_time`, `tip_who`, `tip_location`, `tip_what` (de 64 à 781) | Précision de l’observation : qui, où, quand, combien | **Fusionner** en un trait d’imprécision, ou **supprimer** | Conseil des catégories 3 et 4 |
| `tip_positivebias` (545) | Biais positif ? Compliment évaluatif ? | **Réviser**, sens ambigu | Probablement hors champ (section 3.2) |
| `tip_unavailable` (89) | Sens inconnu | **Réviser** | — |

Les regroupements `group_*` montrent que le projet historique avait déjà réuni ces étiquettes en seize familles, dont `group_judgemental` (4 084 lignes) et `group_fault` (2 343). Lecture des rédacteurs : `group_judgemental` recouvre probablement les catégories 1, 2 et 7, et `group_fault` la catégorie 5. Les familles `group_precise` et `group_unprecise` correspondent au trait d’imprécision.

### 7.2 Colonnes `step_*`

Les quatre colonnes `step_facts`, `step_emotions`, `step_needs` et `step_proposals` reprennent les quatre étapes de la CNV. Lecture des rédacteurs : elles décrivent la conformité d’un message à une méthode, que MotMiroir n’enseigne plus. Elles devraient disparaître du classifieur. Elles peuvent servir à retrouver des phrases d’exemple pour les conseils, ou d’indices au LLM, sans être présentées comme des étapes.

### 7.3 Catégories sans étiquette historique

| Catégorie candidate | Étiquette historique proche | Remarque |
|---|---|---|
| 2 Mépris et condescendance | Peut-être `tip_provocation` | À annoter de nouveau |
| 6 Menace et ultimatum | `tip_demand`, `tip_deserves`, très peu nombreuses (72 et 133 lignes) | Probablement sous-représentée |
| 8 Vécu de l’autre nié | Peut-être `tip_empathy` | Le sens historique était sans doute « exprimer de l’empathie », pas « ne pas nier » |
| 9 Ironie et sous-entendu | Aucune, sauf peut-être `tip_provocation` | Catégorie nouvelle, propre à l’écrit |
| 10 (excuses, effacement) | Les étiquettes de demande couvrent le flou, pas l’effacement | À compléter |

Lecture des rédacteurs : la réutilisation des étiquettes historiques demande une révision au même titre que les notes, comme le relève déjà l’audit [reprise.md](../reprise.md). Les phrases de l’ancien corpus traduisent des phrases sources anglaises. La présence des catégories 6, 8 et 9 en contexte privé français devra être vérifiée sur des exemples nouveaux.

## 8. Questions pour le porteur du projet

Classées par importance, de la décision qui conditionne les autres à celles qui peuvent attendre. Les questions ouvertes propres à chaque catégorie (section 6) n’y sont pas toutes reprises ; elles peuvent se trancher lors de la rédaction du guide d’annotation.

1. **Que mesure le score ?** Le risque qu’un lecteur reçoive la phrase comme une attaque ou une pression (proposition de la section 5.6), une dureté absolue, ou aussi le risque que le message échoue ? La réponse décide du sort de la catégorie 10 et de la place de l’ironie.
2. **Comment protéger la fermeté ?** Accepter le principe que maintenir une demande, refuser ou rappeler un droit ne suffit jamais à colorer une phrase, et le traduire dans le guide d’annotation et dans des paires d’exemples tests (section 5.4) ?
3. **Quelle échelle ?** Garder 0 à 5 inversé, passer à trois niveaux avec une classe incertaine, ou réannoter pour obtenir une part de lecteurs gênés (section 5.3) ? Que faire des 112 lignes notées 3 ?
4. **Combien de catégories ?** Partir des dix candidates et fusionner après mesure de l’accord, ou partir de la version à six (section 6.13) ? Quel seuil d’accord exiger avant d’adopter une catégorie, et sur combien d’exemples inventés ?
5. **Quel seuil d’abstention ?** Viser une précision élevée pour la couleur et un second seuil pour afficher une catégorie (section 5.5) ? Accepter de manquer des phrases que l’auteur croit neutres ?
6. **Les réponses à un message reçu.** Les catégories 7 et 8, et une partie de la 5, dépendent de ce à quoi l’auteur répond. Prévoir de coller le message reçu, au moins pour le LLM ?
7. **La règle des pseudo-sentiments.** Accepter de ne pas en faire une catégorie, et de ne colorer « je me sens rejeté » que s’il porte un blâme, une généralisation ou une intention prêtée (sections 2.9 et 6.12) ?
8. **L’ironie.** Catégorie du classifieur, limitée aux marqueurs explicites, ou signal réservé au LLM ?
9. **Le niveau du message.** Créer un indicateur global, hors du score par phrase, pour la sécheresse, l’absence de formules, les témoins en copie, l’accumulation de griefs et les marques graphiques ?
10. **L’autodévalorisation.** Exclure explicitement de toute coloration les phrases où l’auteur se juge lui-même ?
11. **Le vocabulaire des cartes.** Écrire les conseils sans terme propre à une méthode (pas de « pseudo-sentiment », d’« état du moi » ni de « posture de Victime »), et proposer les conseils d’expression émotionnelle comme facultatifs ?
12. **Les étiquettes historiques.** Lancer la réannotation à partir de la table de la section 7.1, après vérification du guide historique pour les étiquettes ambiguës (`tip_fact`, `tip_why`, `tip_provocation`, `tip_positivebias`, `tip_unavailable`, `tip_denial`) ?
13. **La spécialisation par contexte.** Plusieurs facteurs décisifs (pouvoir, distance, relation) sont invisibles dans la phrase [HOLTGRAVES-1992 ; ZORN-2021]. Garder la version généraliste pour l’instant, en notant les catégories dont le poids varie le plus selon le contexte (2, 6, 7) ?
