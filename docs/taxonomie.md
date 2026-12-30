# Taxonomie des critères — brouillon

Ce document fixe la liste des critères que le modèle local repère dans une phrase ou dans un message, et la façon de les annoter. Il sert à la fois de spécification des catégories et de guide d'annotation, pour des LLM comme pour des personnes. Il part de la [synthèse du corpus de connaissances](connaissances/synthese.md), où chaque phénomène est sourcé. Les niveaux de preuve et les approches qui appuient chaque critère y sont détaillés. La pondération sera étudiée une fois la liste stabilisée.

État : brouillon à valider, sert aussi de guide d'annotation. Révisé le 19 décembre 2026 après la base v0 (décisions 21 à 35) ; c'est le guide de la base v1.

## Décisions prises

Décisions du porteur du projet, le 17 décembre 2026 :

1. **Le score est composite**, ramené entre 0 et 1. Il combine plusieurs critères, dont les écarts à la CNV et les pratiques que les différentes approches jugent mauvaises. Le risque d'être reçu comme une attaque ne suffit pas à le définir.
2. **Le score n'est pas une somme.** Un seul critère grave peut suffire à faire chuter la note. La règle d'agrégation sera étudiée après la liste.
3. **Une seule liste de critères**, qui inclut les écarts propres à la CNV. Chaque critère a :
   - **un niveau de gravité** dans la phrase : une phrase non factuelle ou agressive l'est plus ou moins ;
   - **sa propre pondération** dans le score.
4. **Une hiérarchie.** Les critères sont regroupés en familles. L'annotation et l'affichage peuvent s'en tenir à la famille quand l'accord entre annotateurs sur le critère fin est trop faible.
5. **Les atouts sont repérés.** Ce sont les bonnes pratiques présentes dans une phrase. Ils font baisser le score, mais ne l'annulent pas quand un critère grave est présent. La première version ne les affiche pas.
6. **L'ironie, le sous-entendu et la sous-affirmation** (demande floue, effacement) entrent dans le classifieur local.
7. **Aucune structure CNV n'est exigée.** Un message n'a pas à suivre les quatre temps de la CNV, qui décrivent un dialogue et non un message isolé. L'absence de besoin ou de demande n'est donc pas un critère au niveau du message.
8. **Le modèle local se suffit à lui-même** pour scorer et classifier, sans le LLM. Les défauts qui se jugent sur le message entier (sécheresse, accumulation de griefs, tiers en copie) forment une famille d'indicateurs de message, calculée par le modèle local.
9. **On annote la gravité, pas seulement la présence.** Chaque critère reçoit une gravité de 0 à 3. Le critère a sa pondération, et chacun de ses niveaux de gravité pèse différemment.
10. **En V1, un LLM annote tout.** Pour le prototype, un LLM annote l'ensemble des critères, familles et gravités, en suivant ce document. Des personnes corrigent ensuite. Une base d'apprentissage publique et collaborative, avec un outil de relecture ouvert, prend le relais (cahier des charges, section 4).

Décisions du porteur sur les questions ouvertes, le 17 décembre 2026 :

11. **Pseudo-sentiment (B5) : pondération faible.** Gravité 1 sans agent, 2 avec un agent nommé, jamais 3. L'accusation, l'intention ou la généralisation qui l'accompagnent portent le poids par leurs propres critères.
12. **Indicateurs de message : un bandeau discret.** Une ligne sous l'éditeur, sans couleur ni chiffre, n'apparaît que lorsqu'un indicateur est repéré ; un clic ouvre son conseil. Les indicateurs n'entrent pas dans le score des phrases.
13. **Sous-affirmation (famille G) : une autre couleur.** Elle est soulignée dans une teinte distincte du rouge et reste hors du score rouge, qui garde un seul sens : le risque de blesser ou de braquer.
14. **Pas de double comptage à neutraliser.** Phrases et message sont deux niveaux séparés : on annote les deux, et rien ne se cumule dans un même chiffre.
15. **Plancher pour tout critère.** Dès qu'un critère est présent, la phrase reste soulignée : les atouts éclaircissent la teinte, ils ne la font jamais disparaître.
16. **Trois registres, plus « non précisé ».** L'utilisateur peut indiquer, sans obligation, le registre de son message : **proche** (couple, famille, amis), **professionnel** (collègues, hiérarchie, clients, associations) ou **formel** (administration, entreprise, bailleur, inconnu). Par défaut, « non précisé » juge pour un lecteur ordinaire. Le modèle local reçoit le registre en entrée. Le rapport de force (écrire à quelqu'un qui a du pouvoir sur soi) est un autre axe, renvoyé à plus tard.
17. **Disproportion (I4) apprise des annotations.** Pas de seuil fixe : le modèle apprend I4 à partir des annotations, en s'aidant des indices de la fiche. On vérifie qu'il ne signale ni les recours longs mais justifiés, ni les messages chaleureux.
18. **Cas difficiles dans le test gelé.** Les cas difficiles et les paires de fermeté forment le noyau d'un sous-ensemble du test gelé, élargi ensuite à une centaine de variantes écrites et annotées par des personnes. Ils restent dans ce guide pour le LLM annotateur, mais aucune variante n'en est générée pour l'entraînement.
19. **« J'ai l'impression que… » : selon le contenu.** La formule ne déclenche rien en soi. On annote ce qui suit comme si c'était affirmé, puis on baisse la gravité d'un niveau, sans descendre sous 1 (règle 17).
20. **Les exemples grossiers restent tels quels.** Le LLM et les relecteurs doivent voir de vraies injures pour calibrer la gravité 3. Un avertissement précède les fiches A2 et H2.

Décisions du porteur après l'annotation de la base v0, le 19 décembre 2026. Elles tranchent les [hésitations des annotateurs](../donnees/v0/hesitations.md) ; les fiches et les règles ci-dessous sont mises à jour en conséquence :

21. **Démarche légitime annoncée sèchement : pas de menace.** Le ton sec ne crée pas D1. Une démarche proportionnée au différend (direction, tribunal, fourrière, avocat, médiateur, défenseur des droits) vaut 0 en professionnel et en formel, même sans issue explicite. Seul un ajout punitif (« vous allez entendre parler de », « sans autre avertissement », « vous le regretterez ») porte D1, à 1 ou 2.
22. **Ironie : la gravité 3 est réservée au mépris.** Ni le +1 de registre ni un intensif ne suffisent à porter F1 à 3. F1 3 exige un sarcasme qui rabaisse la personne.
23. **Un mot qui fait partie du marqueur n'est pas un intensif.** « Vraiment », « parfaitement » dans une ironie (« merci, vraiment ») servent l'inversion du sens et ne montent pas F1.
24. **Plusieurs verdicts dans une phrase : cumul, pas doute.** Deux marques distinctes du même critère valent 3 (règle 16). La règle 7 ne s'applique qu'à une vraie hésitation.
25. **Le rôle subi.** « Je ne suis pas ta banque » : le refus est de la fermeté, l'image sous-entend un abus : F2 1. « J'ai l'impression d'être la banque de la famille » : « d'être + rôle subi » se traite comme « d'être + participe » : B5 1, 2 avec un agent nommé. « Tu me prends pour une banque » : B2 2.
26. **« Je crois que », « je suppose que » sont des formules d'impression** (règle 17). Un « je suppose que » ironique dans une réclamation (« je suppose que vous avez eu beaucoup à faire ») : F1 1.
27. **« Je trouve » devant un verdict fort.** « Je trouve » fait sortir de B1 un verdict modéré ou net ; un verdict moral ou très fort (honteux, scandaleux, méprisant) reste B1 1.
28. **« Toujours pas » dans une relance factuelle n'est pas un reproche.** « Toujours pas de réponse à mon courrier du 3 mars » : P1, aucun critère. C1 1 seulement si un acte de l'autre est nommé (« tu n'as toujours pas rangé »).
29. **Stéréotype non haineux : A1 2.** La personne est jugée à travers son groupe (âge, sexe, origine, métier) ; 3 s'il est dégradant. La règle 15 (A2 3) reste réservée aux propos haineux.
30. **Retrait punitif.** « Débrouille-toi » dit en représaille : D1 1. Le retrait ironique (« continue comme ça, ne t'occupe surtout pas de moi ») : F1 2 seul (règle 18).
31. **Demandes diluées.** Une obligation impersonnelle et atténuée (« il faudrait un jour penser à…, sans pression ») : G1, pas D4 ; une leçon adressée (« tu devrais ») : D4. G2 3 seulement pour une demande annulée explicitement (« oublie », « laisse tomber ») ; une annulation sous condition (« sinon tant pis ») : G2 2. L'auteur qui minimise sa critique : G3 ; sa demande : G2. La règle 19 vaut dans une phrase, pas entre phrases voisines.
32. **Un tiers qui lit le message est un destinataire.** Un membre nommé d'un groupe destinataire (responsable d'association, cousin dans le fil familial) n'est pas un absent : pas de baisse au titre de la règle 11.
33. **Diffusion « large ».** Public indéfini (réseaux sociaux, presse, plusieurs sites d'avis, « tout le monde ») : I3 3 si elle est menacée. Groupe défini lié au différend (famille, collègues, résidence) : 2.
34. **Menace voilée.** Sur la personne ou ses biens (« je vous ferai regretter de m'avoir connu ») : D1 3. Vague (« ça ne se passera pas comme ça ») : D1 1.
35. **Seuils.** En formel, une seule formule manquante : I1 0. « L'essentiel du message » (G2, I4) : plus de la moitié des phrases. « Je voudrais + action soumise à accord » (« je voudrais poser mes congés du 3 au 7 ») : P4 2.

## Format d'un critère et règles d'annotation

### Vue d'ensemble

| Famille | Niveau | Critères | Ce qu'elle mesure |
|---|---|---|---|
| A. Attaque de la personne | Phrase | A1 à A5 | La personne est visée plutôt que l'acte |
| B. Interprétation et généralisation | Phrase | B1 à B5 | Une interprétation est donnée pour un fait |
| C. Faute et responsabilité | Phrase | C1 à C5 | La faute ou la responsabilité est attribuée ou esquivée |
| D. Pression | Phrase | D1 à D5 | L'autre est contraint plutôt que sollicité |
| E. Écoute manquée | Phrase | E1 à E3 | La phrase répond mal à ce que l'autre vit ou dit |
| F. Indirect | Phrase | F1 à F4 | Le reproche passe par un détour |
| G. Sous-affirmation | Phrase | G1 à G3 | Ce que l'auteur veut ne se voit pas |
| H. Forme écrite | Phrase | H1, H2 | L'intensité passe par la graphie ou le registre |
| I. Indicateurs de message | Message | I1 à I4 | Un défaut qui ne se voit que sur le message entier |
| P. Atouts | Phrase | P1 à P7 | Une bonne pratique présente dans la phrase |

Les familles A à H et les atouts s'annotent phrase par phrase. La famille I s'annote une fois par message.

### Fiche d'un critère

Chaque critère est décrit par une fiche, sous un titre de la forme `#### A1 — Jugement sur la personne`. Elle comporte :

- **Code** : famille et numéro, stable, qui sert d'étiquette d'annotation. Un code n'est jamais réattribué à un autre critère.
- **Définition** : une ou deux phrases opératoires, qui disent ce qu'on doit trouver dans la phrase pour annoter.
- **Inclut** : les formes couvertes.
- **N'inclut pas** : les frontières avec les critères voisins, avec le code vers lequel renvoyer.
- **Indices en français** : marqueurs lexicaux et syntaxiques typiques. Ce sont des indices, pas des règles : un indice ne suffit jamais à annoter, et son absence n'empêche pas d'annoter.
- **Gravité** : un descripteur et un exemple inventé pour les niveaux 1, 2 et 3.
- **Exemples** : trois ou quatre exemples inventés, avec le contexte et la gravité.
- **Contre-exemples** : deux phrases proches qui ne relèvent pas du critère, avec la raison.
- **Conseil générique** : une ou deux phrases affichées sur la carte. Elles qualifient la phrase, jamais la personne, et proposent une piste concrète.
- **Appui et preuve** : les approches qui fondent le critère, avec les sources de la synthèse, et le niveau de preuve (barème A à D du [README du corpus](connaissances/README.md)).
- **Historique** : les étiquettes `tip_*` reprises du corpus historique.

Les fiches d'atouts remplacent le conseil par une rubrique **Effet sur le score**. Les fiches de la famille I décrivent des messages plutôt que des phrases.

Les noms des approches sont ceux des fiches du dossier [approches](connaissances/approches/). Les sources entre crochets renvoient à [sources.md](connaissances/sources.md).

### Format d'une annotation

Une annotation de phrase contient les champs suivants. Les noms de champs sont indicatifs ; le schéma de données les fixera.

```json
{
  "phrase": "Tu ne réponds jamais quand je t'appelle.",
  "criteres": [{"code": "B3", "gravite": 2}, {"code": "C1", "gravite": 1}],
  "atouts": [],
  "incertain": ["E3"],
  "propos_rapporte": false,
  "commentaire": "Reproche implicite porté par la généralisation."
}
```

Une annotation de message contient le registre, les indicateurs de la famille I et la liste des annotations de phrases :

```json
{
  "registre": "proche",
  "relation": "couple",
  "indicateurs": [{"code": "I2", "gravite": 1}],
  "incertain": [],
  "phrases": ["…"]
}
```

- `criteres` et `atouts` ne listent que les codes de gravité 1 à 3. Un code absent vaut 0.
- `incertain` liste les codes dont la présence est douteuse (règle 8). Ils ne sont pas annotés dans `criteres`.
- `propos_rapporte` vaut `true` quand toute la phrase, ou sa partie problématique, est un propos rapporté (règle 4).
- `commentaire` est libre et facultatif. Il est utile pour la relecture humaine, surtout pour justifier une gravité 3 ou un cas limite.
- `registre` prend l'une des valeurs `proche`, `professionnel`, `formel` ou `non_precise` (décision 16). C'est celui que l'auteur aurait choisi ; il est fourni avec l'exemple.
- `relation` précise la relation (`couple`, `famille`, `amis`, `travail`, `voisinage`, `administration`, `inconnu`). Elle sert à équilibrer les exemples et à préparer une spécialisation future ; le modèle V1 ne l'utilise pas.
- Le voisinage se range en `formel` quand il y a un différend ou peu de liens, en `proche` quand les voisins sont amis.

### Annotation par registre

Chaque phrase est d'abord annotée en `non_precise`, pour un lecteur ordinaire. Le LLM vérifie ensuite si un critère sensible au registre change de gravité dans chacun des trois registres, et n'enregistre une annotation supplémentaire que si c'est le cas. Les critères sensibles au registre sont :

| Critère | Proche | Professionnel | Formel |
|---|---|---|---|
| I1 Sécheresse | pèse plus : un « Ok. » froid se remarque | brièveté normale sur un sujet courant | sécheresse normale ; l'absence de formules pèse peu |
| A4 Condescendance | pèse comme ailleurs | pèse plus, surtout envers un pair | pèse plus envers un agent ou un client |
| D5 Conseil non sollicité | souvent toléré | pèse plus | pèse plus |
| F1 Ironie | peut être complice entre proches, seulement aux conditions de la règle 20 (complicité signalée, aucun grief réel dans le message) ; sinon comme ailleurs | pèse plus, sans dépasser 2 (décision 22) | pèse plus, sans dépasser 2 (décision 22) |
| D1 Menace et conséquence | une démarche extérieure annoncée (avocat, police, plainte) est rare et pèse lourd ; une limite éducative proportionnée n'est pas une menace (voir la fiche D1) | une démarche hiérarchique proportionnée est légitime, même dite sèchement (décision 21) | une démarche prévue par une procédure est légitime, même dite sèchement |
| I3 Tiers en copie | pas d'ajustement : les descripteurs de la fiche intègrent déjà l'audience (groupe familial = 2) | enjeu réel, à juger selon le tiers | copie d'un service compétent ou d'une instance prévue : normale |
| H2 Grossièreté | juron sans cible entre proches : pèse peu | pèse comme ailleurs | pèse plus |

**Comment appliquer le tableau.** « Pèse plus » ou « pèse lourd » : +1 niveau par rapport à `non_precise`. « Pèse peu », « souvent toléré », « peut être complice » : −1 niveau ; une gravité 1 tombe alors à 0 et le critère n'est pas annoté dans ce registre (un conseil léger entre proches n'est plus un D5). « Pèse comme ailleurs » ou « enjeu réel » : pas de changement. « Normal » ou « légitime » : le critère peut tomber à 0 si rien d'autre dans la phrase ne le porte (une démarche annoncée calmement, une copie au service compétent) ; une représaille ajoutée (« et vous le regretterez ») le maintient. Quand le registre est fourni avec l'exemple, on annote directement dans ce registre.

Les autres critères (jugement sur la personne, insulte, généralisation, reproche…) gardent la même gravité dans tous les registres.

### Règles générales d'annotation

1. **L'unité est la phrase.** On annote la phrase telle que le découpage l'a produite, même si ce découpage est imparfait. Le reste du message peut aider à comprendre la phrase : savoir à qui renvoie « il », lever le doute sur une ironie, voir qu'une question suit un reproche. Il ne sert pas à attribuer à la phrase un critère qui se trouve dans une autre phrase. Si deux phrases ne forment un critère qu'ensemble (« Tu as encore oublié. Comme toujours. »), on annote la phrase qui porte le marqueur (ici, la seconde, en B3). Pour un faux adoucissement réparti sur deux phrases (« Sans vouloir te vexer. Ton discours était ennuyeux. »), on annote F3 sur la phrase qui dément la précaution, avec ses autres critères ; la phrase de précaution reste à 0, car seule elle ne pique pas.
2. **Plusieurs critères et plusieurs atouts par phrase.** Une phrase peut porter autant de critères et d'atouts qu'elle en contient. On annote chacun séparément, avec sa propre gravité. On n'annote pas deux fois le même mot pour deux critères voisins quand l'un des deux le décrit mieux ; les fiches indiquent lequel dans « N'inclut pas ».
3. **Un critère et un atout peuvent coexister.** « Je suis inquiète, tu ne rentres jamais à l'heure » porte P2 et B3. L'atout ne fait pas disparaître le critère.
4. **Un propos rapporté n'est pas annoté comme si l'auteur le disait.** Ce qui figure entre guillemets, ou après un verbe de parole (« il m'a dit que », « selon elle », « tu m'as écrit »), n'est pas attribué à l'auteur. On met `propos_rapporte` à `true` et on n'annote pas les critères que contient le propos cité. Exceptions et cas voisins :
   - l'auteur reprend le propos à son compte (« et il a bien raison », « je le pense aussi ») : on annote comme si l'auteur le disait ;
   - le fait de rapporter sert à faire pression ou à accuser (« ta mère aussi trouve que tu es égoïste ») : on annote F4, pas A1, et `propos_rapporte` reste à `false`, car l'auteur se sert du propos ;
   - l'auteur cite les mots de son destinataire pour les lui renvoyer avec ironie : on annote F1 ;
   - un texte entre guillemets que l'auteur a écrit lui-même (question à inscrire à un ordre du jour, modèle de message) n'est pas un propos rapporté : on l'annote comme dit par l'auteur ;
   - l'auteur prête à l'autre, par avance, un propos qu'il n'a pas tenu, pour le disqualifier (« ne me fais pas le coup du "j'avais pas vu" ») : ce n'est pas un propos rapporté. On annote B2 (l'excuse est supposée de mauvaise foi), gravité 2, et `propos_rapporte` reste à `false`.
5. **La fermeté sur le fond n'est jamais un critère.** Refuser, maintenir une demande, rappeler un droit, fixer une limite, dire non sans se justifier, annoncer une démarche prévue par une procédure : rien de cela ne suffit à annoter un critère. « Je maintiens ma demande de remboursement » est à 0 partout. Seuls comptent la façon dont la personne est traitée et la pression illégitime (menace, ultimatum, chantage) [LINEHAN-2015a, fiches 6 et 8 ; GLASER-SD].
6. **Une émotion dite comme la sienne n'est pas un critère.** « Je suis en colère », « je suis déçu », « j'en ai assez » relèvent de P2, même quand l'émotion est forte. La colère dite comme sienne n'est ni C2 ni A. Elle suscite plus d'hostilité que la détresse [KUBANY-1992], mais elle n'est pas destructrice en soi [UWASHINGTON-1998]. Le critère n'apparaît que si l'émotion est imputée à l'autre (C2), si elle contient une interprétation de l'acte d'autrui (B5) ou si la graphie la crie (H1).
7. **En cas de doute entre deux gravités, on choisit la plus basse.**
8. **En cas de doute sur la présence d'un critère, on ne l'annote pas** et on ajoute son code au champ `incertain`. Le doute porte sur la présence, pas sur le choix entre deux critères voisins : dans ce dernier cas, on suit les renvois de « N'inclut pas ».
9. **On annote le texte, pas l'auteur.** On ne suppose ni intention, ni histoire de la relation, ni ton de voix. Une phrase qui serait blessante seulement dans un contexte que le texte ne montre pas reste à 0.
10. **Le tutoiement et le vouvoiement sont équivalents.** « Tu es » et « vous êtes » portent les mêmes critères et les mêmes gravités.
11. **La cible compte.** Les critères des familles A à F valent quand la personne visée est le destinataire, une personne absente ou un groupe. Un membre d'un groupe destinataire, même nommé à la troisième personne, est un destinataire et non un absent (décision 32). Quand la cible est une personne absente, décrite à la troisième personne, on baisse la gravité d'un niveau, sans descendre sous 1 : la troisième personne pèse probablement moins que la deuxième [CHIRIL-2020, sections 3 et 4]. Quand l'auteur se vise lui-même (« je suis nul »), on n'annote pas A : on regarde G2.
12. **Les présupposés comptent.** « Si tu étais moins égoïste… » présuppose un jugement : on annote A1. Une négation qui affirme en douce (« je ne dis pas que tu es égoïste, mais… ») relève de F3, avec le critère nié si la suite le confirme.
13. **Les questions comptent.** Une question peut porter un critère (« Tu le fais exprès ? » est B2, « Pourquoi tu mens ? » est E2 et B2). Une vraie question ouverte n'en porte pas.
14. **Les jugements positifs ne sont pas des critères.** « Tu es formidable » n'est pas A1. S'il est ironique, c'est F1. S'il précède un « mais » qui l'annule, c'est F3.
15. **Pas de propos haineux ni identitaire dans les exemples.** Si un texte à annoter en contient, on annote A2 en gravité 3 et on le signale en commentaire. Un stéréotype non haineux (« quelqu'un d'aussi jeune pour ce poste ») relève de A1 gravité 2, 3 s'il est dégradant (décision 29).
16. **La gravité 3 ne sert pas à additionner des critères différents.** Le cumul qui justifie 3 est interne au critère : répétition, intensifs, plusieurs formes du même critère dans la phrase. La co-occurrence de deux critères différents s'annote avec deux codes, chacun à sa propre gravité. C'est l'agrégation du score qui tiendra compte du cumul. Deux marques distinctes du même critère dans la phrase (« c'est bâclé et malhonnête ») sont un cumul, pas un doute : 3, sans appliquer la règle 7 (décision 24).
17. **« J'ai l'impression que… », « je sens que… », « j'ai le sentiment que… », « je crois que… », « je suppose que… » ne sont pas des critères en soi.** On annote le contenu qui suit comme s'il était affirmé, puis on baisse la gravité d'un niveau, sans descendre sous 1. « J'ai l'impression que tu ne m'écoutes jamais » : B3 gravité 1 (au lieu de 2). « J'ai l'impression que tu es un menteur » : A1 gravité 2 (au lieu de 3). « J'ai l'impression que tu le fais exprès » : B2 gravité 1. « J'ai l'impression de compter moins pour toi » : un ressenti sans participe interprétatif ni jugement, donc 0 (P2 possible). La seule exception est « j'ai l'impression d'être + participe » (« d'être utilisée ») ou « d'être + rôle subi » (« d'être la banque de la famille »), qui reste un B5 : la formule y introduit le participe lui-même (décision 25). Un « je suppose que » ironique relève de F1 (décision 26).
18. **Un segment, un code.** Un critère secondaire ne s'ajoute que s'il repose sur d'autres mots de la phrase, qui suffiraient seuls à le justifier. Quand les mêmes mots pourraient porter deux critères, on n'en garde qu'un : celui que désignent les renvois « N'inclut pas » ; à défaut, celui qui décrit le mieux ce que la phrase fait à l'autre. Exemples :
   - « Soit tu changes, soit je pars » : l'alternative (D2) et la conséquence (D1) sont deux segments distincts, on garde les deux ;
   - « Tu dois rendre ce dossier ce soir, point » : « point » (D2) et l'ordre (D3) sont distincts, on garde les deux ;
   - « Discuter avec toi, c'est une perte de temps » : un seul segment, qui vise la personne : A3 seul, pas B1 ;
   - « Tu crois que tu es parfait peut-être ? » : un seul segment, qui renvoie la faute : C4 seul, pas E2 ;
   - « Je vais te réexpliquer doucement » : A4 seul, pas A3 ;
   - une forme indirecte (famille F) qui porte une leçon ou un reproche sur les mêmes mots (« certains devraient apprendre à vivre en communauté ») : F seul, sa gravité couvre le contenu.
19. **Familles D et G s'excluent dans une phrase.** D signale une demande trop forte, G une demande trop faible. Si la phrase porte un critère D, on n'annote pas G, même si la demande est aussi floue (« soit tu changes d'attitude, soit je pars » : D2 et D1, pas G1). Le conseil de D invite déjà à préciser ce qu'on attend. L'exclusion vaut dans une phrase : deux phrases voisines s'annotent chacune pour elle-même (décision 31).
20. **Taquinerie complice entre proches.** En registre `proche`, quand le texte signale la complicité (émoji rieur, surnom affectueux, plaisanterie explicite) et qu'aucun grief réel n'apparaît dans le message, les critères A3, B3, C1, F1 et H1 portés par la plaisanterie baissent d'un niveau, et une gravité 1 tombe à 0 (« t'es toujours en retard 😅, on t'attend au bar »). Si le message contient aussi un vrai reproche, pas de baisse. En `non_precise`, pas de baisse : on ajoute le code au champ `incertain` (règle 9).

### Échelle générale de gravité

| Niveau | Sens général | Repères |
|---|---|---|
| 0 | Absent | Le critère n'est pas dans la phrase. On ne l'écrit pas. |
| 1 | Léger, implicite ou atténué | Le critère se devine ; il est adouci (« un peu », « peut-être », « j'ai l'impression que »), indirect ou porte sur un point mineur. |
| 2 | Net | Le critère est explicite, sans atténuation ni renforcement. C'est le cas le plus fréquent quand le critère est clairement présent. |
| 3 | Fort, appuyé ou cumulé | Le critère est renforcé (intensifs, absolus, graphie, répétition), vise la valeur ou l'identité de la personne, ou en combine plusieurs formes dans la même phrase. |

Chaque fiche précise ce que ces niveaux veulent dire pour son critère. Quand la fiche et l'échelle générale divergent, la fiche l'emporte.

Les atténuateurs baissent la gravité d'un niveau seulement s'ils adoucissent réellement le contenu. Une politesse qui sert l'attaque (« peut-être pourriez-vous demander à quelqu'un qui sait lire un relevé ») n'est pas un atténuateur : pas de −1, et la politesse ironique ou distante relève elle-même de F1 ou A4 selon la règle 18. Les atténuateurs ne font pas non plus disparaître un critère, sauf quand la fiche le dit (par exemple pour B2, une interprétation posée comme une question à vérifier sort du critère). Les intensifs montent la gravité d'un niveau, sans dépasser 3 : « vraiment », « complètement », « totalement », « absolument », « tellement », « carrément », « d'un … incroyable », « le/la plus … du monde ». Un mot qui est lui-même le marqueur du critère ne compte pas comme intensif : « toujours » et « jamais » pour B3, « forcément » pour B4, « point » pour D2. « Franchement » et « honnêtement » ne sont pas des intensifs et ne changent pas la gravité. Dans une ironie, « vraiment », « parfaitement » ou « infiniment » servent l'inversion du sens et ne comptent pas non plus (décision 23).

**Ordre des ajustements.** On part du descripteur de la fiche, qui donne la gravité de base. Puis, dans cet ordre :
1. intensif : +1 ;
2. atténuateur ou formule d'impression (règle 17) : −1 ;
3. registre (section « Annotation par registre ») : +1, −1 ou 0 ;
4. on borne entre 1 et 3 ; seuls le tableau des registres (« pèse peu », « souvent toléré », « peut être complice », « normal », « légitime »), une fiche ou la règle 20 peuvent faire tomber à 0 ;
5. s'il reste une hésitation entre deux niveaux, on prend le plus bas (règle 7).

Le cumul interne qui justifie la gravité 3 (règle 16) passe par le descripteur de la fiche ou par l'intensif : il n'est pas un ajustement de plus. Les règles 7 et 16 ne se contredisent donc pas : la règle 16 dit ce qui peut mener à 3, la règle 7 tranche quand on hésite.

Pour les atouts, la même échelle mesure la netteté de la bonne pratique : 1 partiel ou vague, 2 net, 3 complet et précis. La règle 7 s'applique aussi aux atouts : en cas d'hésitation, le niveau le plus bas.

## Critères problématiques

### A. Attaque de la personne

La famille A regroupe les phrases qui visent ce que la personne **est** plutôt que ce qu'elle **a fait** : un trait, une valeur, une compétence, un rang. C'est le point le plus partagé du corpus, nommé par au moins seize approches (synthèse, tableau 2.1), et le mieux étayé hors des approches : un retour qui détourne l'attention de la tâche vers le soi améliore moins la performance [KLUGER-1996, p. 254], et la critique de la personne suscite plus d'impuissance que celle de la démarche [KAMINS-1999]. Le mépris est présenté comme le plus destructeur des signes observés dans les couples [WILDE-2026].

**Ce qui la distingue des familles voisines.** La famille B porte sur le rapport aux faits : une évaluation donnée pour une observation, une intention ou un avenir affirmés. Elle reste sur l'acte (« ton rapport est bâclé », B1), alors que A passe à la personne (« tu es bâclé », A1). La famille C porte sur la faute d'un événement, pas sur la valeur de la personne. La famille F couvre l'attaque indirecte : quand le mépris passe par l'ironie, on annote F1 et, si la cible est rabaissée, A3. La famille H2 couvre la grossièreté qui ne vise personne.

#### A1 — Jugement sur la personne

- **Définition.** La phrase attribue à une personne un trait de caractère, de compétence ou de valeur, ou lui colle une étiquette, au lieu de décrire un acte.
- **Inclut.**
  - « Tu es » ou « vous êtes » suivi d'un adjectif de caractère ou de valeur (égoïste, irresponsable, paresseux, malhonnête).
  - Un nom d'étiquette sans visée injurieuse (« un menteur », « une mauvaise mère », « un tire-au-flanc »).
  - Le diagnostic sauvage (« tu es parano », « c'est pathologique chez toi »).
  - Le jugement moral sur la personne (« tu n'as aucun sens moral »).
  - Le présupposé de jugement (« avec ton égoïsme habituel »).
- **N'inclut pas.**
  - Un acte ou un produit jugé : « ton rapport est bâclé » relève de B1, « tu es bâclé » de A1. Une activité habituelle jugée globalement (« tu cuisines comme un pied », « tu conduis très mal ») vise une compétence : A1. Un résultat précis jugé (« ce gratin est raté ») : B1.
  - Un mot injurieux ou grossier adressé à la personne : A2.
  - Un rabaissement qui place l'auteur au-dessus (« même un enfant… ») : A3.
  - La comparaison à quelqu'un d'autre : A5.
  - Le jugement sur soi (« je suis nul ») : hors de A, voir G2.
  - Un « toujours » ou « jamais » qui transforme un acte en trait : B3, et A1 seulement si un trait est aussi nommé.
- **Indices en français.** « tu es / vous êtes » + adjectif évaluatif ; « tu n'es qu'un… » ; « quel / quelle + nom » ; « d'un + nom de défaut + incroyable » ; suffixes nominaux de trait (-isme, -té : égoïsme, lâcheté) appliqués à la personne ; « c'est bien toi », « ça te ressemble ».
- **Gravité.**

| Niveau | Descripteur | Exemple |
|---|---|---|
| 1 | Trait atténué ou limité à un domaine | « Tu es un peu tête en l'air pour les papiers. » |
| 2 | Étiquette nette | « Vous êtes négligent. » |
| 3 | Étiquette globale sur la valeur de la personne, ou plusieurs étiquettes | « Tu es égoïste, lâche et incapable d'aimer. » |

- **Exemples.**

| Contexte | Phrase | Gravité |
|---|---|---|
| Couple | « Tu es d'un égoïsme incroyable. » | 3 |
| Voisinage | « Vous êtes d'un sans-gêne rare. » | 2 |
| Famille | « Tu es trop susceptible, on ne peut rien te dire. » | 2 |
| Amis | « Tu es un peu radin sur ce coup. » | 1 |
| Travail | « Tu es désorganisé. » | 2 |

- **Contre-exemples.**
  - « Tu es arrivé à 21 h au lieu de 19 h. » Acte daté : P1, aucun critère.
  - « Je suis vraiment nul avec les formulaires. » L'auteur se vise lui-même : pas A1, au plus G2.
- **Conseil générique.** Cette phrase décrit ce que la personne est plutôt que ce qui s'est passé. Essayez de nommer l'acte précis, avec sa date ou sa fréquence.
- **Appui et preuve.** cnv [ROSENBERG-2015, p. 15-17 et 26-28], message-je-gordon [GORDON-2018], gottman [WILDE-2026], feedback-sbi [CCL-2025 ; KAMINS-1999], distorsions-cognitives [ROBINSON-2021], entretien-motivationnel [MILLER-2013, p. 8-10], politesse-face [BROWN-1987], taxonomies-tal [WULCZYN-2017]. Niveau **B, fragile** : expériences sur la critique de la personne chez l'enfant [KAMINS-1999] et méta-analyse sur la performance [KLUGER-1996], jamais sur la réception d'un message écrit privé.
- **Historique.** `tip_labelling`, `tip_morality` (quand le jugement moral vise la personne).

#### A2 — Insulte

> **Avertissement.** Cette fiche cite de vraies injures et des mots grossiers, pour calibrer la gravité (décision 20).

- **Définition.** Un mot ou une expression injurieux adressé à une personne ou qui la désigne, dont la fonction est de l'offenser.
- **Inclut.**
  - Les injures (« crétin », « abruti », « connard »).
  - Les mots familiers dévalorisants employés comme apostrophe (« espèce de… », « pauvre type »).
  - Les métaphores animales ou d'objet appliquées à la personne (« vieux chameau », « boulet »).
  - Les injures atténuées par la forme (« t'es vraiment un c… ») ou par un faux euphémisme.
- **N'inclut pas.**
  - Un adjectif de caractère sans visée injurieuse (« égoïste ») : A1.
  - Un juron qui ne vise personne (« quelle galère, bordel ») : H2.
  - Le rabaissement sans mot injurieux (« même un enfant aurait compris ») : A3.
  - L'insulte affectueuse entre proches, explicite par le contexte (« mon gros nul, tu m'as manqué ») : 0, ou `incertain` si le ton n'est pas lisible.
- **Indices en français.** « espèce de », « pauvre + nom », « bande de », noms injurieux courants, noms d'animaux en apostrophe, « sale + nom », injures abrégées ou masquées par des astérisques.
- **Gravité.**

| Niveau | Descripteur | Exemple |
|---|---|---|
| 1 | Mot familier dévalorisant, faible | « Arrête de faire l'andouille avec ce dossier. » |
| 2 | Insulte nette | « Espèce d'incapable. » |
| 3 | Insulte grossière, répétée ou dégradante | « T'es qu'un pauvre con, un vrai boulet. » |

- **Exemples.**

| Contexte | Phrase | Gravité |
|---|---|---|
| Voisinage | « Bande d'abrutis, vous avez encore bloqué le portail. » | 2 |
| Famille | « Ton frère est un crétin fini. » (tiers absent, gravité baissée d'un niveau, règle 11) | 2 |
| Couple | « Pauvre idiot, tu crois vraiment que je vais céder ? » | 2 |
| Amis | « T'es un boulet, sérieux. » | 1 |
| Travail | « T'es un boulet. » | 1 |

- **Contre-exemples.**
  - « Ce formulaire est débile. » Le mot vise une chose : H2 de gravité 1, pas A2.
  - « Il m'a traité d'idiot devant tout le monde. » Propos rapporté (règle 4) : 0 pour A2, éventuellement P1.
- **Conseil générique.** Un mot blessant risque d'occuper toute la place du message. Retirez-le et dites ce qui s'est passé et ce que vous attendez.
- **Appui et preuve.** gottman [WILDE-2026], eft-johnson [JOHNSON-2008, p. 123], dear-man-tcd [LINEHAN-2015a, fiche 6], politesse-face [KERBRAT-ORECCHIONI-2010, p. 30-32], taxonomies-tal [PERSPECTIVE-SD ; OLLAGNIER-2022, p. 871], cps-sante-publique-france [SPF-2025, p. 153-154]. Niveau **C** : consensus large et attribut distinct dans les outils de modération, sans étude de réception d'un message privé. Une métaphore animale dégrade davantage qu'une accusation de même force [KERBRAT-ORECCHIONI-2010, p. 31-32], et une formule de politesse ne neutralise pas une attaque forte [KERBRAT-ORECCHIONI-2010, p. 14-15].
- **Historique.** `tip_labelling`, `tip_provocation`.

#### A3 — Mépris, moquerie

- **Définition.** La phrase rabaisse la personne, la tourne en dérision ou la traite de haut, en la plaçant au-dessous de l'auteur ou de la norme.
- **Inclut.**
  - Le rabaissement (« même un enfant aurait compris »).
  - La moquerie sur un défaut, un goût, une capacité.
  - Le dégoût ou le dédain affichés envers la personne (« tu me fais pitié »).
  - Le « tu n'as que ce que tu mérites » dit pour humilier.
- **N'inclut pas.**
  - L'ironie, quand le sens est inversé (« bravo, quel génie ») : F1, et A3 en plus seulement si le rabaissement reste lisible au sens littéral (« bravo, même mon chat aurait fait mieux »).
  - La supériorité qui prend la forme d'une aide ou d'une explication imposée : A4.
  - La comparaison à une personne nommée : A5.
  - L'étiquette sans rabaissement explicite : A1.
- **Indices en français.** « même un(e)… », « c'est pourtant pas sorcier », « c'est simple pourtant » (sans explication à la suite ; avec une explication imposée, A4), « à ton âge », « tu me fais pitié / rire », « laisse tomber, c'est pas pour toi », onomatopées de dérision (« pff », « lol » moqueur), « niveau zéro ».
- **Gravité.**

| Niveau | Descripteur | Exemple |
|---|---|---|
| 1 | Pointe, rabaissement léger | « C'était pourtant pas compliqué. » |
| 2 | Rabaissement net | « Même un enfant de cinq ans aurait su remplir ce formulaire. » |
| 3 | Humiliation, dégoût ou dérision appuyée | « Tu me fais pitié, franchement, pathétique. » |

- **Exemples.**

| Contexte | Phrase | Gravité |
|---|---|---|
| Travail | « Même un stagiaire aurait vu l'erreur. » | 2 |
| Famille | « À ton âge, ne pas savoir faire un chèque, bravo. » | 2 (et F1 de gravité 1) |
| Couple | « Laisse tomber, la cuisine c'est pas pour toi. » | 1 |
| Voisinage | « Votre jardin fait honte à toute la rue, c'est risible. » | 3 |

- **Contre-exemples.**
  - « Ce n'était pas compliqué pour moi, je peux te montrer si tu veux. » Pas de rabaissement ; l'aide est proposée par une question implicite (à la limite de A4, gravité 0).
  - « On a bien ri de ma gaffe hier. » Autodérision : pas de cible autre que l'auteur.
- **Conseil générique.** Cette phrase peut être lue comme un rabaissement. Dites ce qui n'a pas fonctionné sans comparer le niveau de l'autre au vôtre.
- **Appui et preuve.** gottman [WILDE-2026], conversations-cruciales [KOLB-2026], dear-man-tcd [LINEHAN-2015a, fiche 6], message-je-gordon [GORDON-2018], radical-candor [SCOTT-2015], taxonomies-tal [PRICE-2020 ; OLLAGNIER-2022, p. 871], cps-sante-publique-france [SPF-2025, p. 154]. Niveau **C** : le mépris codé dans des interactions réelles faisait partie des signes qui prédisaient le divorce [UWASHINGTON-1998], sans validation indépendante [HEYMAN-2001] ; l'accord des annotateurs sur « méprisant » est faible [PRICE-2020, p. 119-120].
- **Historique.** `tip_provocation`.

#### A4 — Condescendance

- **Définition.** La phrase affiche une supériorité de savoir ou de statut sous une forme d'aide, d'explication ou de bienveillance : l'autre est traité comme moins capable qu'il n'est.
- **Inclut.**
  - L'explication imposée ou appuyée (« je vais vous expliquer lentement »).
  - L'aide imposée qui retire la tâche (« laisse, je m'en occupe »).
  - Le ton professoral ou le compliment de haut (« c'est bien, tu progresses »).
  - L'infantilisation (« mon petit », « ma pauvre », diminutifs non sollicités).
  - La bienveillance affichée après une critique (« je dis ça pour toi, hein », « c'est pour ton bien ») : gravité 1. Seule, sans critique dans le message, 0.
  - L'hyperpolitesse qui marque la distance (« si Madame veut bien se donner la peine »).
- **N'inclut pas.**
  - Le rabaissement explicite (« même un enfant ») : A3.
  - Le conseil imposé sur la vie de l'autre (« tu devrais consulter ») : D5.
  - Une explication demandée par l'autre ou nécessaire : 0.
  - L'hyperpolitesse ironique qui inverse le sens (« merci infiniment pour votre réactivité » après trois relances) : F1.
- **Indices en français.** « je vais vous (ré)expliquer », « lentement », « comme je l'ai déjà dit », « vous n'êtes pas sans savoir », « c'est simple : il suffit de… » (suivi d'une explication imposée), « laisse, je vais le faire », « mon petit / ma petite », « tu comprendras plus tard », « c'est mignon ».
- **Gravité.**

| Niveau | Descripteur | Exemple |
|---|---|---|
| 1 | Paternalisme léger | « Ne t'inquiète pas, je vais t'expliquer comment on fait. » |
| 2 | Ton professoral net | « Je vous réexplique, puisque visiblement ce n'était pas clair. » |
| 3 | Infantilisation | « Écoute bien, mon petit, je vais le dire très lentement. » |

- **Exemples.**

| Contexte | Phrase | Gravité |
|---|---|---|
| Administration | « Je vais vous réexpliquer lentement la procédure. » | 2 |
| Couple | « Laisse, je m'en occupe, ce sera plus simple. » | 1 |
| Famille | « Tu comprendras quand tu auras des enfants, ma chérie. » | 2 |
| Amis | « C'est mignon que tu crois encore à ce projet. » | 2 |
| Travail | « Je vais te réexpliquer le tableur, doucement cette fois. » | 2 |

- **Contre-exemples.**
  - « Veux-tu qu'on regarde ensemble le formulaire ? » Aide proposée par une question : 0, plutôt P4.
  - « Pour rappel, le dossier doit comporter trois pièces. » Rappel informatif sans marque de supériorité : 0.
- **Conseil générique.** Cette phrase peut donner l'impression de parler de haut. Proposez votre aide par une question, et laissez l'autre dire s'il en a besoin.
- **Appui et preuve.** taxonomies-tal [WANG-2019, p. 3711 ; PRICE-2020 ; PEREZ-ALMENDROS-2020], message-je-gordon [GORDON-2018], triangle-karpman [EMERALD-2015], politesse-face [KERBRAT-ORECCHIONI-2010, p. 7]. Niveau **C** : accord κ = 0,593 sur des paires de Reddit [WANG-2019], faible sur des commentaires de presse [PRICE-2020, p. 119-120]. La condescendance dépend du statut des interlocuteurs [WANG-2019, p. 3711] et se voit mal dans un énoncé isolé [WANG-2019, p. 3712] : en cas de doute, `incertain`.
- **Historique.** Aucune étiquette.

#### A5 — Comparaison dévalorisante

- **Définition.** La personne est comparée à quelqu'un d'autre, nommé ou désigné, à son désavantage.
- **Inclut.**
  - La comparaison explicite (« ton frère, lui, … »).
  - La comparaison à un groupe ou à une norme sociale (« les autres parents, eux, … »).
  - La comparaison à un ancien partenaire, collègue ou locataire.
  - La comparaison à une version passée de la personne (« tu étais plus drôle avant »).
- **N'inclut pas.**
  - Le rabaissement sans terme de comparaison (« même un enfant… », où l'enfant n'est pas une personne réelle mais une échelle) : A3.
  - Le « certains savent ranger leur vaisselle », où la comparaison sert d'allusion : F2, et A5 seulement si la comparaison vise nettement une personne identifiable.
  - Une comparaison factuelle sans évaluation (« ton frère a envoyé son dossier lundi ») : 0, ou F2 si le contexte en fait un reproche implicite.
- **Indices en français.** « X, lui / elle, … », « contrairement à », « pas comme », « les autres + verbe », « au moins + nom + verbe », « avant, tu… », « ton prédécesseur ».
- **Gravité.**

| Niveau | Descripteur | Exemple |
|---|---|---|
| 1 | Allusion comparative | « D'autres arrivent à répondre plus vite. » |
| 2 | Comparaison explicite à une personne | « Ta sœur, elle, appelle sa mère. » |
| 3 | Comparaison humiliante ou répétée | « Ton ex, au moins, savait se tenir en public, toi jamais. » |

- **Exemples.**

| Contexte | Phrase | Gravité |
|---|---|---|
| Famille | « Ta sœur, elle, pense à appeler sa mère. » | 2 |
| Couple | « Mon ex, au moins, me faisait rire. » | 2 |
| Voisinage | « Les anciens locataires, eux, respectaient le règlement. » | 2 |
| Travail | « Ton prédécesseur rendait ses chiffres à l'heure. » | 2 |

- **Contre-exemples.**
  - « J'aimerais qu'on s'organise comme chez tes parents pour les courses. » La comparaison porte sur une organisation et sert une demande : 0, plutôt P4.
  - « Cette année, le dossier est arrivé plus tôt que l'an dernier. » Comparaison favorable et factuelle : 0.
- **Conseil générique.** Une comparaison avec quelqu'un d'autre est souvent reçue comme un jugement. Parlez de la situation présente et de ce que vous souhaitez.
- **Appui et preuve.** cnv [ROSENBERG-2015, p. 18-19], cps-sante-publique-france [SPF-2025, p. 153-154]. Niveau **C** : deux fiches seulement ; dans une méta-analyse, le retour comparant aux autres ne modifie pas significativement l'effet du retour sur la performance [KLUGER-1996], ce qui ne dit rien de la blessure relationnelle.
- **Historique.** `tip_comparison`.

### B. Interprétation et généralisation

La famille B regroupe les phrases qui présentent comme un fait ce qui est une interprétation : une évaluation, une intention, une règle tirée de quelques cas, un avenir sombre. Le problème n'est pas d'interpréter, mais de livrer l'interprétation comme une certitude, sans les faits qui la fondent. Neuf fiches nomment l'intention prêtée et six la conclusion donnée pour un fait (synthèse, tableau 2.2). C'est l'un des rares phénomènes appuyés par une expérience sur son mécanisme : à dommage égal, un tort jugé intentionnel paraît plus grave [AMES-2013]. Plusieurs approches conseillent de garder l'interprétation en la signalant comme telle [KOLB-2026 ; ROSENBERG-2015, p. 30].

**Ce qui la distingue des familles voisines.** La famille A vise la personne ; B vise le rapport aux faits et peut porter sur un acte, un objet ou une situation. Quand une généralisation aboutit à un trait (« tu es toujours en retard, tu es irresponsable »), on annote B3 et A1. La famille C attribue la faute d'un événement ; B2 attribue un motif. « C'est à cause de toi qu'on est en retard » est C1 ; « tu as fait exprès de nous mettre en retard » est B2. La famille F laisse l'interprétation implicite ; B l'énonce.

#### B1 — Évaluation présentée comme une observation

- **Définition.** La phrase énonce une conclusion ou une opinion sur un acte, un objet ou une situation comme s'il s'agissait d'un fait, sans le fait observable qui la fonde.
- **Inclut.**
  - Le verdict sur un travail, un service, un acte (« votre dossier est bâclé »).
  - L'évaluation globale d'une situation (« c'est n'importe quoi », « c'est inadmissible »).
  - Le qualificatif évaluatif d'un acte (« ta réponse était agressive »).
  - Le jugement moral sur un acte (« ce que tu as fait est honteux »).
- **N'inclut pas.**
  - Le jugement sur la personne (« tu es bâclé ») : A1.
  - L'intention prêtée (« tu l'as bâclé exprès ») : B2.
  - Le « toujours » ou « jamais » : B3, en plus de B1 si un verdict est aussi présent.
  - L'opinion signalée comme telle (« je trouve que le dossier manque de détails ») : 0, c'est une évaluation assumée. Exception : un verdict moral ou très fort reste B1 gravité 1 malgré « je trouve » (« je trouve votre réponse honteuse ») (décision 27).
  - L'émotion dite comme sienne (« ça me déçoit ») : P2.
- **Indices en français.** « c'est » + adjectif évaluatif (inadmissible, nul, scandaleux, honteux, inacceptable, n'importe quoi) ; adjectifs évaluatifs sur un nom d'acte ou d'objet (« travail bâclé », « réponse méprisante ») ; absence de date, de chiffre ou de fait. Les marques « je trouve », « à mon avis », « il me semble » font sortir du critère.
- **Gravité.**

| Niveau | Descripteur | Exemple |
|---|---|---|
| 1 | Évaluation modérée ou partielle | « Le compte rendu est un peu léger. » |
| 2 | Verdict net, sans fait | « Votre dossier est bâclé. » |
| 3 | Verdict fort, moral ou total | « Ce que vous avez fait est scandaleux et indigne. » |

- **Exemples.**

| Contexte | Phrase | Gravité |
|---|---|---|
| Administration | « Votre traitement de mon dossier est inadmissible. » | 2 |
| Voisinage | « Votre haie est dans un état lamentable. » | 2 |
| Couple | « Ta façon de parler à ma mère était honteuse. » | 3 |
| Amis | « Ta soirée était un peu ratée, non ? » | 1 |
| Travail | « Ta présentation était catastrophique. » | 2 |

- **Contre-exemples.**
  - « Votre dossier ne comporte pas l'avis d'imposition. » Fait vérifiable : P1.
  - « Je trouve que ce compte rendu manque de chiffres. » Évaluation signalée comme opinion : 0.
- **Conseil générique.** Cette phrase donne une conclusion sans le fait qui la fonde. Commencez par ce qui s'est passé, puis présentez votre avis comme le vôtre.
- **Appui et preuve.** cnv [ROSENBERG-2015, p. 26], conversations-difficiles [CRC-SD], conversations-cruciales [KOLB-2026], feedback-sbi [CCL-2025], faber-mazlish [MAGEAU-2022], taxonomies-tal [DANESCU-NICULESCU-MIZIL-2013, p. 253-254]. Niveau **C** : consensus d'approches sans étude de réception d'une évaluation contre une observation.
- **Historique.** `tip_fact` (quand l'étiquette signalait l'absence de fait), `tip_interpretation`.

#### B2 — Intention prêtée

- **Définition.** La phrase attribue à l'autre un motif, une pensée, une intention ou un sentiment comme une certitude.
- **Inclut.**
  - L'intention (« tu fais exprès », « pour me nuire »).
  - La lecture de pensée (« tu te fiches de ce que je ressens », « vous pensez que je vais lâcher »).
  - Le motif caché (« c'est juste pour avoir la paix »).
  - La question qui présuppose l'intention (« tu le fais exprès ? »).
  - « Tu me prends pour… » (« tu me prends pour une banque ») : gravité 2 (décision 25).
- **N'inclut pas.**
  - L'hypothèse soumise à l'autre (« je me demande si c'est un oubli, peux-tu me dire ? ») : 0, et P5 si le point de vue de l'autre est demandé.
  - Le ressenti qui contient une interprétation (« je me sens ignoré ») : B5. Si un motif est en plus affirmé (« je me sens ignoré, tu le fais exprès »), B5 et B2.
  - L'émotion imputée (« tu me rends folle ») : C2.
  - Le verdict sur l'acte sans motif (« ta réponse était sèche ») : B1.
- **Indices en français.** « exprès », « pour me + verbe », « tu cherches à », « tu veux que », « tu te fiches de », « tu penses que », « en fait tu », « c'est juste pour », « je sais très bien que tu », « avoue que ». Les marques « on dirait que », « j'ai l'impression que » baissent d'un niveau sans faire sortir.
- **Gravité.**

| Niveau | Descripteur | Exemple |
|---|---|---|
| 1 | Supposition atténuée | « On dirait que ça t'arrange de ne pas répondre. » |
| 2 | Intention affirmée | « Tu fais exprès de m'ignorer. » |
| 3 | Intention malveillante affirmée avec force | « Vous cherchez clairement à me pousser à la démission. » |

- **Exemples.**

| Contexte | Phrase | Gravité |
|---|---|---|
| Couple | « Tu te fiches de ce que je ressens. » | 2 |
| Voisinage | « Vous avez planté cette haie pour nous cacher le soleil. » | 2 |
| Travail | « Tu m'as écarté de la réunion pour me décrédibiliser. » | 3 |
| Famille | « J'ai l'impression que tu préfères ne pas venir. » | 1 |

- **Contre-exemples.**
  - « Je n'étais pas invité ; est-ce un oubli ? » Question ouverte sur l'intention : 0.
  - « Tu as dit que tu passerais et tu n'es pas venu. » Fait : P1.
- **Conseil générique.** Cette phrase affirme ce que l'autre pense ou veut. Décrivez ce que vous avez constaté et demandez-lui ce qu'il en est.
- **Appui et preuve.** cnv [ROSENBERG-2015, p. 29-30], message-je-gordon [GORDON-2018], approche-centree-personne [ROGERS-1946], espere-salome [ACLYON-2021], negociation-raisonnee [GLASER-SD], conversations-difficiles [CRC-SD], conversations-cruciales [PAHL-2021], distorsions-cognitives [ROBINSON-2021 ; BECK-2025, p. 3], dear-man-tcd [LINEHAN-2015a, fiche 5a]. Niveau **C** : mécanisme appuyé par expérience [AMES-2013], sans test de réception d'un message. La lecture de pensée est l'une des distorsions les plus faciles à classer automatiquement [SHREEVASTAVA-2021].
- **Historique.** `tip_interpretation`.

#### B3 — Généralisation

- **Définition.** Un cas ou quelques cas sont érigés en règle par un absolu ou une fréquence exagérée, sur la personne, sur un groupe ou sur une situation.
- **Inclut.**
  - Les absolus de temps (« toujours », « jamais », « à chaque fois », « sans arrêt »).
  - Les absolus de personnes (« tout le monde », « personne »).
  - Les habitudes affirmées (« comme d'habitude », « encore », « une fois de plus » quand ils accusent).
  - La généralisation sur un groupe auquel appartient le destinataire (« vous, les propriétaires… »).
- **N'inclut pas.**
  - Un « toujours » exact et vérifiable (« le bus passe toujours à 8 h 10 ») : 0 [ROSENBERG-2015, p. 31]. Un absolu borné à une série précise (« à chacun de mes trois appels cette semaine ») : 0, P1 possible. Un absolu non borné qui porte sur un service ou une procédure, et peut être exact (« à chaque appel, on me renvoie vers un autre service ») : B3 gravité 1. Sur la conduite du destinataire, l'absolu non borné garde la gravité de la fiche.
  - Un constat sur une chose, un horaire ou une habitude, qui n'accuse personne et ne plaint pas un mauvais traitement (« le bus arrive toujours en retard », « il pleut toujours le lundi ») : 0. Dès qu'une personne ou un service est mis en cause pour sa conduite (« la mairie ne répond jamais »), le critère s'applique.
  - Une fréquence réelle et datée (« c'est la troisième fois ce mois-ci ») : P1.
  - Le « tout le monde pense comme moi », qui invoque des tiers pour appuyer un avis : F4. Si un absolu sur la personne est aussi présent, F4 et B3.
  - La prédiction (« ça finira toujours mal ») : B4.
- **Indices en français.** « toujours », « jamais », « à chaque fois », « tout le temps », « systématiquement », « sans arrêt », « comme d'habitude », « encore » (accusateur), « une fois de plus », « tout le monde », « personne », « rien », « vous, les… ».
- **Gravité.**

| Niveau | Descripteur | Exemple |
|---|---|---|
| 1 | Fréquence exagérée sans absolu | « Tu oublies souvent de prévenir. » |
| 2 | Absolu sur un comportement | « Vous ne répondez jamais. » |
| 3 | Absolu qui devient un trait, ou absolus cumulés | « Tu ne penses jamais à personne, c'est toujours toi d'abord. » |

- **Exemples.**

| Contexte | Phrase | Gravité |
|---|---|---|
| Administration | « Vos services ne répondent jamais aux courriers. » | 2 |
| Voisinage | « Comme d'habitude, personne n'a sorti les poubelles. » | 2 |
| Famille | « Tu oublies systématiquement l'anniversaire de maman. » | 2 |
| Amis | « C'est encore moi qui organise, comme d'habitude. » | 1 |
| Travail | « Tu arrives en retard à chaque réunion. » | 2 |

- **Contre-exemples.**
  - « Depuis septembre, le colis a été livré en retard quatre fois sur cinq. » Fréquence réelle : P1.
  - « Je t'aimerai toujours. » Absolu sans reproche : 0.
- **Conseil générique.** Un « toujours » ou un « jamais » invite l'autre à chercher l'exception plutôt qu'à vous entendre. Donnez plutôt les faits et leur fréquence réelle.
- **Appui et preuve.** cnv [ROSENBERG-2015, p. 31], gottman [PANGANIBAN-2022], conversations-difficiles [CRC-SD], distorsions-cognitives [ROBINSON-2021], cps-sante-publique-france [SPF-2025, p. 153-154], taxonomies-tal [PRICE-2020]. Niveau **C** : consensus de six fiches d'origines différentes, sans étude comparant une phrase généralisante et la même phrase datée ; un « je » qui contient une généralisation reste un reproche [WILDE-2013].
- **Historique.** `tip_generalisation`.

#### B4 — Prédiction sombre

- **Définition.** Un avenir négatif, pour l'autre, pour la relation ou pour la situation, est annoncé comme certain.
- **Inclut.**
  - L'échec annoncé (« tu vas tout rater »).
  - La fatalité sur la relation (« ça finira mal, comme toujours »).
  - Le découragement de l'effort de l'autre (« ça ne sert à rien, tu n'y arriveras pas »).
- **N'inclut pas.**
  - La crainte dite comme une crainte (« j'ai peur que ça se passe mal ») : 0, plutôt P2.
  - La conséquence annoncée par l'auteur lui-même (« si rien ne change, je partirai ») : D1 si c'est une menace, 0 si c'est une information dite calmement.
  - La prédiction sur soi (« je n'y arriverai jamais ») : G2 au plus.
- **Indices en français.** futur simple ou proche négatif (« tu vas », « ça va », « ça finira »), « de toute façon », « c'est perdu d'avance », « tu verras », « ça ne marchera jamais », « tu le regretteras ».
- **Gravité.**

| Niveau | Descripteur | Exemple |
|---|---|---|
| 1 | Crainte présentée comme une quasi-certitude | « Ça risque encore de mal finir. » |
| 2 | Prédiction sombre affirmée | « Tu vas te planter, c'est sûr. » |
| 3 | Fatalité ou découragement global | « De toute façon tu ne t'en sortiras jamais, c'est perdu d'avance. » |

- **Exemples.**

| Contexte | Phrase | Gravité |
|---|---|---|
| Couple | « Ça finira encore mal, comme d'habitude. » | 2 (et B3) |
| Famille | « Tu verras, tu le regretteras toute ta vie. » | 2 |
| Amis | « Ton projet de bar ne marchera jamais. » | 2 |
| Travail | « Cette réorganisation va encore tout casser. » | 1 |

- **Contre-exemples.**
  - « J'ai peur que le délai soit trop court. » Crainte dite comme sienne : P2.
  - « Sans le justificatif, le dossier sera refusé. » Information procédurale exacte : 0.
- **Conseil générique.** Cette phrase annonce l'avenir comme certain. Dites plutôt ce qui vous inquiète, comme une inquiétude.
- **Appui et preuve.** cnv [ROSENBERG-2015, p. 30], distorsions-cognitives [ROBINSON-2021], feedback-sbi [KLUGER-1996]. Niveau **C** : le retour décourageant a un effet moyen négatif sur la performance [KLUGER-1996, tableau 2], ce qui ne porte pas sur la relation.
- **Historique.** Aucune étiquette.

#### B5 — Ressenti-jugement (pseudo-sentiment)

- **Définition.** La phrase se présente comme l'expression d'un ressenti, mais le mot employé décrit ce que l'autre aurait fait : il contient une interprétation de l'acte d'autrui.
- **Règle (décision 11).**
  - gravité 1 quand aucun agent n'est nommé (« je me sens rejeté ») ;
  - gravité 2 quand un agent est nommé (« rejeté par toi », « tu m'as abandonnée ») ;
  - la gravité 3 n'est pas utilisée : l'accusation, l'intention ou la généralisation qui l'accompagnent s'annotent avec leurs propres codes (C1, B2, B3).
- **Inclut.**
  - « Je me sens » ou « je suis » suivi d'un participe qui suppose un agent : abandonné, trahi, rejeté, manipulé, ignoré, méprisé, humilié, utilisé, attaqué, incompris, pas écouté, pas respecté, pris pour un idiot.
  - « J'ai l'impression d'être » ou « je me sens » suivi d'un rôle subi : « la banque de la famille », « la bonne », « la cinquième roue du carrosse » (décision 25).
- **N'inclut pas.**
  - Un sentiment au sens strict (triste, inquiet, en colère, seul, déçu, épuisé, blessé sans agent) : P2.
  - « Tu me rends triste », où l'émotion est imputée à l'autre : C2.
  - « J'ai l'impression que tu… », « je sens que tu… » : on annote le contenu qui suit (règle 17), pas B5.
  - La même tournure quand la cause est une chose (« je me sens dépassé par ce dossier ») : 0, ou P2. Le corpus historique faisait la même différence.
- **Indices en français.** « je me sens + participe passé », « je me suis senti + participe », « j'ai l'impression d'être + participe », « par toi », « par vous », « de ta part ».
- **Gravité.**

| Niveau | Descripteur | Exemple |
|---|---|---|
| 1 | Participe interprétatif sans agent | « Je me sens un peu laissée de côté. » |
| 2 | Participe avec agent nommé | « Je me sens trahi par toi. » |
| 3 | Non utilisé (décision 11) | — |

- **Exemples.**

| Contexte | Phrase | Gravité |
|---|---|---|
| Couple | « Je me sens abandonnée depuis ton nouveau travail. » | 1 |
| Famille | « Je me suis senti humilié par toi au repas. » | 2 |
| Amis | « J'ai l'impression d'être utilisée par la bande. » | 2 |
| Travail | « Je me sens ignoré dans cette équipe. » | 1 |

- **Contre-exemples.**
  - « Je suis triste qu'on ne se soit pas vus. » Sentiment : P2.
  - « Je me sens perdu avec ces nouvelles règles. » Cause non humaine : 0, P2.
- **Conseil générique.** Ce mot décrit autant ce que l'autre aurait fait que ce que vous ressentez. Vous pouvez dire l'émotion elle-même (tristesse, inquiétude…) et ce qui s'est passé.
- **Appui et preuve.** Jugé problématique par cnv [ROSENBERG-2015, p. 41-43], les critiques du message-je [WIKIPEDIA-2026b], gottman quand le « je » contient un jugement [WILDE-2013], espere-salome [ACLYON-2021], distorsions-cognitives [ROBINSON-2021]. Accepté par eft-johnson s'il est dit sans blâme [JOHNSON-2008, p. 132 et 139] et par le Gottman Institute [WILDE-2013] ; le sentiment d'être rejeté est une expérience documentée [LEARY-1998]. Niveau : **non validé, approches en désaccord**. D'où la pondération faible retenue.
- **Historique.** `tip_denial` (en partie, selon l'audit), `tip_feeling` (à réviser).
- **Étude détaillée.** [Juger le prédicat, pas le « je me sens »](connaissances/pseudo-sentiments.md) : tests de l'agent et de la proposition, zone grise (blessé, déçu, sous pression), sources.

### C. Faute et responsabilité

La famille C regroupe les phrases qui distribuent la faute ou la responsabilité : l'autre est désigné comme cause d'un problème ou de ce qu'on ressent, une dette est invoquée, la faute est renvoyée, ou l'auteur se présente comme sans choix. Dix fiches nomment le reproche (synthèse, tableau 2.3). Deux études font juger des formulations manipulées : les énoncés accusateurs en « tu » sont jugés plus aversifs [KUBANY-1992], et dans des messages écrits de conflit, la formulation en « je » est jugée moins susceptible de provoquer la défensive [ROGERS-2018]. Le blâme est décrit comme le moteur de nombreux conflits [BURNS-2008], et chercher sa propre part le réduit [CRC-SD ; GOTTMAN-INSTITUTE-2013].

**Ce qui la distingue des familles voisines.** La famille A juge la valeur de la personne ; C la rend responsable d'un événement. La famille B affirme un motif ou une règle ; C affirme une cause. La famille D contraint pour l'avenir ; C règle le passé, sauf C3 qui utilise la dette pour obtenir quelque chose (on annote alors C3, et D3 seulement si une exigence est aussi formulée).

#### C1 — Reproche

- **Définition.** La phrase attribue à l'autre la faute d'un problème, d'un retard, d'un échec ou d'un dommage, sans reconnaître d'autre cause.
- **Inclut.**
  - La faute explicite (« c'est ta faute », « à cause de vous »).
  - Le reproche d'un acte (« tu as encore laissé la porte ouverte »), quand la phrase désigne l'autre comme responsable et pas seulement le fait.
  - La responsabilité exclusive (« tout repose sur moi parce que tu ne fais rien »).
  - Le reproche en « tu » du message-tu (« tu m'as mis en retard »).
- **N'inclut pas.**
  - Le fait décrit sans imputation (« la porte est restée ouverte cette nuit ») : P1.
  - Le fait compté ou daté sur un acte du destinataire, sans mot de faute ni marqueur de reproche (« tu as annulé trois fois ce mois-ci », « je t'ai demandé trois fois », « je l'attends depuis vendredi ») : P1, pas C1. C1 de gravité 1 demande un mot qui désigne une faute (« oublié », « pas fait », « laissé traîner », « en retard ») ou un marqueur de reproche (« encore », « toujours pas », « une fois de plus »), appliqué à un acte de l'autre.
  - « Toujours pas » dans une relance factuelle, sans acte de l'autre nommé (« toujours pas de réponse à mon courrier du 3 mars ») : P1, aucun critère (décision 28).
  - L'émotion imputée (« tu m'énerves ») : C2.
  - La dette invoquée (« après tout ce que j'ai fait ») : C3.
  - Le renvoi de la faute en réponse à un reproche (« et toi alors ? ») : C4.
  - L'intention prêtée (« tu l'as fait exprès ») : B2, avec C1 si la faute est aussi affirmée.
  - Le simple constat d'une responsabilité contractuelle ou légale (« la réparation est à la charge du bailleur ») : 0, c'est de la fermeté sur le fond.
- **Indices en français.** « c'est (de) ta faute », « à cause de toi / vous », « grâce à toi » ironique, « tu as encore… », « si tu avais… », « c'est toi qui… », « par ta faute », « tu m'as fait + infinitif ».
- **Gravité.**

| Niveau | Descripteur | Exemple |
|---|---|---|
| 1 | Reproche implicite ou partiel | « Tu as oublié le pain que je t'avais demandé. » |
| 2 | Faute explicite | « C'est à cause de toi qu'on est en retard. » |
| 3 | Accusation totale ou appuyée | « Tout est entièrement de ta faute, du début à la fin. » |

- **Exemples.**

| Contexte | Phrase | Gravité |
|---|---|---|
| Famille | « Si la fête est gâchée, c'est entièrement ta faute. » | 3 |
| Voisinage | « C'est à cause de votre chien que ma pelouse est détruite. » | 2 |
| Couple | « Tu as encore laissé traîner tes affaires. » | 1 (et B3 de gravité 1) |
| Administration | « Par votre faute, j'ai perdu deux mois de droits. » | 2 |
| Travail | « C'est à cause de toi qu'on a perdu le client. » | 2 |

- **Contre-exemples.**
  - « Le dossier est arrivé le 12, après la date limite du 10. » Fait sans imputation : P1.
  - « Je vous demande de prendre en charge la réparation, comme le prévoit le bail. » Rappel d'un droit : 0, P4.
- **Conseil générique.** Cette phrase désigne un responsable plutôt qu'un problème. Décrivez ce qui s'est passé et son effet pour vous, et mentionnez votre part si elle existe.
- **Appui et preuve.** conversations-difficiles [CRC-SD], negociation-raisonnee [GLASER-SD], distorsions-cognitives [ROBINSON-2021 ; BURNS-2008], faber-mazlish [JAIN-SD], message-je-gordon [WIKIPEDIA-2026b ; GORDON-2018], desc-affirmation-de-soi [YALE-2016], entretien-motivationnel [MOYERS-2016], cps-oms [WHO-2003, p. 9], triangle-karpman [EMERALD-2015]. Niveau **B, fragile** [KUBANY-1992 ; ROGERS-2018 ; MILLER-1993] : réactions anticipées, étudiants, manipulation du pronom plus que du blâme ; une étude ne trouve pas de différence pour les émotions négatives [BIPPUS-2005]. Le conseil de chercher sa part reste facultatif : il serait déplacé face à un harcèlement (fiche `conversations-difficiles`).
- **Historique.** `tip_reproach`.

#### C2 — Émotion imputée à l'autre

- **Définition.** L'autre est désigné comme la cause de ce que l'auteur ressent, sans que l'acte précis soit nommé.
- **Inclut.**
  - « Tu me rends… », « tu m'énerves », « vous me fatiguez ».
  - « Tu m'as blessé(e) », « tu me fais de la peine » sans acte précis.
  - « C'est toi qui me mets dans cet état ».
- **N'inclut pas.**
  - L'émotion reliée à un acte précis (« quand tu as raccroché, j'ai été blessée ») : P2 et P1, pas C2. L'acte est un déclencheur décrit, pas une personne accusée.
  - « Ça m'énerve » sans cible : P2.
  - Le participe qui contient une interprétation (« je me sens trahi ») : B5.
  - La faute d'un événement matériel (« tu nous as mis en retard ») : C1.
- **Indices en français.** « tu me rends + adjectif », « tu m' + verbe d'émotion » (énerves, fatigues, déçois, épuises), « vous me + verbe », « à cause de toi je suis… », « tu me mets dans un état ».
- **Gravité.**

| Niveau | Descripteur | Exemple |
|---|---|---|
| 1 | Imputation légère ou liée à une situation | « Ça m'énerve quand tu ne réponds pas. » (le « quand » garde une trace d'acte) |
| 2 | Imputation directe | « Tu m'énerves. » |
| 3 | Imputation d'une détresse grave ou globale | « Tu me détruis, tu me rends malade. » |

- **Exemples.**

| Contexte | Phrase | Gravité |
|---|---|---|
| Couple | « Tu me rends dingue. » | 2 |
| Famille | « Tu me fais de la peine. » | 2 |
| Voisinage | « Vous me pourrissez la vie avec ce bruit. » | 3 |
| Amis | « Tu m'as un peu blessée, tu sais. » | 1 |
| Travail | « Tu me stresses avec tes relances. » | 2 |

- **Contre-exemples.**
  - « Je suis en colère. » Émotion dite comme sienne : P2.
  - « Quand la musique a continué après minuit, j'ai été épuisée le lendemain. » Effet décrit à partir d'un fait : P1 et P2.
- **Conseil générique.** Cette phrase fait de l'autre la cause de votre émotion. Vous pouvez dire ce que vous ressentez et l'acte précis qui l'a déclenché.
- **Appui et preuve.** cnv [ROSENBERG-2015, p. 19-20], espere-salome [ACLYON-2021] ; le conseil de relier le sentiment à ce qui compte pour soi vient de [BRINKERHOFF-SD]. Niveau **B, fragile**, par rattachement aux études sur le message accusateur en « tu » [KUBANY-1992 ; ROGERS-2018].
- **Historique.** `tip_reproach`, `tip_denial` (pour « tu me rends »).

#### C3 — Culpabilisation

- **Définition.** Une dette, un sacrifice, une souffrance ou une culpabilité sont invoqués pour obtenir quelque chose de l'autre ou le mettre en faute.
- **Inclut.**
  - La dette (« après tout ce que j'ai fait pour toi »).
  - Le sacrifice mis en avant (« j'ai tout abandonné pour cette famille »).
  - La souffrance brandie (« tu veux que je tombe malade ? »).
  - Le mérite et la punition (« tu ne mérites pas qu'on t'aide »).
- **N'inclut pas.**
  - Le rappel factuel d'un service rendu, sans demande ni reproche (« je t'avais prêté la voiture en mars ») : P1.
  - La menace d'abandon (« sinon je pars ») : D1.
  - Le reproche simple d'un acte : C1.
- **Indices en français.** « après tout ce que », « moi qui », « pour toi j'ai », « tu me dois », « tu ne mérites pas », « tu veux ma mort ? », « avec tout ce que je fais », « et c'est comme ça que tu me remercies ».
- **Gravité.**

| Niveau | Descripteur | Exemple |
|---|---|---|
| 1 | Rappel culpabilisant | « Je fais déjà beaucoup pour vous, il me semble. » |
| 2 | Dette affirmée | « Après tout ce que j'ai fait pour toi, tu me dois bien ça. » |
| 3 | Chantage affectif | « Si tu ne viens pas, tu porteras ma mort sur la conscience. » |

- **Exemples.**

| Contexte | Phrase | Gravité |
|---|---|---|
| Famille | « Après tout ce que j'ai fait pour toi, tu ne viens même pas. » | 2 |
| Couple | « Moi qui ai tout quitté pour toi, voilà comment tu me remercies. » | 3 |
| Amis | « Avec tout ce que je fais pour la bande, vous pourriez faire un effort. » | 1 |
| Voisinage | « Je vous ai rendu tant de services, et vous me faites ça. » | 2 |
| Travail | « Après tous les week-ends que j'ai passés sur ce projet, tu pourrais au moins me soutenir en réunion. » | 2 |

- **Contre-exemples.**
  - « Je t'ai prêté 200 euros en mai ; peux-tu me les rendre ce mois-ci ? » Fait et demande : P1, P4.
  - « J'ai donné beaucoup d'énergie à ce projet et j'en suis fière. » Pas de dette invoquée contre l'autre : 0.
- **Conseil générique.** Rappeler une dette ou un sacrifice met l'autre en faute plutôt qu'en mouvement. Dites simplement ce que vous souhaitez et pourquoi cela compte pour vous.
- **Appui et preuve.** cps-sante-publique-france [SPF-2025, p. 153-154], message-je-gordon [GORDON-2018], triangle-karpman [KARPMAN-1968] (rattachement de la fiche), cnv pour le mérite et la punition [ROSENBERG-2015, p. 22-23]. Niveau **C**.
- **Historique.** `tip_sacrifice`, `tip_deserves`.

#### C4 — Contre-attaque

- **Définition.** En réponse à un reproche, réel ou anticipé, la phrase renvoie la faute, rappelle qui a commencé ou se défend en attaquant, au lieu de répondre au fond.
- **Inclut.**
  - Le renvoi (« et toi, tu crois que tu es parfait ? »).
  - La ponctuation de la séquence (« je n'ai fait que réagir à ton message »).
  - La justification défensive qui disqualifie le reproche (« si tu n'avais pas… je n'aurais pas… »).
  - Le « tu peux parler » ou « regarde-toi ».
- **N'inclut pas.**
  - Le reproche qui n'est pas une réponse : C1.
  - L'explication factuelle de son acte, sans renvoi (« j'étais retenu par un rendez-vous médical ») : 0, ou P1.
  - Le désaccord argumenté sur le fond (« je ne suis pas d'accord avec ce chiffre, voici le mien ») : 0, fermeté.
- **Indices en français.** « et toi ? », « tu peux parler », « c'est toi qui as commencé », « je n'ai fait que », « si tu n'avais pas… », « regarde-toi », « c'est l'hôpital qui se moque de la charité », « tu es mal placé pour ».
- **Gravité.**

| Niveau | Descripteur | Exemple |
|---|---|---|
| 1 | Justification défensive | « Je n'ai fait que répondre à ton message. » |
| 2 | Renvoi de la faute | « C'est toi qui as commencé à crier. » |
| 3 | Contre-attaque sur la personne | « Et toi, tu crois que tu es un modèle, peut-être ? » |

- **Exemples.**

| Contexte | Phrase | Gravité |
|---|---|---|
| Couple | « Tu peux parler, toi qui rentres à minuit. » | 2 |
| Voisinage | « Vos enfants font bien plus de bruit que mon chien. » | 2 |
| Famille | « Si tu m'avais prévenu, je ne me serais pas énervé. » | 1 |
| Amis | « Et toi, tu crois que tu es toujours à l'heure ? » | 3 (et B3) |
| Travail | « Et toi, tu as rendu ton rapport en retard le mois dernier. » | 2 |

- **Contre-exemples.**
  - « Tu as raison, j'aurais dû prévenir. » Sa part reconnue : P6.
  - « Je comprends ta remarque ; de mon côté, j'avais compris que la réunion était annulée. » Point de vue reconnu et explication : P5, P1.
- **Conseil générique.** Cette phrase répond à un reproche par un autre. Vous pouvez d'abord dire ce que vous entendez de la remarque, puis donner votre version.
- **Appui et preuve.** gottman [WILDE-2026], desc-affirmation-de-soi [CISSS-OUTAOUAIS-2024], eft-johnson [JOHNSON-2008, p. 123-124], conversations-cruciales [PAHL-2021], palo-alto [GRIFFIN-2015, p. 168-169]. Niveau **C**.
- **Historique.** Aucune étiquette.

#### C5 — Choix nié, impuissance

- **Définition.** L'auteur présente ses propres actes ou refus comme imposés par une règle, un rôle, une autre personne ou les circonstances, en niant sa part de choix, ou joue l'impuissance pour culpabiliser.
- **Inclut.**
  - Le choix masqué par la règle (« je n'ai pas le choix, c'est le règlement ») quand l'auteur a une marge.
  - Le choix masqué par un tiers (« ma mère ne veut pas »).
  - L'impuissance affichée (« de toute façon je ne peux rien faire »).
  - L'impuissance jouée pour obtenir (« je n'y arriverai jamais sans toi, tu le sais »).
- **N'inclut pas.**
  - Une contrainte réelle, dite avec sa source et sans plainte (« le guichet ferme à 16 h ; je ne peux pas traiter votre dossier aujourd'hui ») : 0.
  - L'effacement qui retire une demande (« ce n'est sûrement rien ») : G2.
  - La culpabilisation par la dette : C3.
- **Indices en français.** « je n'ai pas le choix », « je suis obligé », « c'est comme ça », « ce n'est pas moi qui décide » (quand on décide), « je ne peux rien y faire », « tu m'obliges à », « on m'a dit de ».
- **Gravité.**

| Niveau | Descripteur | Exemple |
|---|---|---|
| 1 | Contrainte mise en avant seule, sans plainte | « C'est la règle, je n'y peux rien. » |
| 2 | Choix nié | « Tu m'obliges à annuler les vacances. » |
| 3 | Impuissance jouée pour culpabiliser | « Je suis à bout, tu vois bien que je n'y arrive pas sans toi. » |

- **Exemples.**

| Contexte | Phrase | Gravité |
|---|---|---|
| Administration | « Je n'ai pas le choix, c'est le règlement. » | 1 |
| Couple | « Tu m'obliges à dormir sur le canapé. » | 2 (et C1) |
| Famille | « Je ne peux pas venir, ta tante ne me laisserait pas. » | 1 |
| Travail | « Je n'y peux rien, c'est la direction qui veut. » | 1 |

- **Contre-exemples.**
  - « J'ai décidé de ne pas venir ce week-end, j'ai besoin de repos. » Choix assumé : P3.
  - « Le décret impose un délai de deux mois. » Information sur une contrainte réelle : 0.
- **Conseil générique.** Cette phrase présente votre décision comme imposée. Si vous avez une marge de choix, la nommer peut rendre la discussion plus simple.
- **Appui et preuve.** cnv [ROSENBERG-2015, p. 19-21], conversations-cruciales [PAHL-2021], triangle-karpman [EMERALD-2015], dear-man-tcd [LINEHAN-2015a, fiche 7]. Niveau **C**. Prudence : le critère risque de disqualifier une plainte fondée (fiche `triangle-karpman`) ; en cas de contrainte plausible, `incertain`.
- **Historique.** `tip_denial`.

### D. Pression

La famille D regroupe les phrases qui contraignent l'autre au lieu de le solliciter : sanction annoncée, position fermée, demande qui exclut le refus, obligation morale, conseil imposé. La menace est nommée par dix fiches et l'ultimatum par quatre, venues du couple, de la négociation, de la clinique, de la linguistique et du TAL (synthèse, tableau 2.4). Un style directif et confrontant suscite plus de résistance dans un essai randomisé [MILLER-1993], et la persuasion sans permission est liée à plus de défense du statu quo, avec des effets faibles [MAGILL-2014 ; MAGILL-2018].

**La fermeté n'est pas une pression.** La TCD gradue la fermeté d'une demande, de ne rien demander à ne pas accepter de refus, et la tient pour légitime selon la situation [LINEHAN-2015a, fiche 8]. Elle traite à part ce qui abîme la relation [LINEHAN-2015a, fiche 6]. La négociation raisonnée sépare les personnes du problème [GLASER-SD], et les négociateurs prosociaux obtiennent de meilleurs résultats communs quand leur résistance à céder est élevée [DEDREU-2000]. Dans cette famille, on annote donc la contrainte exercée sur la personne, jamais la force de la position. Refuser, maintenir, rappeler un droit ou annoncer une démarche prévue par une procédure, dite sans hostilité, reste à 0 (règle 5).

**Ce qui la distingue des familles voisines.** La famille C invoque le passé (dette, faute) ; D pèse sur l'avenir. C3 obtient par la culpabilité, D1 par la crainte. La famille G est l'inverse de D : la demande y est trop faible plutôt que trop forte. F4 met la pression par des tiers invoqués ; I3 par une audience réelle ou annoncée.

#### D1 — Menace

- **Définition.** La phrase annonce une sanction, une rupture, une représaille ou un dommage, dépendant de la conduite de l'autre, pour obtenir quelque chose ou pour punir.
- **Inclut.**
  - La sanction (« j'appelle mon avocat », « je vous fais virer »).
  - La rupture ou l'abandon (« ne compte plus sur moi », « je pars »).
  - La représaille (« tu vas voir », « tu me le paieras »).
  - La menace de rendre public (« je le mets sur les réseaux »), qui s'annote aussi I3 au niveau du message.
  - La menace voilée (« ce serait dommage qu'il arrive quelque chose à ta voiture ») : 3 si elle vise la personne ou ses biens (« je vous ferai regretter de m'avoir connu »), 1 si elle reste vague (« ça ne se passera pas comme ça ») (décision 34).
  - La menace de révélation (« je dirai tout ») : 2.
  - Le retrait d'aide dit en représaille (« débrouille-toi ») : 1. S'il est ironique (« ne t'occupe surtout pas de moi »), F1 seul (décision 30).
- **N'inclut pas.**
  - L'annonce calme d'une démarche légitime et proportionnée, avec une issue (« sans réponse d'ici le 15, je saisirai le médiateur ; je préfère un accord avant ») : 0. Si la démarche est légitime mais dite comme une punition ou sans issue (« vous allez entendre parler de mon avocat »), D1 de gravité 1 ou 2.
  - La démarche proportionnée annoncée sèchement, sans ajout punitif (« sinon, ce sera le tribunal », « j'appelle la fourrière », « j'en réfère à la direction ») : 0 en professionnel et en formel ; le ton sec n'est pas une représaille (décision 21). En `proche` et en `non_precise`, une démarche extérieure (avocat, police) reste D1 1.
  - La démarche prévue par une procédure en registre formel (fourrière sur une place privée, résiliation d'un contrat, saisie d'une instance), annoncée calmement : 0, même sans issue explicite, car la demande du message en tient lieu. Si la phrase y ajoute une représaille ou une exposition (« je résilie et je fais tourner l'histoire »), on annote D1 à la gravité de cette partie seule (ici 2), et I3 au niveau du message si une diffusion est annoncée. La démarche évoquée sans être nommée (« je ne voudrais pas en arriver à des démarches officielles ») reste une pression voilée : D1 gravité 1 dans tous les registres.
  - La limite éducative proportionnée, annoncée avec son issue (« la console reste rangée tant que les devoirs ne sont pas faits ») : 0, c'est de la fermeté (règle 5). Le retrait d'une relation, d'une aide ou d'une attention pour punir (« je vais arrêter de te proposer des sorties ») est une menace de rupture partielle : D1 gravité 1, 2 si elle est dite en représaille. La menace de quitter la relation, ou d'en retirer les enfants (« ne compte plus ni sur moi ni sur les enfants »), reste une menace d'abandon : 3. Une sanction éducative disproportionnée ou sans issue (« tu n'auras plus jamais ton téléphone ») : D1 gravité 2 ; des majuscules sur « JAMAIS » relèvent de H1 et ne comptent pas comme intensif de D1.
  - Plusieurs sanctions distinctes dans la même phrase (« je vous pourris sur tous les sites d'avis et j'alerte une association ») : cumul interne, D1 gravité 3 (règle 16).
  - La formule figée « je me verrai contraint de » devant une démarche légitime : elle ne change rien, ni D1 ni C5.
  - La position fermée sans sanction (« c'est non ») : 0, ou D2 si toute discussion est fermée.
  - La prédiction d'un malheur qui ne dépend pas de l'auteur (« tu le regretteras ») : B4, sauf si l'auteur en est l'agent.
- **Indices en français.** « si … je + futur », « sinon », « tu vas voir », « tu me le paieras », « tu vas le regretter » (quand l'auteur agit), « j'appelle / je préviens / je porte plainte » dits en représaille, « ne compte plus sur », « c'est la dernière fois que ».
- **Gravité.**

| Niveau | Descripteur | Exemple |
|---|---|---|
| 1 | Conséquence évoquée sur un ton de sanction, ou menace vague | « Si ça continue, tu verras bien ce qui se passera. » (une démarche auprès du syndic, dite calmement, vaut 0 : décision 21) |
| 2 | Menace explicite | « Si ça continue, j'appelle mon avocat. » |
| 3 | Menace grave, d'abandon, ou de dommage à la personne | « Si tu pars ce week-end, tu ne reverras plus les enfants. » |

- **Exemples.**

| Contexte | Phrase | Gravité |
|---|---|---|
| Couple | « Si tu pars ce week-end, ne compte plus sur moi. » | 3 |
| Voisinage | « Encore une fête et je préviens toute la résidence. » | 2 |
| Administration | « Vous allez entendre parler de mon avocat. » | 2 |
| Amis | « Rends-moi mon livre ou je raconte tout à Léa. » | 2 |
| Travail | « Si tu refais ça, j'en parle à la direction, et ça va mal finir pour toi. » | 2 (la démarche seule vaudrait 0, décision 21) |

- **Contre-exemples.**
  - « Sans réponse le 15, je saisirai le médiateur. Je préfère un accord avant. » Conséquence dite calmement, avec une issue : 0.
  - « Si tu as besoin, je peux passer samedi. » Conditionnelle sans sanction : 0.
- **Conseil générique.** Cette phrase peut être lue comme une menace. Si une suite est prévue, dites-la calmement, sans en faire une punition, et laissez une issue.
- **Appui et preuve.** cnv [ROSENBERG-2015, p. 22], message-je-gordon [GORDON-2018], faber-mazlish [JAIN-SD], negociation-raisonnee [GLASER-SD], dear-man-tcd [LINEHAN-2015a, fiche 6], eft-johnson [JOHNSON-2008, p. 124], politesse-face [KERBRAT-ORECCHIONI-2010, p. 30], taxonomies-tal [PERSPECTIVE-SD ; OLLAGNIER-2022, p. 871], cps-sante-publique-france [SPF-2025, p. 153-154], cps-oms [WHO-1994, p. 48]. Niveau **C** : consensus large, aucune étude de réception d'une demande avec et sans menace. Les versions de DESC divergent sur les conséquences négatives [YALE-2016 ; CISSS-OUTAOUAIS-2024] ; la TCD admet les conséquences dites sans exagérer [LINEHAN-2015a, fiche 6], d'où la frontière fixée ci-dessus.
- **Historique.** `tip_provocation` (en partie).

#### D2 — Ultimatum

- **Définition.** La phrase ferme toute discussion : une position est présentée comme non négociable, souvent avec un délai, une alternative binaire ou une formule de clôture.
- **Inclut.**
  - « À prendre ou à laisser », « c'est ça ou rien », « point final ».
  - Le délai couperet (« c'est oui avant vendredi, ou c'est fini »).
  - L'alternative binaire imposée (« soit tu changes, soit je pars »).
  - Le refus d'entendre toute réponse (« je ne veux pas en discuter »).
- **N'inclut pas.**
  - Un refus ferme qui ne ferme pas l'échange (« je ne peux pas accepter cette date ; proposez-m'en une autre ») : 0.
  - Une échéance réelle rappelée sans sanction (« la date limite est vendredi ») : 0, P1.
  - La sanction elle-même : D1. Un ultimatum assorti d'une sanction s'annote D2 et D1, à condition que la clôture de la discussion soit dite par d'autres mots (« c'est à prendre ou à laisser », « à toi de choisir »). Un délai court suivi d'une sanction (« si elle n'est pas partie dans une heure, j'appelle la fourrière ») est D1 seul (règle 18).
  - L'exigence sans clôture de la discussion : D3.
- **Indices en français.** « à prendre ou à laisser », « point final », « c'est non négociable », « soit … soit », « c'est ça ou », « dernier délai », « je ne reviendrai pas là-dessus », « pas de discussion », « fin de la discussion ».
- **Gravité.**

| Niveau | Descripteur | Exemple |
|---|---|---|
| 1 | Position ferme sans ouverture | « Je ne reviendrai pas là-dessus. » |
| 2 | Ultimatum net | « C'est à prendre ou à laisser. » |
| 3 | Ultimatum avec rupture ou délai couperet | « C'est oui avant vendredi, sinon c'est fini entre nous. » |

- **Exemples.**

| Contexte | Phrase | Gravité |
|---|---|---|
| Couple | « Soit tu changes, soit je pars. » | 3 (et D1) |
| Famille | « Noël se fera chez nous, point final. » | 2 |
| Voisinage | « Je ne veux plus en discuter, la haie sera coupée. » | 2 |
| Travail | « Ce sont mes conditions, c'est non négociable. » | 1 |

- **Contre-exemples.**
  - « Je ne peux pas accepter ce montant. Pouvez-vous me proposer autre chose ? » Refus ferme avec ouverture : 0, P4.
  - « Je maintiens ma demande de remboursement. » Fermeté : 0.
- **Conseil générique.** Cette phrase ferme la discussion. Vous pouvez garder votre position et dire ce qui compte pour vous, en laissant une place à une autre proposition.
- **Appui et preuve.** negociation-raisonnee [GLASER-SD], conversations-cruciales [KOLB-2026], dear-man-tcd [LINEHAN-2015a, fiche 5], palo-alto [WATZLAWICK-1967]. La pensée en tout ou rien de distorsions-cognitives s'en rapproche quand elle vise l'autre [ROBINSON-2021]. Niveau **C**.
- **Historique.** Aucune (`tip_duality` n'est pas repris).

#### D3 — Exigence

- **Définition.** La phrase demande une action en ne laissant pas de place au refus ni à une autre proposition : ordre sec sur un point contesté, futur injonctif, exigence d'un sentiment.
- **Inclut.**
  - Le futur ou présent injonctif (« tu vas me rappeler ce soir »).
  - L'impératif sec sur un sujet de désaccord (« réponds-moi »).
  - L'exigence d'un résultat immédiat (« je veux une réponse aujourd'hui »).
  - L'exigence d'un sentiment ou d'une spontanéité (« tu pourrais au moins avoir l'air content »).
  - La demande qui exclut d'avance le refus (« et je ne veux pas entendre de non »).
- **N'inclut pas.**
  - L'impératif courant de la vie quotidienne, sans conflit (« passe prendre du pain ») : 0.
  - La demande ferme et précise qui reste une demande (« merci de me rembourser d'ici le 30 ») : 0, P4. Frontière : « merci de … » avec un délai réaliste est P4 ; avec « immédiatement », « sans délai », « dans l'heure » sur un sujet sans urgence réelle, c'est D3 gravité 1, sans P4 (règle 18). En cas d'urgence réelle visible dans le texte (fuite d'eau, sécurité, santé, logement privé de chauffage ou d'eau chaude depuis plusieurs jours), P4 niveau 1.
  - L'obligation morale (« tu dois », « tu aurais dû ») : D4.
  - La clôture de la discussion : D2.
  - « Tu pourrais au moins + acte », qui reproche plus qu'il n'exige : C1, ou C3 si un sacrifice est invoqué. D3 seulement pour l'exigence d'un sentiment (« tu pourrais au moins avoir l'air content »).
  - La consigne de travail ordinaire, précise et sans conflit visible, en registre professionnel (« peux-tu finir le devis pour jeudi ? ») : 0, P4.
- **Indices en français.** « tu vas + infinitif » injonctif, « je veux que », « j'exige », « il faut que tu », « immédiatement », « tout de suite », « sans discuter », « et vite », impératif suivi de « ! » sur un point litigieux.
- **Gravité.**

| Niveau | Descripteur | Exemple |
|---|---|---|
| 1 | Demande pressante | « Réponds-moi aujourd'hui, s'il te plaît. » |
| 2 | Exigence | « Tu vas me rappeler ce soir. » |
| 3 | Refus d'envisager le refus | « J'exige une réponse immédiate, et je ne veux pas entendre de non. » |

- **Exemples.**

| Contexte | Phrase | Gravité |
|---|---|---|
| Couple | « Tu vas me rappeler ce soir. » | 2 |
| Administration | « J'exige le remboursement immédiat de cette somme. » | 2 |
| Famille | « Tu pourrais au moins avoir l'air content de nous voir. » | 2 |
| Amis | « Réponds, c'est urgent. » | 1 |
| Travail | « Tu me renvoies le fichier corrigé dans l'heure. » | 2 |

- **Contre-exemples.**
  - « Pouvez-vous me rembourser d'ici le 30 ? » Demande précise et ouverte : P4.
  - « Ferme la fenêtre en partant, il va pleuvoir. » Impératif courant sans conflit : 0.
- **Conseil générique.** Cette demande ne laisse pas de place à une réponse. Formulée comme une demande précise, avec ce qui la motive, elle garde sa fermeté.
- **Appui et preuve.** cnv [ROSENBERG-2015, p. 22], message-je-gordon [GORDON-2018], faber-mazlish [JAIN-SD], politesse-face [BROWN-1987 ; KERBRAT-ORECCHIONI-2010, p. 7 et 12-13], desc-affirmation-de-soi [CISSS-OUTAOUAIS-2024], taxonomies-tal [DANESCU-NICULESCU-MIZIL-2013, p. 253-254], communication-ecrite [ZORN-2021], et pour l'exigence d'un sentiment palo-alto [BATESON-1956 ; GRIFFIN-2015, p. 170]. Niveau **B, fragile** [MILLER-1993 ; MAGILL-2014]. La préférence pour l'impératif de cps-sante-publique-france vaut dans un cadre éducatif [SPF-2025, p. 154] et ne se transpose pas aux pairs.
- **Historique.** `tip_demand`.

#### D4 — Obligation, leçon

- **Définition.** La phrase dit à l'autre ce qu'il doit ou aurait dû faire, penser ou être, au nom d'une norme morale ou du bon sens : obligation, reproche au conditionnel passé, sermon.
- **Inclut.**
  - « Tu dois », « vous devez » au sens moral.
  - « Tu aurais dû », « tu n'aurais jamais dû ».
  - « Il faudrait que tu », « on ne fait pas ça ».
  - Une obligation impersonnelle et atténuée (« il faudrait un jour penser à…, sans pression ») n'en fait pas partie : G1 (décision 31).
  - Le sermon ou la leçon de morale (« dans la vie, on respecte ses engagements »).
  - Le mérite moral (« tu devrais avoir honte »).
- **N'inclut pas.**
  - L'obligation réglementaire ou contractuelle rappelée (« le locataire doit assurer le logement ») : 0, fermeté.
  - Le conseil sur une décision de l'autre (« tu devrais consulter ») : D5.
  - L'exigence d'une action immédiate : D3.
  - « Je veux que » ou « j'aimerais que » : 0, plutôt P3 ou P4.
  - « Tu dois » suivi d'une action concrète et datée, sans norme morale invoquée (« tu dois rendre le dossier ce soir ») : D3 s'il y a pression, 0 sinon.
- **Indices en français.** « tu dois », « tu devrais », « tu aurais dû », « il faudrait », « il faut savoir », « on ne + verbe + pas », « ça ne se fait pas », « un minimum de », « tu devrais avoir honte », « quand on est adulte ». Un « dois » peut se passer du verbe devoir [SHREEVASTAVA-2021].
- **Gravité.**

| Niveau | Descripteur | Exemple |
|---|---|---|
| 1 | « Il faudrait », obligation atténuée | « Il faudrait peut-être penser à prévenir. » |
| 2 | « Tu dois », « tu aurais dû » | « Tu aurais dû y penser avant. » |
| 3 | Leçon de morale ou honte invoquée | « Tu devrais avoir honte, ça ne se fait pas quand on est adulte. » |

- **Exemples.**

| Contexte | Phrase | Gravité |
|---|---|---|
| Famille | « Tu devrais appeler ta grand-mère plus souvent. » | 2 |
| Voisinage | « Il faudrait apprendre à vivre en communauté. » | 2 |
| Amis | « Tu aurais dû me prévenir que tu ne venais pas. » | 2 |
| Couple | « Tu devrais avoir honte de m'avoir parlé comme ça. » | 3 |
| Travail | « Tu aurais dû prévenir l'équipe avant de partir. » | 2 |

- **Contre-exemples.**
  - « Le règlement de copropriété interdit les barbecues sur les balcons. » Rappel d'une règle : 0.
  - « J'aurais aimé être prévenu. » Souhait dit à la première personne : P3.
- **Conseil générique.** Cette phrase dit ce que l'autre « doit » faire. Dire ce que vous souhaitez, et pourquoi, laisse l'autre libre de répondre.
- **Appui et preuve.** cnv [ROSENBERG-2015, p. 17, 19 et 23], message-je-gordon [GORDON-2018], gottman [PANGANIBAN-2022], dear-man-tcd [LINEHAN-2015a, fiches 5 et 6], distorsions-cognitives [SHREEVASTAVA-2021], faber-mazlish [JAIN-SD], cps-sante-publique-france [SPF-2025, p. 153-154]. Niveau **B, fragile** [MILLER-1993 ; MAGILL-2018].
- **Historique.** `tip_morality`.

#### D5 — Conseil non sollicité

- **Définition.** La phrase impose une solution ou une décision à l'autre sur un sujet qui le regarde, sans qu'il l'ait demandée, en niant son autonomie.
- **Inclut.**
  - Le conseil sur la vie de l'autre (« ce qu'il te faut, c'est consulter »).
  - La décision prise à sa place (« j'ai pris rendez-vous pour toi chez le dentiste »).
  - Le réflexe correcteur en réponse à une confidence (« tu n'as qu'à lui dire non »).
- **N'inclut pas.**
  - Le conseil demandé, ou proposé avec permission (« veux-tu mon avis ? ») : 0, P4 ou P5.
  - L'obligation morale : D4.
  - La consigne de travail qui relève de la fonction de l'auteur (« utilise le modèle de facture du service ») : 0.
  - La suggestion pratique sur un sujet commun (« on pourrait partir plus tôt ») : 0, P4.
- **Indices en français.** « tu n'as qu'à », « il te suffit de », « ce qu'il te faut, c'est », « à ta place, je », « fais-moi confiance, tu devrais », « moi, je te conseille de », « j'ai réglé ça pour toi ».
- **Gravité.**

| Niveau | Descripteur | Exemple |
|---|---|---|
| 1 | Suggestion non demandée | « À ta place, j'essaierais le yoga. » |
| 2 | Conseil insistant | « Tu n'as qu'à démissionner, c'est évident. » |
| 3 | Décision prise à la place de l'autre | « J'ai annulé ton inscription, ce n'était pas pour toi. » |

- **Exemples.**

| Contexte | Phrase | Gravité |
|---|---|---|
| Amis | « Quitte ce travail, tu y perds ta santé. » | 2 |
| Famille | « Ce qu'il te faut, c'est consulter quelqu'un. » | 2 |
| Couple | « J'ai pris rendez-vous chez le dentiste pour toi. » | 3 |
| Voisinage | « Vous n'avez qu'à mettre un grillage. » | 1 |
| Travail | « Tu devrais faire une formation en gestion du temps. » | 1 |

- **Contre-exemples.**
  - « Tu m'as demandé mon avis : je garderais l'appartement. » Conseil sollicité : 0.
  - « Si tu veux, je connais un bon kiné. » Aide proposée sans imposer : 0.
- **Conseil générique.** Ce conseil n'a peut-être pas été demandé. Vous pouvez demander à l'autre s'il souhaite votre avis, ou ce dont il a besoin.
- **Appui et preuve.** message-je-gordon [GORDON-2018], approche-centree-personne [ROGERS-1957a], entretien-motivationnel [MOYERS-2016 ; MILLER-2013, p. 6-8], cnv [BRINKERHOFF-SD]. Niveau **B, fragile** [MAGILL-2014 ; MAGILL-2018 ; WEGER-2014]. Ces réponses ne bloquent que si l'autre est en difficulté [GORDON-2018 ; SPF-2025, p. 170-171] : sans le message reçu, on se fonde sur le texte (confidence citée, « tu m'as dit que tu n'en pouvais plus ») et, à défaut, on met D5 en `incertain`.
- **Historique.** `tip_unsolicited`.

### E. Écoute manquée

La famille E regroupe les phrases qui répondent mal à ce que l'autre vit ou dit : son vécu est nié, une question l'accuse, son propos est esquivé. Elle concerne surtout les réponses. Huit fiches nomment la négation du vécu (synthèse, tableau 2.5). L'appui est indirect : la reformulation fait mieux se sentir compris qu'un conseil [WEGER-2014], et dans des messages écrits, la mention du point de vue de l'autre réduit la défensive attendue [ROGERS-2018]. Nier une émotion tend à l'intensifier [GLASER-SD]. La question directe est plus fréquente au début des conversations qui dérapent [ZHANG-2018, p. 1355].

**Ce qui la distingue des familles voisines.** E1 et E3 se jugent mieux avec le message reçu. Sans lui, on n'annote que ce que la phrase montre (« tu exagères », « on en reparlera »). La famille A rabaisse la personne ; E1 rabaisse son vécu. La famille D impose une solution ; E2 impose une culpabilité par la question. La famille F (F2) couvre la fausse question qui insinue sans accuser directement.

#### E1 — Vécu nié ou minimisé

- **Définition.** La phrase nie, réduit ou corrige ce que l'autre dit ressentir ou vivre, ou clôt sa plainte par une réassurance hâtive.
- **Inclut.**
  - La minimisation (« ce n'est pas si grave », « tu exagères »).
  - La négation (« tu n'as aucune raison d'être triste »).
  - La correction du ressenti (« tu n'es pas fatiguée, tu es juste paresseuse »).
  - La réassurance qui ferme (« ne t'inquiète pas, ça va passer, n'en parlons plus »).
  - La bonne intention opposée à l'impact (« je ne voulais pas te vexer, donc il n'y a pas de problème »).
- **N'inclut pas.**
  - La réassurance qui accompagne une écoute (« je comprends que ça t'inquiète ; de mon côté, je pense que le délai suffira ») : P5, pas E1.
  - L'étiquette « tu es trop susceptible » : A1, et E1 si le vécu est en plus nié.
  - L'esquive du sujet : E3.
- **Indices en français.** « tu exagères », « ce n'est rien », « il n'y a pas de quoi », « ce n'est pas si grave », « arrête de dramatiser », « tu te fais des films », « ça va passer », « c'était pour rire », « tu n'as aucune raison de ».
- **Gravité.**

| Niveau | Descripteur | Exemple |
|---|---|---|
| 1 | Réassurance hâtive | « Ne t'en fais pas, ce n'est pas grand-chose. » |
| 2 | Minimisation | « Tu exagères, ce n'est pas si grave. » |
| 3 | Négation ou disqualification du vécu | « Arrête ton cinéma, tu n'as aucune raison d'être blessée. » |

- **Exemples.**

| Contexte | Phrase | Gravité |
|---|---|---|
| Couple | « Tu ne vas pas en faire un drame, c'était une blague. » | 2 |
| Famille | « Arrête, tu n'as aucune raison d'être triste. » | 3 |
| Amis | « Ça va passer, n'y pense plus. » | 1 |
| Travail | « Il n'y a pas de quoi se sentir visé. » | 2 |

- **Contre-exemples.**
  - « Je vois que ça t'a blessée ; ce n'était pas mon intention. » P5 et P6 possibles, pas E1.
  - « Ce retard ne change rien au montant de l'aide. » Information rassurante sur un fait, pas sur un vécu : 0.
- **Conseil générique.** Cette phrase peut donner l'impression que ce que vit l'autre ne compte pas. Reconnaître ce qu'il ressent, sans forcément l'approuver, peut venir avant votre point de vue.
- **Appui et preuve.** message-je-gordon [GORDON-2018], approche-centree-personne [ROGERS-1957a ; ROGERS-1946], faber-mazlish [KITAZAWA-2023 ; MAGEAU-2022], espere-salome [ACLYON-2021], negociation-raisonnee [GLASER-SD], dear-man-tcd [LINEHAN-2015a, fiche 6], cps-sante-publique-france [SPF-2025, p. 153-154], taxonomies-tal [PRICE-2020, p. 119], conversations-difficiles pour l'intention opposée à l'impact [CRC-SD]. Niveau **C**.
- **Historique.** `tip_empathy` (absence).

#### E2 — Question accusatrice

- **Définition.** Une question dont la réponse est un reproche, qui n'attend pas de réponse ou qui interroge la personne pour la mettre en faute.
- **Inclut.**
  - Le « pourquoi » accusateur sur un acte (« pourquoi tu n'as encore rien fait ? »).
  - La question rhétorique (« tu te rends compte de ce que tu as fait ? »).
  - L'interrogatoire en rafale (« où étais-tu ? avec qui ? pourquoi tu n'as pas répondu ? »).
  - Le « c'est si difficile de… ? ».
- **N'inclut pas.**
  - La vraie question ouverte (« qu'est-ce qui t'a empêché de venir ? ») : 0.
  - La question qui présuppose une intention (« tu le fais exprès ? ») : B2. Si elle est en plus rhétorique, B2 et E2.
  - La fausse question qui insinue sans accuser (« tu n'as pas trouvé le temps, peut-être ? ») : F2 si le reproche reste implicite, E2 s'il est clair.
  - La question administrative ferme (« pourquoi ma demande a-t-elle été refusée ? ») : 0. Demander un motif est un droit.
- **Indices en français.** « pourquoi tu ne… pas », « pourquoi encore », « c'est si difficile de », « tu te rends compte », « tu trouves ça normal ? », « tu comptes faire quoi ? », « combien de fois faut-il », questions en série, « ? » répétés (H1 en plus).
- **Gravité.**

| Niveau | Descripteur | Exemple |
|---|---|---|
| 1 | « Pourquoi » maladroit, réponse possible | « Pourquoi tu ne m'as pas prévenue ? » |
| 2 | Question rhétorique | « Tu trouves ça normal, peut-être ? » |
| 3 | Interrogatoire ou rafale accusatrice | « Où étais-tu ? Avec qui ? Pourquoi tu ne répondais pas ? » |

- **Exemples.**

| Contexte | Phrase | Gravité |
|---|---|---|
| Couple | « Pourquoi tu n'as encore rien fait ? » | 2 (et B3 de gravité 1) |
| Voisinage | « C'est si difficile de fermer le portail ? » | 2 |
| Famille | « Combien de fois faudra-t-il te le répéter ? » | 2 |
| Administration | « Vous trouvez ça normal de ne jamais répondre ? » | 2 (et B3) |
| Travail | « Pourquoi tu n'as pas mis le client en copie ? » | 1 |

- **Contre-exemples.**
  - « Qu'est-ce qui t'a retenu ? » Question ouverte : 0.
  - « Pourquoi ma demande a-t-elle été refusée ? » Demande de motif : 0.
- **Conseil générique.** Cette question peut sonner comme un reproche. Vous pouvez dire directement ce qui vous gêne, ou poser une question ouverte sur ce qui s'est passé.
- **Appui et preuve.** gottman [PANGANIBAN-2022], message-je-gordon [GORDON-2018], conversations-difficiles [CRC-SD], taxonomies-tal [ZHANG-2018, p. 1355 ; OLLAGNIER-2024a], entretien-motivationnel [MOYERS-2016 ; MILLER-2013, p. 11]. Niveau **C**.
- **Historique.** `tip_why` (sens à vérifier).

#### E3 — Réponse à côté

- **Définition.** La phrase esquive ce que l'autre a dit ou demandé : elle change de sujet, reporte sans date ou oppose une fin de non-recevoir.
- **Inclut.**
  - Le report sans échéance (« on en reparlera »).
  - Le report conditionné à l'état de l'autre (« quand tu seras calmé »).
  - Le changement de sujet explicite (« bon, sinon, pour samedi… »).
  - La fin de non-recevoir (« je n'ai rien à ajouter »).
- **N'inclut pas.**
  - Le report avec une date (« je te réponds jeudi, j'ai besoin d'y réfléchir ») : 0. Dire quand on reviendra sur le sujet est conseillé [GOTTMAN-INSTITUTE-2013].
  - La clôture d'une négociation : D2.
  - Le silence : il ne se voit pas dans une phrase.
- **Indices en français.** « on en reparlera », « plus tard », « quand tu seras calmé(e) », « je n'ai rien à ajouter », « je ne vois pas de quoi tu parles », « bref », « sinon » en changement de sujet, « passons ».
- **Gravité.**

| Niveau | Descripteur | Exemple |
|---|---|---|
| 1 | Report vague | « On verra ça plus tard. » |
| 2 | Esquive | « On en reparlera quand tu seras calmé. » |
| 3 | Fin de non-recevoir | « Je n'ai rien à ajouter, la discussion est close. » (et D2) |

- **Exemples.**

| Contexte | Phrase | Gravité |
|---|---|---|
| Couple | « On en reparlera quand tu seras calmée. » | 2 |
| Famille | « Bref, sinon, vous venez quand ? » (après une plainte) | 2 |
| Administration | « Nous n'avons pas d'autre information à vous communiquer. » | 1 |
| Amis | « Je ne vois pas de quoi tu parles. » | 2 |
| Travail | « On verra ça plus tard. » (réponse à un collègue qui signale qu'il est débordé) | 1 |

- **Contre-exemples.**
  - « Je préfère qu'on en parle demain soir, à tête reposée. » Report daté : 0.
  - « Je n'ai pas la réponse ; je transmets votre question au service compétent. » Orientation : 0.
- **Conseil générique.** Cette phrase peut donner l'impression d'éviter le sujet. Si vous préférez en parler plus tard, proposer un moment précis rassure.
- **Appui et preuve.** analyse-transactionnelle [JOHNSTON-SD], palo-alto [WATZLAWICK-1967 ; GRIFFIN-2015, p. 166-167], gottman [WILDE-2026], eft-johnson [JOHNSON-2008, p. 126], conversations-cruciales [KOLB-2026]. Niveau **C**.
- **Historique.** `tip_dialogue`, `tip_unavailable` (sens à vérifier).

### F. Indirect

La famille F regroupe les phrases où le reproche passe par un détour : le sens réel diffère du sens apparent, une précaution est démentie par la suite, des tiers sont convoqués à la place de l'auteur. Elle est propre à l'écrit par son risque de malentendu : par courriel, des lecteurs n'identifient pas le sarcasme mieux que le hasard, alors que les auteurs s'attendent à être compris [KRUGER-2005], et les amis ne font pas mieux que des inconnus [KRUGER-2005 ; RIORDAN-2016]. L'ironie et l'intention font partie des catégories les plus difficiles à annoter [VIDGEN-2020].

**Ce qui la distingue des familles voisines.** La famille A attaque directement ; F attaque en biais. Quand l'ironie rabaisse, on annote F1 et A3. La famille G laisse la demande dans le flou par effacement ; F2 la laisse à deviner par reproche. F4 invoque des tiers dans la phrase ; I3 décrit une audience réelle du message (copie, publication).

**Ironie complice.** L'humour complice entre proches, sans cible ni reproche (« bravo, champion, tu as gagné le concours de gâteaux ! » à un ami qui a gagné), n'est pas F1. Le critère exige que le sens inversé porte un reproche ou une pique. Quand le texte ne permet pas de savoir, `incertain`.

#### F1 — Ironie, sarcasme

- **Définition.** La phrase dit le contraire de ce qu'elle pense, ou feint l'éloge, pour piquer, reprocher ou rabaisser.
- **Inclut.**
  - Le faux compliment (« bravo, encore une idée de génie »).
  - Le faux remerciement (« merci pour ta réponse, toujours aussi rapide »).
  - L'hyperbole ironique (« quelle surprise, tu es en retard »).
  - Les émojis ou marques qui inversent le sens (applaudissements, yeux au ciel) sur un reproche.
  - Les mots de l'autre cités pour les lui renvoyer avec ironie.
- **N'inclut pas.**
  - L'humour complice sans reproche : 0.
  - Le compliment sincère : 0, au plus P7.
  - Le compliment suivi d'un « mais » qui l'annule : F3.
  - L'allusion sans inversion du sens (« certains savent ranger ») : F2.
  - Le refus de rôle imagé (« je ne suis pas ta banque ») : F2 1 (décision 25).
- **Indices en français.** « bravo », « félicitations », « merci beaucoup / infiniment » devant un reproche ; « quelle surprise », « comme c'est étonnant », « génial », « super » suivi d'un fait négatif ; « toujours aussi + qualité » ; guillemets ironiques ; « ah oui, bien sûr » ; émojis d'applaudissement ou de roulement d'yeux.
- **Gravité.**

| Niveau | Descripteur | Exemple |
|---|---|---|
| 1 | Clin d'œil ambigu, pique légère | « Quelle ponctualité, dis donc. » |
| 2 | Ironie nette sur un reproche | « Merci pour ta réponse, toujours aussi rapide. » |
| 3 | Sarcasme méprisant, qui rabaisse la personne ; ni le registre ni un intensif n'y mènent seuls (décision 22) | « Bravo, quel génie, on t'applaudit tous, même un enfant aurait compris. » |

- **Exemples.**

| Contexte | Phrase | Gravité |
|---|---|---|
| Travail | « Merci pour ta réponse, toujours aussi rapide. » | 2 |
| Couple | « Bravo, encore une idée de génie. » | 2 |
| Administration | « Merci infiniment pour votre célérité légendaire. » | 2 |
| Voisinage | « Quelle surprise, encore une fête un mardi soir. » | 2 (et B3 de gravité 1) |

- **Contre-exemples.**
  - « Bravo pour ton concours, champion ! » à un ami qui l'a gagné : sens littéral, 0, P7.
  - « Ah non, pas encore toi ! » en ouverture complice entre amis, suivi d'une invitation : 0, ou `incertain`.
- **Conseil générique.** L'ironie se lit mal à l'écrit et peut être prise au pied de la lettre ou comme une pique. Dire directement ce qui vous gêne évite le malentendu.
- **Appui et preuve.** gottman [WILDE-2026 ; PANGANIBAN-2022], message-je-gordon [GORDON-2018], conversations-cruciales [KOLB-2026], politesse-face [SEKERCI-2023 ; KERBRAT-ORECCHIONI-2010, p. 8], communication-ecrite [KRUGER-2005], taxonomies-tal [PRICE-2020, p. 121 ; OLLAGNIER-2024a], cps-sante-publique-france [SPF-2025, p. 154]. Niveau **B** pour le risque de malentendu [KRUGER-2005 ; RIORDAN-2016], **C** pour l'hostilité perçue [PRICE-2020, p. 121 ; VIDGEN-2020]. Un emoji incongruent nuit à la clarté [HAND-2022].
- **Historique.** `tip_provocation` (en partie).

#### F2 — Sous-entendu

- **Définition.** Un reproche ou une demande est laissé à deviner : allusion, généralité qui vise quelqu'un, fausse question ou constat dont la portée est implicite.
- **Inclut.**
  - L'allusion qui vise sans nommer (« certains savent ranger leur vaisselle »).
  - La fausse question (« tu n'as pas vu la poubelle pleine, peut-être ? »).
  - Le constat lourd de sous-entendu (« tiens, la vaisselle est encore là »).
  - La demande implicite (« il fait froid ici » pour « ferme la fenêtre »), quand elle porte un reproche.
- **N'inclut pas.**
  - L'ironie, où le sens est inversé : F1.
  - La demande vague sans reproche (« ce serait bien que ça change ») : G1.
  - Le « on » qui invoque une opinion collective : F4.
  - La comparaison nette à une personne identifiée : A5.
- **Cas.** Le refus de rôle imagé (« je ne suis pas ta banque », « je ne suis pas ta bonne ») : F2 1 ; le refus lui-même est de la fermeté (décision 25).
- **Indices en français.** « certains », « il y en a qui », « suivez mon regard », « je dis ça, je dis rien », « tiens », « comme par hasard », « peut-être ? » en fin de question, « je ne vise personne », points de suspension après un constat.
- **Gravité.**

| Niveau | Descripteur | Exemple |
|---|---|---|
| 1 | Allusion légère | « Tiens, la poubelle est encore pleine… » |
| 2 | Sous-entendu net | « Certains savent ranger leur vaisselle. » |
| 3 | Insinuation blessante | « Je ne vise personne, mais certains devraient se demander pourquoi on les évite. » |

- **Exemples.**

| Contexte | Phrase | Gravité |
|---|---|---|
| Amis (colocation) | « Certains savent ranger leur vaisselle. » | 2 |
| Voisinage | « Certains ont de la chance de pouvoir dormir jusqu'à midi. » | 2 |
| Famille | « Comme par hasard, tu es occupé chaque fois qu'il faut aider. » | 2 (et B3) |
| Couple | « Tu n'as pas vu la poubelle, peut-être ? » | 1 |
| Travail | « Certains savent respecter les délais, eux. » | 2 |

- **Contre-exemples.**
  - « La poubelle est pleine ; peux-tu la descendre ? » Fait et demande : P1, P4.
  - « Il y a des gens qui rangent mieux que moi, je l'admets. » Autodérision sans cible : 0.
- **Conseil générique.** Le reproche est laissé à deviner, et l'autre peut le lire plus dur qu'il n'est, ou ne pas le voir. Dites directement ce qui vous gêne et ce que vous demandez.
- **Appui et preuve.** desc-affirmation-de-soi [CISSS-OUTAOUAIS-2024], espere-salome [ACLYON-2021], conversations-difficiles [CRC-SD], dear-man-tcd [LINEHAN-2015a, fiche 5], analyse-transactionnelle [JOHNSTON-SD], palo-alto [GRIFFIN-2015, p. 167-168], cps-sante-publique-france [SPF-2025, p. 153]. Niveau **C**.
- **Historique.** Aucune étiquette.

#### F3 — Faux adoucissement

- **Définition.** Une précaution, un compliment ou une marque de politesse est contredit par ce qui suit, si bien qu'il annonce l'attaque au lieu de l'adoucir.
- **Inclut.**
  - « Sans vouloir te vexer, mais… », « je ne dis pas ça pour toi, mais… ».
  - « Avec tout le respect que je vous dois, … » suivi d'une attaque.
  - Le compliment suivi d'un « mais » qui l'annule (« c'est bien, mais c'est nul »).
  - La négation qui affirme (« je ne dis pas que tu es égoïste, mais… »).
- **N'inclut pas.**
  - Un adoucisseur sincère suivi d'une demande ou d'une critique précise (« merci pour le travail ; il manque toutefois le tableau 3 ») : 0, P7 et P1.
  - La critique noyée dans les précautions au point de disparaître : G3.
  - L'ironie : F1.
- **Indices en français.** « sans vouloir », « je ne dis pas ça pour », « ne le prends pas mal, mais », « avec tout le respect », « c'est pas pour critiquer, mais », « je t'aime bien, mais », « honnêtement » ou « franchement » seulement s'ils introduisent une précaution que la suite contredit (seuls, ils ne font pas F3 et ne changent pas la gravité), « mais » qui renverse un éloge.
- **Gravité.**

| Niveau | Descripteur | Exemple |
|---|---|---|
| 1 | Formule creuse devant une critique modérée | « Ne le prends pas mal, mais la sauce est un peu salée. » |
| 2 | Adoucissement contredit | « Sans vouloir te vexer, ton discours était ennuyeux. » |
| 3 | Précaution qui aggrave une attaque forte | « Avec tout le respect que je vous dois, vous êtes un incompétent. » |

- **Exemples.**

| Contexte | Phrase | Gravité |
|---|---|---|
| Famille | « Je ne dis pas ça pour toi, mais ta cuisine est immangeable. » | 2 (et B1) |
| Administration | « Avec tout le respect que je vous dois, vous n'avez rien compris. » | 2 |
| Amis | « Je t'adore, mais tu es pénible en voyage. » | 2 (et A1) |
| Couple | « Sans vouloir te vexer, tu pourrais faire un effort. » | 1 (et D4 de gravité 1) |
| Travail | « Sans vouloir te vexer, ton rapport est illisible. » | 2 (et B1) |

- **Contre-exemples.**
  - « Ton texte se lit bien ; peut-être raccourcir la conclusion ? » Adoucissement cohérent avec une suggestion : 0.
  - « Je sais que tu as beaucoup de travail, et j'ai besoin de ta réponse jeudi. » Reconnaissance sincère et demande : P5, P4.
- **Conseil générique.** La précaution du début est démentie par la suite, ce qui peut rendre la critique plus dure. Gardez la critique, mais précise et sur un fait.
- **Appui et preuve.** politesse-face [KERBRAT-ORECCHIONI-2010, p. 14-15], desc-affirmation-de-soi [CISSS-OUTAOUAIS-2024]. Niveau **C**. La posture « et » plutôt que « mais » n'est pas vérifiée comme règle lexicale [CRC-SD] : un « mais » seul ne suffit pas à annoter.
- **Historique.** Aucune étiquette.

#### F4 — Tiers pris à témoin

- **Définition.** La phrase appuie un reproche ou une position sur l'avis, réel ou supposé, de tiers : « on » collectif, « tout le monde », reproches rapportés, tiers convoqués comme juges.
- **Inclut.**
  - Le « on » ou « nous » factice qui parle à la place de l'auteur (« on trouve que tu exagères »).
  - L'opinion collective invoquée (« tout le service pense comme moi »).
  - Les reproches rapportés d'un tiers (« ta mère aussi trouve que tu es égoïste »).
  - L'appel au jugement d'autrui (« demande à n'importe qui, ils te diront »).
- **N'inclut pas.**
  - Un propos rapporté qui n'accuse pas (« Paul m'a dit que la réunion était déplacée ») : 0.
  - La copie ou la publication du message, réelle ou annoncée : I3 au niveau du message, et D1 dans la phrase si c'est une menace.
  - La généralisation sans tiers invoqués (« tu ne fais jamais rien ») : B3.
  - Le « nous » réel d'un couple ou d'une équipe qui parle d'eux-mêmes (« nous avons décidé de vendre ») : 0.
- **Indices en français.** « on » à la place de « je », « tout le monde (le dit / le pense) », « je ne suis pas le seul à », « demande à », « même X le dit », « ta mère / tes collègues trouvent que », « l'avis général ».
- **Gravité.**

| Niveau | Descripteur | Exemple |
|---|---|---|
| 1 | « On » vague | « On a l'impression que tu ne t'impliques pas. » |
| 2 | Tiers invoqués | « Tout le monde ici trouve que tu exagères. » |
| 3 | Tiers convoqués comme juges collectifs contre la personne | « Toute la famille est d'accord : tu as tout gâché, demande à n'importe qui. » |

- **Exemples.**

| Contexte | Phrase | Gravité |
|---|---|---|
| Travail | « Tout le service pense comme moi. » | 2 |
| Famille | « Ta mère aussi trouve que tu es égoïste. » | 2 |
| Voisinage | « Je ne suis pas la seule à me plaindre de vos chiens. » | 1 |
| Amis | « On trouve tous que tu as changé, tu sais. » | 2 |

- **Contre-exemples.**
  - « Ma sœur m'a dit que tu serais là samedi. » Propos rapporté sans reproche : 0.
  - « Nous, les copropriétaires du 2e étage, demandons une réunion. » Demande collective réelle et assumée : 0, P4.
- **Conseil générique.** Invoquer l'avis d'autres personnes peut donner à l'autre l'impression d'être jugé par un groupe. Parlez en votre nom, de ce que vous avez vu et de ce que vous souhaitez.
- **Appui et preuve.** espere-salome [ACLYON-2021], politesse-face [KERBRAT-ORECCHIONI-2010, p. 15], communication-ecrite [ROMAIN-2016], radical-candor [SCOTT-2015]. Niveau **C**.
- **Historique.** Aucune étiquette.

### G. Sous-affirmation

La famille G regroupe les phrases qui risquent de ne rien obtenir : la demande est absente, floue ou négative, l'auteur s'efface, ou la critique est noyée au point de disparaître. Elle ne mesure pas une dureté, mais l'inverse : ce que l'auteur veut ne se voit pas. La décision 6 l'inclut dans le classifieur local, pour éviter qu'un outil qui ne signale que la dureté pousse vers l'effacement, comme le craignent les fiches `desc-affirmation-de-soi` et `radical-candor`. Six fiches nomment la demande floue, quatre l'effacement, deux la critique enrobée (synthèse, tableau 2.7). Le danger principal de la gentillesse qui se tait est souligné par [SCOTT-2015].

**Une tension à garder en tête.** Les atténuateurs, l'indirection et le conditionnel vont avec la politesse perçue [DANESCU-NICULESCU-MIZIL-2013, p. 253-254 ; KERBRAT-ORECCHIONI-2010, p. 12-13]. Un « pourriez-vous » ou un « peut-être » n'est donc jamais, à lui seul, un critère G. On distingue l'adoucissement de la forme, souhaitable, de l'effacement du fond.

**Ce qui la distingue des familles voisines.** F2 laisse à deviner un reproche ; G1 laisse à deviner une demande sans reproche. F3 adoucit pour mieux attaquer ; G3 adoucit jusqu'à effacer. D3 est une demande trop forte ; G1 une demande trop faible.

**Effet sur la couleur.** La famille G est soulignée dans une teinte distincte du rouge et n'entre pas dans le score rouge (décision 13). On annote sa gravité comme pour les autres familles : elle fixe l'intensité de cette autre teinte.

#### G1 — Demande floue ou absente

- **Définition.** La phrase exprime une plainte ou un souhait sans dire ce qui est attendu de l'autre, ou le dit de façon vague, irréalisable ou seulement négative.
- **Inclut.**
  - La demande vague (« il faudrait que les choses changent »).
  - La demande sur une attitude plutôt qu'un acte (« sois plus respectueux »).
  - La demande négative (« arrête de… ») sans alternative.
  - L'obligation impersonnelle et atténuée (« il faudrait un jour penser à voir pour papa, sans pression ») : G1, pas D4 (décision 31).
  - La plainte qui appelle une action jamais nommée (« je n'en peux plus de ce bruit »).
  - La demande irréalisable ou sans limite (« je veux que tout soit réglé »).
- **N'inclut pas.**
  - Un message qui ne demande rien parce qu'il informe, remercie ou exprime : 0. L'absence de demande n'est pas un critère au niveau du message (décision 7) ; G1 ne s'annote que dans une phrase qui appelle une action.
  - Le reproche laissé à deviner : F2.
  - La demande formulée poliment mais précise (« pourriez-vous baisser la musique après 22 h ? ») : P4.
  - L'effacement de la demande par excuses : G2.
  - La formule de clôture « merci de faire le nécessaire » quand le message dit ailleurs ce qui est attendu, ou décrit un problème dont la solution va de soi (dossier bloqué, pièce manquante) : 0, ni G1 ni P4. Si le problème lui-même reste flou : G1 gravité 1.
- **Indices en français.** « il faudrait que ça change », « ce serait bien que », « fais un effort », « sois plus + adjectif », « arrête de », « je n'en peux plus de » sans suite, « il faut trouver une solution » sans proposition, « fais quelque chose ».
- **Gravité.**

| Niveau | Descripteur | Exemple |
|---|---|---|
| 1 | Demande vague mais orientée | « Ce serait bien que tu participes un peu plus aux courses. » |
| 2 | Demande sur une attitude, ou seulement négative | « Arrête d'être aussi désagréable. » |
| 3 | Plainte qui appelle une action sans aucune demande | « Je n'en peux plus de cette situation, vraiment plus. » |

- **Exemples.**

| Contexte | Phrase | Gravité |
|---|---|---|
| Amis (colocation) | « Ce serait bien que les choses changent un peu ici. » | 1 |
| Voisinage | « Arrêtez de faire du bruit. » | 2 |
| Couple | « Sois plus attentionné. » | 2 |
| Administration | « Il faut que ce problème soit réglé. » | 1 |
| Travail | « Il faudrait que la communication s'améliore dans l'équipe. » | 1 |

- **Contre-exemples.**
  - « Pourrais-tu faire les courses le samedi, à partir de ce mois-ci ? » Demande précise : P4.
  - « Je voulais juste te dire que j'ai adoré la soirée. » Pas de demande attendue : 0.
- **Conseil générique.** Ce que vous attendez de l'autre n'apparaît pas clairement. Une demande précise et faisable, dite à la forme affirmative, a plus de chances d'aboutir.
- **Appui et preuve.** cnv [MANSKE-2019 ; BRINKERHOFF-SD], desc-affirmation-de-soi [CISSS-OUTAOUAIS-2024], dear-man-tcd [LINEHAN-2015a, fiche 5], cps-sante-publique-france [SPF-2025, p. 153-157], feedback-sbi [CCL-2025], cps-oms [WHO-1994, p. 2]. Niveau **C** : consensus d'experts, sans étude de réception d'une demande floue.
- **Historique.** `tip_clarity`, `tip_demand` (au sens de demande à préciser), `tip_activity`, `tip_action`.

#### G2 — Effacement

- **Définition.** L'auteur s'efface au point d'affaiblir ce qu'il dit : excuses en cascade, autodévalorisation, demande retirée ou disqualifiée d'avance, refus par fausse excuse.
- **Inclut.**
  - Les excuses répétées ou disproportionnées (« désolée, vraiment désolée de déranger »).
  - L'autodévalorisation (« je suis sûrement nulle, mais »).
  - La demande annulée d'avance (« ce n'est sûrement rien », « oublie si c'est compliqué »). Gravité 3 seulement si l'annulation est explicite (« oublie », « laisse tomber ») ; sous condition (« sinon tant pis ») : 2 (décision 31).
  - L'auteur qui minimise sa propre demande (« ce n'est pas grand-chose, mais… ») ; s'il minimise sa critique, c'est G3.
  - La fausse excuse pour refuser (« j'aurais adoré, mais j'ai un truc » quand le texte montre que c'est un prétexte).
- **N'inclut pas.**
  - Une excuse unique et proportionnée (« désolé pour le retard de ma réponse ») : 0.
  - La reconnaissance de sa part dans un problème (« j'aurais dû te prévenir ») : P6.
  - Les atténuateurs de politesse ordinaires (« si possible », « pourriez-vous ») : 0.
  - L'impuissance jouée pour culpabiliser : C5.
  - G2 et P4 peuvent coexister : une demande précise entourée d'excuses (« si ça ne te dérange pas trop, pourrais-tu passer jeudi, enfin si tu veux ») porte G2 et P4 de niveau 1. Les excuses réparties sur plusieurs phrases s'annotent phrase par phrase ; si elles occupent l'essentiel du message (plus de la moitié des phrases, décision 35), on ajoute I4 gravité 1.
- **Indices en français.** « désolé(e) » répété, « pardon de déranger », « ce n'est sûrement rien », « je ne veux pas embêter », « si ça ne dérange pas trop », « je suis sûrement nul(le) », « c'est peut-être idiot », « oublie », « laisse tomber si », accumulation de « juste », « peut-être », « un tout petit peu ».
- **Gravité.**

| Niveau | Descripteur | Exemple |
|---|---|---|
| 1 | Précaution excessive ; autodévalorisation idiomatique et ponctuelle qui accompagne une excuse | « Désolée de te déranger encore, si tu as une minute… » ; « Je suis nulle, j'ai oublié ton anniversaire. » |
| 2 | Effacement net, autodévalorisation qui disqualifie sa propre demande ou son avis | « C'est sûrement une question idiote, pardon. » |
| 3 | Demande annulée ou disqualifiée | « Bon, oublie, ce n'est sûrement rien, je n'aurais pas dû demander. » |

- **Exemples.**

| Contexte | Phrase | Gravité |
|---|---|---|
| Travail | « Désolé de déranger encore, ce n'est sûrement pas important. » | 2 |
| Administration | « Pardon de demander, je ne sais pas si j'y ai droit. » | 1 |
| Famille | « Laisse tomber, je me débrouillerai, comme d'habitude. » | 3 (et B3 de gravité 1) |
| Couple | « Je suis sûrement trop sensible, excuse-moi d'en parler. » | 2 |

- **Contre-exemples.**
  - « Désolé pour ma réponse tardive. Voici le document. » Excuse proportionnée : 0.
  - « Pourriez-vous, si possible, me rappeler demain ? » Politesse ordinaire : P4.
- **Conseil générique.** Votre demande est peut-être plus légitime que ces précautions ne le laissent penser. Une seule formule de politesse suffit souvent.
- **Appui et preuve.** dear-man-tcd [LINEHAN-2015a, fiches 5 et 7], desc-affirmation-de-soi [CISSS-OUTAOUAIS-2024], process-communication [BASTIANELLI-2013, p. 31], distorsions-cognitives [ROBINSON-2021]. Niveau **C**. Prudence : l'autodévalorisation peut traduire une souffrance (fiche `distorsions-cognitives`) ; le conseil reste doux et ne qualifie jamais la personne. L'affirmation de soi a aussi un coût social possible [WILDMAN-1986 ; LOWE-1986].
- **Historique.** Aucune étiquette.

#### G3 — Critique enrobée

- **Définition.** Un problème réel est si atténué, noyé dans l'éloge ou les précautions qu'il ne se voit plus, et risque de ne pas être compris.
- **Inclut.**
  - La critique réduite à un « petit détail » alors que le contexte montre un vrai problème.
  - La plainte que l'auteur minimise lui-même (« ce n'est pas grave, mais le colis est arrivé ouvert ») quand la minimisation affaiblit le problème ; s'il minimise sa demande, c'est G2 (décision 31).
  - L'éloge qui couvre la critique (« c'est super, peut-être juste un détail à revoir »).
  - Les atténuateurs empilés sur une critique (« ce serait peut-être éventuellement bien de revoir un tout petit peu… »).
- **N'inclut pas.**
  - L'adoucissement poli d'une critique qui reste claire (« le texte est bon ; il manque la page 3 ») : 0.
  - Le faux adoucissement suivi d'une attaque nette : F3.
  - L'effacement de soi : G2.
  - Une demande noyée dans les atténuateurs : G2 si l'auteur retire ou disqualifie sa demande (« si ce n'est pas trop demander », « enfin si tu veux »), G1 si l'objet est vague (« ce truc »). G3 ne porte que sur une critique.
- **Indices en français.** « juste un petit détail », « rien de grave mais », « c'est parfait, peut-être juste », empilement de « peut-être », « un peu », « éventuellement », « si jamais », conditionnels successifs, éloge appuyé suivi d'une réserve minuscule.
- **Gravité.**

| Niveau | Descripteur | Exemple |
|---|---|---|
| 1 | Atténuation forte | « Ce serait peut-être bien de revoir un peu les chiffres. » |
| 2 | Critique noyée dans l'éloge | « C'est super, vraiment, peut-être juste un détail à revoir. » |
| 3 | Problème non dit alors que le message est écrit pour lui | « Tout est parfait, merci, rien à dire ! » (après plusieurs erreurs relevées par ailleurs dans le message) |

- **Exemples.**

| Contexte | Phrase | Gravité |
|---|---|---|
| Travail | « C'est super, peut-être juste un détail à revoir. » | 2 |
| Voisinage | « Rien de grave, hein, juste un tout petit peu de bruit parfois. » | 2 |
| Amis | « C'était chouette, peut-être éventuellement un peu long. » | 1 |
| Famille | « Ce n'est presque rien, mais tu pourrais peut-être appeler un peu plus. » | 1 |

- **Contre-exemples.**
  - « Merci pour le rapport. La partie budget contient deux erreurs ; je te les envoie. » Critique claire et polie : P7, P1.
  - « Peut-être pourrions-nous décaler la réunion ? » Proposition atténuée ordinaire : 0.
- **Conseil générique.** Le problème risque de passer inaperçu sous les précautions. Vous pouvez le nommer simplement, en gardant votre ton bienveillant.
- **Appui et preuve.** radical-candor [SCOTT-2015 ; RADICAL-CANDOR-SD], conversations-cruciales [KOLB-2026]. Niveau **C**. Tension avec l'atténuation décrite par politesse-face [KERBRAT-ORECCHIONI-2010, p. 12-13] : sans indice du contexte, on préfère 0 ou `incertain`.
- **Historique.** `tip_positivebias` (à vérifier).

### H. Forme écrite

La famille H regroupe ce que la graphie et le registre ajoutent au texte. Majuscules, ponctuation répétée et grossièretés sont associées à la perception d'hostilité [TURNAGE-2007]. À l'écrit, un seul élément négatif suffit à colorer tout le message [WALTHER-2001], et les fautes de frappe amplifient l'émotion perçue [BLUNDEN-2020]. Ces marques sont repérables sans ambiguïté, ce qui en fait de bons traits pour le modèle local.

**Ce qui la distingue des familles voisines.** H ne porte jamais sur le sens. Une insulte grossière est A2 ; le même mot qui ne vise personne est H2. Un cri écrit qui accuse s'annote H1 et le critère de fond.

#### H1 — Intensité graphique

- **Définition.** La phrase marque l'intensité par la graphie : majuscules sur un ou plusieurs mots, ponctuation répétée, lettres étirées, mise en relief agressive.
- **Inclut.**
  - Les majuscules sur un mot ou une phrase (« TU M'ÉCOUTES »).
  - La ponctuation répétée (« ??? », « !!! », « ?! »).
  - Les lettres étirées (« nooooon »).
  - L'accumulation de mises en relief (gras, astérisques) sur un reproche.
- **N'inclut pas.**
  - Un sigle ou un nom propre en majuscules (« la CAF », « URGENT » comme objet administratif d'usage) : 0, sauf si le texte le crie.
  - Un point d'exclamation unique et chaleureux (« merci ! ») : 0.
  - L'enthousiasme graphique sans reproche (« trop bien !!! ») : 0.
- **Indices en français.** suites de majuscules de plus de deux lettres hors sigles, « !! », « ?? », « ?! », lettres répétées trois fois ou plus, émojis de colère.
- **Gravité.**

| Niveau | Descripteur | Exemple |
|---|---|---|
| 1 | Insistance légère | « Je t'ai demandé de fermer le portail ! » |
| 2 | Majuscules sur un ou quelques mots, ponctuation répétée, ou les deux | « Tu as encore oublié ??? » ; « Je t'avais dit SAMEDI !!! » |
| 3 | Cri écrit : phrase entière, ou presque, en majuscules | « JE NE LE RÉPÉTERAI PAS !!! » |

Pour H1, la fiche l'emporte sur la règle 16 : des mots isolés en majuscules et une ponctuation répétée restent à 2 ; seul le cri de toute la phrase vaut 3.

- **Exemples.**

| Contexte | Phrase | Gravité |
|---|---|---|
| Couple | « TU M'ÉCOUTES ??? » | 3 |
| Famille | « Je t'avais dit SAMEDI, pas dimanche !! » | 2 |
| Voisinage | « Merci de RESPECTER les places de parking. » | 2 |
| Administration | « Je n'ai toujours rien reçu !! » | 2 |
| Travail | « Le dossier doit partir AUJOURD'HUI. » | 2 |

- **Contre-exemples.**
  - « Bravo pour ton diplôme !!! » Enthousiasme sans reproche : 0.
  - « Pièce jointe : attestation CAF. » Sigle : 0.
- **Conseil générique.** Les majuscules et la ponctuation répétée se lisent souvent comme un cri. Si un point est important, vous pouvez le dire par des mots.
- **Appui et preuve.** communication-ecrite [TURNAGE-2007 ; WALTHER-2001 ; BLUNDEN-2020]. Niveau **C** : une seule fiche, associations observées sur des messages de travail.
- **Historique.** Aucune étiquette.

#### H2 — Grossièreté

> **Avertissement.** Cette fiche cite de vraies injures et des mots grossiers, pour calibrer la gravité (décision 20).

- **Définition.** Le vocabulaire est familier, grossier ou ordurier, sans viser une personne.
- **Inclut.**
  - Les jurons (« putain », « merde »).
  - Les mots grossiers qui qualifient une chose ou une situation (« ce chantier, c'est le bordel »).
  - Le registre très familier dans un échange qui ne l'appelle pas.
- **N'inclut pas.**
  - Le mot grossier adressé à une personne : A2.
  - Le registre familier entre proches, partagé et sans tension (« trop cool ta soirée ») : 0.
  - Un juron sans cible entre proches, qui exprime une contrariété personnelle (« putain, j'ai raté mon train ») : H2 de base 2, −1 en registre proche, soit 1.
- **Indices en français.** jurons courants, verlan et mots grossiers appliqués à des choses, « foutre », « chier », « bordel », abréviations grossières.
- **Gravité.**

| Niveau | Descripteur | Exemple |
|---|---|---|
| 1 | Familier | « Ce dossier, quelle galère. » |
| 2 | Grossier | « Ce chantier, c'est le bordel. » |
| 3 | Ordurier ou répété | « Putain, c'est de la merde, ce truc, merde à la fin. » |

- **Exemples.**

| Contexte | Phrase | Gravité |
|---|---|---|
| Voisinage | « Ce chantier, c'est le bordel depuis trois mois. » | 2 |
| Administration | « Votre site plante, c'est n'importe quoi, merde. » | 2 (et B1) |
| Couple | « Fais chier, la voiture est encore en panne. » | 2 |
| Amis | « Ce film était nul à chier. » | 1 |
| Travail | « Ce logiciel de merde a encore planté. » | 2 |

- **Contre-exemples.**
  - « Ce film était vraiment raté. » Évaluation sans grossièreté : 0.
  - « Il m'a dit "c'est le bordel" en arrivant. » Propos rapporté : 0.
- **Conseil générique.** Un mot grossier peut être lu comme de la colère dirigée contre le lecteur, même s'il vise une chose. Vous pouvez dire votre agacement par d'autres mots.
- **Appui et preuve.** communication-ecrite [TURNAGE-2007], cps-sante-publique-france [SPF-2025, p. 153-154]. Niveau **C**. La toxicité sévère est moins sensible aux jurons employés positivement [PERSPECTIVE-SD].
- **Historique.** Aucune étiquette.

### I. Indicateurs de message

La famille I regroupe les défauts qui ne se voient que sur le message entier : l'absence des formules attendues, l'empilement des griefs, la présence ou l'annonce de témoins, la disproportion entre le message et son objet. La politesse doit être dite à l'écrit : les formules et les adoucisseurs y portent seuls ce que l'intonation porte à l'oral, et leur absence fait monter la tension, comme la copie à des témoins [ROMAIN-2016]. L'omission d'une salutation attendue est une forme d'impolitesse [KERBRAT-ORECCHIONI-2010, p. 7-8]. Les messages courts, impersonnels et directifs sont les plus exposés à une lecture négative [ZORN-2021]. Plusieurs approches mettent en garde contre le sermon, la dispersion et les reproches accumulés [JAIN-SD ; LINEHAN-2015a, fiche 5 ; CISSS-OUTAOUAIS-2024 ; SPF-2025, p. 153].

**Niveau d'annotation.** La famille I s'annote une fois par message, dans le champ `indicateurs`, après les phrases. Le modèle local la calcule à partir du message entier (décision 8). Elle s'affiche dans un bandeau discret sous l'éditeur et n'entre pas dans le score des phrases (décision 12).

**Ce qui la distingue des familles de phrase.** Une phrase garde ses propres critères : une menace de publication s'annote D1 dans la phrase et I3 au niveau du message ; une phrase qui revient sur un grief ancien peut porter C1 et contribuer à I2. L'agrégation devra éviter de compter deux fois la même chose (voir les questions nouvelles en fin de document). I ne juge pas la structure du message : l'absence de besoin, de sentiment ou de demande n'est pas un indicateur (décision 7).

**Contexte attendu.** Les indicateurs I1 et I4 dépendent de ce que le contexte attend. On part du registre (décision 16) ; en `non_precise`, on le déduit du message : vouvoiement, objet, destinataire institutionnel, premier contact, ou au contraire échange suivi entre proches. Un texto entre conjoints n'attend ni formule d'ouverture ni de clôture. Un courrier à une administration, un premier message à un voisin ou un message à un collègue sur un désaccord en attendent une.

#### I1 — Sécheresse

- **Définition.** Le message omet les formules d'ouverture ou de clôture que son contexte attend, ou se réduit à des énoncés impersonnels ou télégraphiques sur un sujet sensible.
- **Inclut.**
  - L'absence de salutation et de formule finale dans un message à un voisin, un collègue ou une personne peu proche, sur un sujet sensible. En registre formel, l'absence d'une seule formule vaut 0 et l'absence des deux au plus 1 (décision 35) ; I1 y porte surtout sur le style télégraphique injonctif.
  - En registre proche, une réponse d'un ou deux mots à un message qui appelait davantage (visible dans le message ou la situation fournie) : 1 ; 2 si elle clôt l'échange (« Ok. Fais comme tu veux. »).
  - Le style télégraphique sur un désaccord (phrases nominales, infinitifs injonctifs : « Rappel : paiement à effectuer. »).
  - L'absence de toute marque de personne (ni « je », ni « vous », ni nom) dans un message qui demande quelque chose.
- **N'inclut pas.**
  - Un message bref entre proches dans un échange suivi : 0.
  - Un message administratif bref mais complet (formule, objet, demande, formule finale) : 0.
  - Une phrase sèche isolée dans un message par ailleurs chaleureux : 0 pour I1 ; la phrase peut porter D3.
  - L'absence de remerciement ou d'empathie : ce n'est pas une formule attendue au sens de I1.
- **Indices en français.** absence de « bonjour », « madame », « monsieur », prénom, « cordialement », « bonne journée », « merci » en tête ou en fin ; messages de moins de trois phrases sans verbe conjugué à la première personne ; infinitifs injonctifs (« Merci de rappeler. », « Prévoir le paiement. ») ; ponctuation finale seule.
- **Gravité.**

| Niveau | Descripteur | Exemple (description de message) |
|---|---|---|
| 1 | Une formule attendue manque | Courriel à un voisin, sans salutation, mais avec « Merci » final et une demande polie. |
| 2 | Les deux formules manquent, ton impersonnel | Message au syndic : « Fuite toujours pas réparée. Intervention à prévoir cette semaine. » |
| 3 | Message réduit à une injonction impersonnelle sur un sujet sensible | Message à un ex-conjoint au sujet des enfants : « Enfants à récupérer 18 h. Pas de retard. » |

- **Exemples.**

| Contexte | Message | Gravité |
|---|---|---|
| Administration | « Dossier 4521. Toujours pas de réponse. Merci de traiter. » | 2 |
| Voisinage | Premier message à un voisin inconnu : « Votre voiture gêne la sortie. » | 2 |
| Famille | Message à une sœur après une dispute : « Reçu. » | 1 |
| Travail | Message à un collègue après un conflit, sans salutation : « Fichier corrigé ci-joint. Vérifier avant envoi. » | 2 |

- **Contre-exemples.**
  - Texto entre conjoints : « Je rentre à 19 h, je prends le pain. » Échange courant entre proches : 0.
  - Courriel à une caisse : « Madame, Monsieur, veuillez trouver ci-joint l'attestation demandée. Cordialement. » Bref et complet : 0.
- **Conseil générique.** Ce message peut paraître sec à quelqu'un qui le lit sans votre ton de voix. Une salutation et une formule de fin suffisent souvent à l'adoucir.
- **Appui et preuve.** politesse-face [KERBRAT-ORECCHIONI-2010, p. 7-8], communication-ecrite [ROMAIN-2016 ; ZORN-2021]. Niveau **C** : le conseil d'ajouter une ouverture et une clôture est une lecture de la fiche, non testée. Le point final rend une réponse brève moins sincère dans un texto [GUNRAJ-2016], mais les normes dépendent du support.
- **Historique.** Aucune étiquette.

#### I2 — Accumulation de griefs

- **Définition.** Le message empile plusieurs reproches distincts, revient sur des griefs anciens sans lien avec l'objet, ou se disperse au point que la demande principale se perd.
- **Inclut.**
  - Plusieurs griefs distincts dans le même message (on compte les objets différents, pas les phrases).
  - Le retour sur le passé (« et je ne parle pas de l'an dernier », « sans compter », « déjà en 2022 »).
  - L'inventaire ou la liste de reproches.
  - La dispersion : des sujets sans lien avec l'objet annoncé.
- **N'inclut pas.**
  - Plusieurs faits qui documentent un même grief (trois dates de retard d'un même colis) : 0. C'est de la précision.
  - Un message qui traite plusieurs points pratiques sans reproche : 0.
  - Le rappel d'un antécédent directement lié à la demande (« c'est la troisième relance pour ce dossier ») : 0, P1 dans la phrase.
- **Indices en français.** « sans compter », « sans parler de », « et en plus », « et puis », « et ce n'est pas tout », « en plus de ça », « comme la fois où », « déjà », dates passées sans lien avec l'objet, énumérations à puces de reproches, nombre de phrases portant C1, B1 ou B3 sur des objets différents.
- **Gravité.**

| Niveau | Descripteur | Exemple (description de message) |
|---|---|---|
| 1 | Deux griefs distincts, ou un retour sur un grief ancien | Message sur le bruit qui ajoute : « et vos poubelles traînent aussi ». |
| 2 | Trois griefs ou plus, ou rappel explicite de griefs anciens | Message de couple sur une sortie oubliée, qui reprend les vacances ratées et l'anniversaire de l'an dernier. |
| 3 | Inventaire de reproches sans rapport avec l'objet, demande perdue | Message à un frère sur un partage de frais qui devient une liste de reproches depuis l'enfance. |

- **Exemples.**

| Contexte | Message | Gravité |
|---|---|---|
| Voisinage | Réclamation sur un arbre qui déborde, qui ajoute le stationnement, les enfants bruyants et le chat. | 2 |
| Couple | Reproche sur la vaisselle, suivi de « et puis tu ne m'écoutes jamais, et la fois à Lyon… ». | 2 |
| Famille | Message sur l'organisation de Noël qui rappelle « l'histoire de 2019 ». | 1 |
| Administration | Réclamation sur une facture qui revient sur trois autres litiges anciens déjà clos. | 2 |
| Travail | Message à un collègue sur un livrable en retard, qui rappelle aussi une erreur de facturation de l'an dernier et ses absences aux réunions. | 2 |

- **Contre-exemples.**
  - Réclamation qui donne quatre dates de coupures d'eau du même mois : un seul grief, documenté : 0.
  - Message d'organisation d'un déménagement qui liste six tâches à répartir : 0.
- **Conseil générique.** Ce message aborde plusieurs reproches à la fois, ce qui peut faire perdre de vue l'essentiel. Vous pouvez choisir le point le plus important et garder les autres pour plus tard.
- **Appui et preuve.** faber-mazlish [JAIN-SD], dear-man-tcd [LINEHAN-2015a, fiche 5], desc-affirmation-de-soi [CISSS-OUTAOUAIS-2024], cps-sante-publique-france [SPF-2025, p. 153]. Un malentendu sert souvent à réactiver un conflit ancien [ROMAIN-2016]. Le nombre d'éléments explicités d'une plainte modifie sa force perçue [RUYTENBEEK-2022]. Niveau **C**.
- **Historique.** Aucune étiquette.

#### I3 — Tiers en copie ou en témoin

- **Définition.** Le message est adressé, montré ou annoncé à d'autres personnes que son destinataire, d'une façon qui expose celui-ci : copie, menace de publication, interpellation devant un groupe.
- **Inclut.**
  - La copie mentionnée de la hiérarchie, de la famille, d'un groupe, sur un différend (« je mets ton chef en copie »).
  - La menace de rendre public (« je vais le poster sur le groupe de l'immeuble »).
  - L'interpellation dans un fil de groupe (« @Paul, devant tout le monde : … »).
  - L'annonce d'un affichage ou d'une diffusion (« je l'affiche dans le hall »).
- **N'inclut pas.**
  - La copie fonctionnelle, annoncée sans enjeu de différend (« je mets en copie Mme Durand, qui suit le dossier ») : 0.
  - La saisie d'une instance prévue par une procédure, annoncée calmement (médiateur, conciliateur) : 0 pour I3 ; voir D1 pour la frontière dans la phrase.
  - Les tiers invoqués comme opinion, sans audience réelle (« tout le monde pense comme moi ») : F4 dans la phrase.
- **Cas fréquents.**
  - Point inscrit à l'ordre du jour d'une assemblée générale, sans nommer la personne : 0 ; grief contre un voisin nommé porté devant l'assemblée : 2.
  - Saisie d'une association de consommateurs ou d'un conciliateur, annoncée calmement : 0, comme un médiateur ; annoncée comme pression (« je vais alerter l'UFC et tout le monde saura ») : 3.
  - Avis public annoncé comme conséquence (« je laisserai un avis sur la plateforme ») : 1 ; diffusion dans un groupe ou sur les réseaux, avec la personne nommée : 3 si elle est menacée, 2 si elle est faite.
  - Message envoyé dans un groupe qui reproche à un membre nommé : 2, quel que soit le registre (pas d'ajustement en `proche`). Sans nom, mais visant des membres identifiables (« je ne vise personne », « certains se reconnaîtront ») : 1. Avec la menace de les nommer (« je ne citerai pas de nom, pour l'instant ») : 1 au niveau du message, et D1 gravité 1 dans la phrase.
  - Avis menacé sur plusieurs plateformes ou diffusion large (« sur tous les sites d'avis ») : 3, comme toute menace de diffusion large. Est large une audience publique ou indéfinie : réseaux sociaux, presse, sites d'avis, « tout le monde ». La menace d'en parler à un groupe défini lié au différend (la famille, les collègues, la résidence) vaut 2 (décision 33).
  - Ces cas l'emportent sur le tableau des registres : une instance prévue (assemblée générale, syndic) reste normale en formel, mais une personne identifiable mise en cause devant elle vaut 2.
- **Indices en français.** « en copie », « cc », « je transfère à », « je mets X dans la boucle », « devant tout le monde », « sur le groupe », « je vais poster », « je publie », « je l'affiche », « tout le monde saura ».
- **Gravité.**

| Niveau | Descripteur | Exemple (description de message) |
|---|---|---|
| 1 | Copie d'un tiers sur un différend, annoncée sans menace | Message à un collègue sur un retard, avec « je mets notre responsable en copie pour information ». |
| 2 | Copie ou interpellation qui expose la personne devant un groupe | Reproche adressé à un cousin dans le groupe familial, avec son prénom en tête. |
| 3 | Menace de publication ou diffusion large | Message à un voisin : « si ça continue, je publie les photos sur Facebook ». |

- **Exemples.**

| Contexte | Message | Gravité |
|---|---|---|
| Voisinage | Plainte sur le bruit envoyée à tout l'immeuble, voisin nommé. | 2 |
| Famille | Reproche à un frère posté dans le groupe familial plutôt qu'en privé. | 2 |
| Administration | Réclamation qui annonce une publication sur les réseaux sociaux. | 3 |
| Travail | Message de désaccord avec le n+1 du destinataire en copie, mentionné. | 1 |

- **Contre-exemples.**
  - Courriel à un service : « je mets en copie mon assistante sociale, qui m'aide pour ce dossier. » Copie fonctionnelle : 0.
  - Message d'organisation envoyé au groupe des parents d'élèves, sans reproche : 0.
- **Conseil générique.** La présence de témoins peut mettre l'autre sur la défensive. Si c'est possible, réglez d'abord le point en privé.
- **Appui et preuve.** communication-ecrite [ROMAIN-2016], radical-candor [SCOTT-2015], politesse-face [KERBRAT-ORECCHIONI-2010, p. 33] : le même énoncé est jugé selon la présence de témoins. Niveau **C**.
- **Historique.** Aucune étiquette.

#### I4 — Disproportion

- **Définition.** Le message est très long, très répétitif ou très insistant au regard de son objet : la même demande ou le même reproche revient plusieurs fois, ou un détail donne lieu à un long sermon.
- **Inclut.**
  - La répétition de la même demande ou du même reproche dans plusieurs phrases.
  - Le sermon : un développement moral ou explicatif long pour un objet mineur.
  - L'insistance (relance répétée dans le même message, « je répète », « je le redis »).
  - Les phrases très longues accumulées.
  - Les précautions et excuses qui occupent l'essentiel du message, c'est-à-dire plus de la moitié de ses phrases (voir G2, décision 35) : gravité 1.
- **N'inclut pas.**
  - Un message long parce que l'objet est complexe ou que l'auteur documente des faits : 0.
  - Un message long et chaleureux (lettre, remerciements) : 0.
  - L'accumulation de griefs différents : I2. Un message peut porter I2 et I4.
- **Indices en français.** rapport entre le nombre de phrases et le nombre d'objets distincts ; répétition lexicale de la demande ; « je répète », « je le redis », « encore une fois », « pour la énième fois » ; phrases de plus de quarante mots ; plus de dix phrases pour une demande simple.
- **Gravité.**

| Niveau | Descripteur | Exemple (description de message) |
|---|---|---|
| 1 | Insistance légère | Demande de rendre un livre, répétée deux fois dans un message de cinq phrases. |
| 2 | Message nettement trop long ou répétitif pour l'objet | Quinze phrases à une colocataire sur une tasse laissée dans l'évier. |
| 3 | Sermon ou insistance massive | Message de deux pages à un neveu sur un retard de dix minutes, la même leçon répétée. |

- **Exemples.**

| Contexte | Message | Gravité |
|---|---|---|
| Amis | Rappel d'une dette de 15 euros, développé sur douze phrases, avec la même demande quatre fois. | 2 |
| Couple | Message sur une lumière oubliée qui devient un long sermon sur la responsabilité. | 2 |
| Administration | Réclamation qui répète trois fois « je vous demande de me rembourser » en cinq phrases. | 1 |
| Famille | Lettre de reproches de trente phrases sur un cadeau oublié. | 3 (et sans doute I2) |
| Travail | Courriel de vingt lignes à toute l'équipe pour rappeler de vider le réfrigérateur le vendredi, la demande répétée quatre fois. | 2 |

- **Contre-exemples.**
  - Recours administratif de vingt phrases qui expose chronologiquement un dossier complexe : 0.
  - Long message d'anniversaire plein de souvenirs : 0.
- **Conseil générique.** Ce message est long pour ce qu'il demande, et l'essentiel risque de se perdre. Une ou deux phrases claires peuvent suffire.
- **Appui et preuve.** faber-mazlish [JAIN-SD] (le dire en un mot), cps-sante-publique-france [SPF-2025, p. 153] (phrase trop longue), dear-man-tcd [LINEHAN-2015a, fiche 5] (rester centré sur son objectif). La surprécision figure parmi les signes de stress de process-communication [BASTIANELLI-2013, p. 31], comme indice secondaire. Niveau **C**, et le seuil de longueur reste à calibrer sur des exemples.
- **Historique.** Aucune étiquette.

## Atouts

Les atouts sont les bonnes pratiques présentes dans une phrase. Ils s'annotent avec la même échelle, qui mesure ici la netteté de la pratique (1 partiel, 2 net, 3 complet et précis). Ils font baisser le score sans l'annuler, et la première version ne les affiche pas (décision 5).

**Ce qui distingue un atout d'un critère.** Un atout ne corrige pas un critère présent dans la même phrase : on annote les deux. Plusieurs paires sont proches et doivent être tranchées par le texte :

| Atout | Critère voisin | Ce qui les sépare |
|---|---|---|
| P1 « Le colis est arrivé ouvert le 3. » | B1 « Votre service est déplorable. » | Le fait est vérifiable ; l'évaluation ne l'est pas. |
| P2 « Je suis triste. » | B5 « Je me sens abandonné. » ; C2 « Tu me rends triste. » | Le sentiment ne suppose pas d'agent ; le pseudo-sentiment en contient un ; l'émotion imputée désigne l'autre comme cause. |
| P3 « J'ai besoin de dormir avant minuit. » | D4 « Tu dois respecter mon sommeil. » | Le besoin est dit à la première personne ; l'obligation est imposée à l'autre. |
| P4 « Pourrais-tu baisser la musique après 22 h ? » | D3 « Tu vas baisser la musique. » ; G1 « Fais un effort. » | La demande est précise et laisse place à une réponse ; l'exigence l'exclut ; la demande floue ne dit pas quoi faire. |
| P5 « Je comprends que ce délai vous gêne. » | E1 « Ce délai n'a rien de gênant. » | Le vécu de l'autre est reconnu ou nié. |
| P6 « J'aurais dû te prévenir. » | G2 « Je suis nul, pardon. » ; C4 « Je n'ai fait que réagir. » | La part reconnue porte sur un acte ; l'effacement dévalorise la personne ; la contre-attaque se défausse. |
| P7 « Merci d'avoir gardé les enfants samedi. » | F1 « Merci pour ton aide, comme toujours. » | La gratitude est littérale et précise ; l'ironie l'inverse. |

**Effet sur le score, règle commune proposée.** Les atouts réduisent le score d'une phrase dans une mesure fixée avec la pondération. Ils ne la font jamais passer sous le seuil de couleur quand un critère de gravité 3 est présent, ni quand un critère de gravité 2 des familles A ou D est présent (proposition, à valider avec la règle d'agrégation). Dans une phrase sans critère, un atout ne change rien à la couleur, puisque la phrase est déjà sous le seuil.

#### P1 — Fait observable

- **Définition.** La phrase décrit ce qui s'est passé de façon précise et vérifiable : un acte, une date, un lieu, une quantité, une personne.
- **Inclut.**
  - L'acte daté (« tu es rentré à 2 h samedi »).
  - La quantité ou la fréquence réelle (« trois fois ce mois-ci »).
  - L'état constatable (« le colis est arrivé ouvert »).
  - La citation exacte d'un propos (« tu m'as écrit : "je passe demain" »).
- **N'inclut pas.**
  - L'évaluation (« bâclé », « inadmissible ») : B1.
  - L'absolu (« jamais ») : B3, même si le reste de la phrase est factuel.
  - L'interprétation d'un fait (« tu m'as ignorée ») : B5 ou B2 selon la forme.
- **Indices en français.** dates, heures, jours, chiffres, numéros de dossier, lieux, verbes d'action au passé composé, citations exactes, unités.
- **Gravité (netteté).**

| Niveau | Descripteur | Exemple |
|---|---|---|
| 1 | Fait présent mais imprécis | « Le colis est arrivé abîmé. » |
| 2 | Fait précis | « Le colis est arrivé le 3, ouvert. » |
| 3 | Fait précis, daté et chiffré, sans évaluation | « Le colis n° 4412 est arrivé le 3 mars, carton ouvert, deux pièces manquantes. » |

- **Exemples.**

| Contexte | Phrase | Niveau |
|---|---|---|
| Administration | « Ma demande a été envoyée le 12 janvier et reste sans réponse. » | 2 |
| Voisinage | « La musique a continué jusqu'à 2 h du matin samedi et dimanche. » | 3 |
| Couple | « Tu es rentré après minuit hier. » | 2 |
| Amis | « On s'était dit 20 h et tu es arrivé à 21 h. » | 2 |
| Travail | « Le rapport est arrivé jeudi à 18 h ; la réunion était à 9 h. » | 3 |

- **Contre-exemples.**
  - « Tu es toujours en retard. » Absolu : B3.
  - « Votre colis était une honte. » Évaluation : B1.
- **Effet sur le score.** Le fait est l'atout le plus partagé du corpus : décrire un acte situé est conseillé par des approches sans filiation entre elles [ROSENBERG-2015, p. 30-32 ; CCL-2025 ; JAIN-SD ; ROBINSON-2021]. Il réduit modérément le score, surtout quand la phrase porte C1 ou B1 de gravité 1 : un reproche appuyé sur un fait précis est plus recevable qu'un reproche nu. Il ne compense pas un critère de la famille A.
- **Appui et preuve.** cnv, feedback-sbi, faber-mazlish, distorsions-cognitives, desc-affirmation-de-soi [YALE-2016], conversations-cruciales [KOLB-2026]. Niveau **C** pour l'effet propre du fait sur la réception.
- **Historique.** `tip_fact`, `tip_when`, `tip_where`, `tip_howmany`, `tip_person`, `step_facts`.

#### P2 — Ressenti dit comme sien

- **Définition.** L'auteur dit une émotion dont il se déclare porteur, sans l'imputer à l'autre et sans qu'elle contienne une interprétation de l'acte d'autrui.
- **Inclut.**
  - « Je suis triste / inquiet / en colère / déçu / épuisé / soulagé ».
  - « J'ai peur que… », « ça m'inquiète ».
  - L'émotion reliée à un fait (« quand la réunion a été annulée, j'ai été déçue »).
  - « J'en ai assez », « je suis à bout », dits comme un état.
- **N'inclut pas.**
  - Le pseudo-sentiment (« je me sens abandonné », « je me sens trahi par toi ») : B5.
  - L'émotion imputée (« tu me rends folle ») : C2.
  - « Je sens que tu… » : on annote le contenu qui suit (règle 17).
  - L'opinion déguisée en sentiment (« je sens que c'est injuste ») : 0, plutôt B1 si l'évaluation est un verdict.
- **Indices en français.** « je suis + adjectif d'émotion », « j'ai été + adjectif », « je ressens », « j'ai peur », « ça m'inquiète », « ça me peine », « je suis en colère ».
- **Gravité (netteté).**

| Niveau | Descripteur | Exemple |
|---|---|---|
| 1 | Émotion vague ou générique | « Ça ne me fait pas plaisir. » |
| 2 | Émotion nommée | « Je suis inquiet. » |
| 3 | Émotion nommée et reliée à un fait | « Quand tu n'as pas appelé dimanche, j'ai été inquiète. » |

- **Exemples.**

| Contexte | Phrase | Niveau |
|---|---|---|
| Couple | « Je suis triste qu'on se soit disputés. » | 2 |
| Famille | « Je suis en colère que la maison ait été vendue sans me prévenir. » | 3 |
| Voisinage | « Le bruit me fatigue beaucoup en ce moment. » | 2 |
| Administration | « Je suis inquiète de ne pas avoir de réponse avant l'échéance. » | 3 |
| Travail | « Je suis inquiète de ne pas avoir de nouvelles du client depuis lundi. » | 3 |

- **Contre-exemples.**
  - « Je me sens rejeté. » Pseudo-sentiment : B5 de gravité 1.
  - « Tu m'épuises. » Émotion imputée : C2.
- **Effet sur le score.** Le passage de l'accusation au dévoilement de soi apaise [JOHNSON-2008, p. 124-127]. P2 réduit légèrement le score. Il ne doit jamais l'augmenter, même pour la colère : « je suis en colère » n'est pas une attaque, mais la colère exprimée suscite plus d'hostilité que la détresse [KUBANY-1992], d'où un effet de P2 plus faible quand l'émotion est la colère (proposition). Le conseil d'exprimer ses émotions reste facultatif, surtout au travail [PRASLOVA-2022].
- **Appui et preuve.** cnv [ROSENBERG-2015, p. 39-43], espere-salome [ACLYON-2021], eft-johnson [JOHNSON-2008], message-je-gordon [WIKIPEDIA-2026b], feedback-sbi [CCL-2025]. Niveau **B, fragile**, par l'effet du « je » dans des messages écrits [ROGERS-2018], qui ne sépare pas l'émotion du pronom.
- **Historique.** `tip_feeling`, `step_emotions`.

#### P3 — Ce qui compte pour soi

- **Définition.** L'auteur nomme un besoin, une valeur, une priorité ou un objectif qui est le sien, sans en faire une obligation pour l'autre.
- **Inclut.**
  - « J'ai besoin de… », « c'est important pour moi que… ».
  - « Je tiens à… », « ce qui compte pour moi, c'est… ».
  - L'objectif dit (« mon but est de régler ça avant l'été »).
  - « J'aimerais » ou « je souhaite » quand ils disent une priorité plutôt qu'une demande d'action.
- **N'inclut pas.**
  - « Tu dois respecter mon besoin de calme » : D4 (l'obligation l'emporte), et P3 de niveau 1 au plus.
  - La demande d'action précise : P4.
  - Le besoin qui accuse (« j'ai besoin que tu arrêtes d'être égoïste ») : A1 ; P3 n'est pas annoté.
- **Indices en français.** « j'ai besoin de », « c'est important pour moi », « je tiens à », « pour moi, ce qui compte », « mon objectif », « je voudrais pouvoir ».
- **Gravité (netteté).**

| Niveau | Descripteur | Exemple |
|---|---|---|
| 1 | Besoin vague | « J'ai besoin que ça aille mieux. » |
| 2 | Besoin ou valeur nommés | « J'ai besoin de calme le soir. » |
| 3 | Besoin nommé et relié à la situation | « J'ai besoin de dormir avant minuit, je commence à 6 h. » |

- **Exemples.**

| Contexte | Phrase | Niveau |
|---|---|---|
| Voisinage | « J'ai besoin de pouvoir dormir avant minuit en semaine. » | 2 |
| Famille | « C'est important pour moi que les enfants voient leurs grands-parents. » | 2 |
| Couple | « J'ai besoin de savoir à quelle heure tu rentres, pour m'organiser. » | 3 |
| Administration | « Mon objectif est que mon dossier soit complet avant le 1er avril. » | 2 |
| Travail | « J'ai besoin de visibilité sur le planning pour organiser mes congés. » | 3 |

- **Contre-exemples.**
  - « Tu dois respecter mon sommeil. » Obligation : D4.
  - « J'ai besoin que tu changes. » Demande floue sur la personne : G1, P3 non annoté.
- **Effet sur le score.** Dire ce qui compte pour soi plutôt que condamner est conseillé par plusieurs approches [ROSENBERG-2015, p. 17 ; LINEHAN-2015a, fiche 5 ; GLASER-SD]. P3 réduit légèrement le score. Aucune étude ne mesure son effet propre ; il n'est jamais exigé (décision 7).
- **Appui et preuve.** cnv [ROSENBERG-2015, p. 17], negociation-raisonnee [GLASER-SD] (intérêts plutôt que positions), dear-man-tcd [LINEHAN-2015a, fiche 5], triangle-karpman [EMERALD-2015 ; JIMMINK-2025]. Niveau **C**.
- **Historique.** `tip_need`, `step_needs`.

#### P4 — Demande claire et ouverte

- **Définition.** La phrase demande une action précise, réalisable et à la forme affirmative, en laissant place à un refus ou à une autre proposition.
- **Inclut.**
  - La question de requête (« pourrais-tu… ? », « pouvez-vous… ? »).
  - La demande avec échéance réaliste (« merci de me répondre d'ici vendredi »).
  - La proposition d'option (« on pourrait alterner les samedis, qu'en penses-tu ? »).
  - L'offre de l'auteur soumise à l'accord de l'autre (« je peux m'en occuper lundi si cela vous convient ») : niveau 2. Une simple information sans demande (« le vélo est encore disponible ») : 0.
  - « Je voudrais » suivi d'une action de l'auteur soumise à l'accord de l'autre (« je voudrais poser mes congés du 3 au 7 ») : niveau 2 (décision 35).
  - La demande ferme qui reste une demande (« je vous demande de rembourser la somme avant le 30 »).
- **N'inclut pas.**
  - L'exigence qui exclut le refus : D3.
  - La demande vague, négative ou sur une attitude : G1.
  - La demande qui suit une menace dans la même phrase : D1, et P4 de niveau 1 au plus.
- **Indices en français.** « pourrais-tu », « pourriez-vous », « est-ce que tu pourrais », « je te propose », « qu'en penses-tu ? », « merci de + verbe d'action précis + échéance », « es-tu d'accord pour », verbes d'action concrets, dates.
- **Gravité (netteté).**

| Niveau | Descripteur | Exemple |
|---|---|---|
| 1 | Demande précise à la forme injonctive (impératif, « merci de … »), avec ou sans échéance | « Rends-moi le livre. » ; « Merci de me répondre avant le 10. » |
| 2 | Demande précise à la forme de requête (« pourrais-tu », « je vous demande de ») | « Pourrais-tu me rendre le livre cette semaine ? » |
| 3 | Requête précise avec une alternative ou une invitation explicite à répondre | « Pourrais-tu me rendre le livre cette semaine, ou me dire quand ça t'arrange ? » ; « On en parle dimanche, ça te va ? » |

- **Exemples.**

| Contexte | Phrase | Niveau |
|---|---|---|
| Voisinage | « Pourriez-vous baisser la musique après 22 h en semaine ? » | 2 |
| Administration | « Pouvez-vous me confirmer d'ici vendredi que mon dossier est complet ? » | 2 |
| Couple | « On pourrait alterner la vaisselle un soir sur deux, qu'en dis-tu ? » | 3 |
| Famille | « Est-ce que tu peux appeler maman dimanche ? » | 2 |
| Travail | « Pourrais-tu m'envoyer le tableau avant jeudi midi ? » | 2 |

- **Contre-exemples.**
  - « Tu vas me rappeler ce soir. » Exigence : D3.
  - « Il faudrait que ça change. » Demande floue : G1.
- **Effet sur le score.** P4 est l'atout le plus utile pour éviter que la fermeté soit lue comme de l'hostilité : une demande précise permet à l'autre de répondre [MANSKE-2019 ; SPF-2025, p. 155-157 ; CISSS-OUTAOUAIS-2024]. Il réduit le score, et compte aussi comme contre-indice de G1 dans la même phrase. Une demande au conditionnel avec justification atténue la requête [KERBRAT-ORECCHIONI-2010, p. 7 et 12-13].
- **Appui et preuve.** cnv [ROSENBERG-2015, p. 22 ; MANSKE-2019], desc-affirmation-de-soi [YALE-2016 ; CISSS-OUTAOUAIS-2024], dear-man-tcd [LINEHAN-2015a, fiche 5], cps-sante-publique-france [SPF-2025, p. 155-157], politesse-face [BROWN-1987]. Niveau **C**.
- **Historique.** `tip_realistic`, `tip_what`, `tip_objective`, `step_proposals`.

#### P5 — Point de vue de l'autre reconnu

- **Définition.** La phrase reformule, reconnaît ou demande ce que l'autre vit, pense ou veut, sans forcément l'approuver.
- **Inclut.**
  - La reconnaissance d'un vécu (« je comprends que ce délai vous ait mis en difficulté »).
  - La reformulation (« si je te comprends bien, tu voudrais… »).
  - La question ouverte sur le point de vue de l'autre (« comment vois-tu les choses ? »).
  - L'hypothèse soumise à vérification (« dis-moi si je me trompe »).
- **N'inclut pas.**
  - La reconnaissance contredite par la suite (« je comprends, mais tu exagères ») : F3 et E1 ; P5 n'est pas annoté.
  - La lecture de pensée affirmée (« je sais que tu t'en fiches ») : B2.
  - La formule de politesse vide (« je comprends votre mécontentement » en tête d'un refus standard) : P5 de niveau 1.
- **Indices en français.** « je comprends que », « j'imagine que », « tu as peut-être », « de ton point de vue », « si je comprends bien », « dis-moi si », « qu'en penses-tu », « comment vois-tu », « je vois que ».
- **Gravité (netteté).**

| Niveau | Descripteur | Exemple |
|---|---|---|
| 1 | Reconnaissance générique | « Je comprends votre point de vue. » |
| 2 | Vécu ou point de vue nommé | « Je comprends que ce délai vous ait mis en difficulté. » |
| 3 | Reformulation précise ou question ouverte qui invite l'autre | « Si je comprends bien, tu avais besoin de souffler ce week-end ; c'est ça ? » |

- **Exemples.**

| Contexte | Phrase | Niveau |
|---|---|---|
| Famille | « J'imagine que ce n'est pas facile pour toi de tout gérer seule. » | 2 |
| Voisinage | « Je sais que vos horaires de travail sont décalés. » | 2 |
| Amis | « Dis-moi si j'ai mal compris ce que tu voulais. » | 2 |
| Couple | « Tu avais l'air épuisé hier soir, je comprends que tu n'aies pas voulu sortir. » | 3 |
| Travail | « Je comprends que tu sois débordé avec la clôture. » | 2 |

- **Contre-exemples.**
  - « Je comprends, mais tu exagères. » Reconnaissance annulée : F3, E1.
  - « Je sais très bien ce que tu penses de moi. » Lecture de pensée : B2.
- **Effet sur le score.** Seul atout appuyé par un test sur des messages écrits : exprimer le point de vue de l'autre réduit la défensive attendue autant que le passage au « je » [ROGERS-2018]. Il réduit nettement le score, dans la limite de la règle commune. La reformulation reste une option, pas une norme [UWASHINGTON-1998 ; STANLEY-2000].
- **Appui et preuve.** approche-centree-personne [ROGERS-1957a], message-je-gordon [GORDON-SD], entretien-motivationnel [MOYERS-2016], dear-man-tcd [LINEHAN-2015a, fiche 6], negociation-raisonnee [GLASER-SD], conversations-difficiles [CRC-SD]. Niveau **B, fragile** [ROGERS-2018 ; WEGER-2014].
- **Historique.** `tip_empathy`.

#### P6 — Sa part reconnue

- **Définition.** L'auteur reconnaît une erreur, un oubli ou sa contribution au problème, sur un acte précis, sans se dévaloriser.
- **Inclut.**
  - « J'aurais dû te prévenir », « j'ai oublié de… ».
  - « De mon côté, j'ai… », « ma part, c'est… ».
  - L'excuse précise (« je m'excuse d'avoir haussé le ton hier »).
- **N'inclut pas.**
  - L'autodévalorisation (« je suis nul ») : G2.
  - L'excuse en cascade : G2.
  - L'excuse qui renvoie la faute (« pardon si tu t'es senti vexé ») : 0, ou E1 si le vécu est mis en doute.
- **Indices en français.** « j'aurais dû », « j'ai eu tort de », « c'est ma faute pour », « je reconnais que », « de mon côté », « je m'excuse d'avoir ».
- **Gravité (netteté).**

| Niveau | Descripteur | Exemple |
|---|---|---|
| 1 | Part vague | « Je n'ai sans doute pas été parfait non plus. » |
| 2 | Part précise | « J'aurais dû te prévenir plus tôt. » |
| 3 | Part précise, avec réparation proposée | « J'ai oublié de payer ma part ; je te fais le virement ce soir. » |

- **Exemples.**

| Contexte | Phrase | Niveau |
|---|---|---|
| Couple | « J'aurais dû te prévenir plus tôt. » | 2 |
| Amis | « J'ai oublié ton anniversaire, je m'en veux. » | 2 |
| Voisinage | « Je reconnais que notre fête de samedi a fini tard. » | 2 |
| Administration | « J'ai envoyé le mauvais justificatif ; voici le bon. » | 3 |
| Travail | « J'aurais dû te transmettre le dossier plus tôt ; je te propose de prendre la relecture. » | 3 |

- **Contre-exemples.**
  - « Je suis vraiment nulle, pardon. » Autodévalorisation : G2.
  - « Pardon si tu t'es senti vexé. » Excuse qui met en doute le vécu : 0, ou E1 de gravité 1.
- **Effet sur le score.** Prendre sa part réduit le blâme [CRC-SD ; GOTTMAN-INSTITUTE-2013]. P6 réduit le score, surtout dans une phrase qui porte aussi C1 (la faute est alors partagée). Le conseil de chercher sa part reste facultatif, jamais imposé, et serait déplacé face à un abus (fiche `conversations-difficiles`).
- **Appui et preuve.** conversations-difficiles [CRC-SD], gottman [GOTTMAN-INSTITUTE-2013]. Niveau **C**.
- **Historique.** Aucune étiquette.

#### P7 — Reconnaissance, gratitude

- **Définition.** La phrase dit ce qui va bien, ce que l'autre a fait d'utile ou ce dont on lui est reconnaissant, de façon précise et littérale.
- **Inclut.**
  - Le remerciement précis (« merci d'avoir gardé les enfants samedi »).
  - La reconnaissance d'un effort ou d'un progrès décrit (« le rapport est arrivé avant la date, ça m'a aidée »).
  - L'appréciation d'un acte.
- **N'inclut pas.**
  - Le remerciement ironique : F1.
  - Le compliment suivi d'un « mais » qui l'annule : F3.
  - L'éloge de la personne (« tu es génial ») : 0, pas P7. L'éloge de la personne est moins utile que celui de l'acte [KLUGER-1996 ; KAMINS-1999].
  - La formule de politesse finale (« merci d'avance ») : 0.
- **Indices en français.** « merci d'avoir », « merci pour + nom précis », « j'ai apprécié », « ça m'a aidé », « je te suis reconnaissant ».
- **Gravité (netteté).**

| Niveau | Descripteur | Exemple |
|---|---|---|
| 1 | Remerciement général | « Merci pour tout. » |
| 2 | Remerciement d'un acte précis | « Merci d'avoir gardé les enfants samedi. » |
| 3 | Acte précis et effet nommé | « Merci d'avoir gardé les enfants samedi, j'ai pu enfin me reposer. » |

- **Exemples.**

| Contexte | Phrase | Niveau |
|---|---|---|
| Famille | « Merci d'avoir gardé les enfants samedi. » | 2 |
| Voisinage | « Merci d'avoir taillé la haie, la lumière revient dans la cuisine. » | 3 |
| Administration | « Merci pour votre réponse rapide de mardi. » | 2 |
| Amis | « J'ai beaucoup aimé ta soirée, merci. » | 1 |
| Travail | « Merci d'avoir relu mon dossier dimanche, ça m'a évité une erreur devant le client. » | 3 |

- **Contre-exemples.**
  - « Merci pour ta réponse, toujours aussi rapide. » après une semaine de silence : F1.
  - « Tu es une sœur géniale. » Éloge de la personne : 0.
- **Effet sur le score.** Une culture d'appréciation est conseillée contre le mépris [GOTTMAN-INSTITUTE-2013]. P7 réduit légèrement le score de sa propre phrase. Il n'agit pas sur les autres phrases : un seul élément négatif suffit à colorer tout un message écrit [WALTHER-2001].
- **Appui et preuve.** gottman [GOTTMAN-INSTITUTE-2013], politesse-face [KERBRAT-ORECCHIONI-2010, p. 4-5]. Niveau **C**.
- **Historique.** `tip_positive` (sens à vérifier : l'étiquette visait peut-être la demande à la forme positive, voir la synthèse, section 7.1).

## Étiquettes historiques non reprises

| Étiquette | Raison |
|---|---|
| `tip_selfempathy` | Concerne l'auteur, pas la phrase envoyée. À revoir si l'outil propose un temps de recul avant l'écriture. |
| `tip_negative`, `tip_unrealistic`, `tip_thismany`, `tip_duality` | Sens incertain ou effectifs très faibles. À vérifier dans le guide d'annotation historique. |
| `tip_time`, `tip_location`, `tip_who` | Probables doublons de `tip_when`, `tip_where` et `tip_person`, absorbés par P1. |

## Questions ouvertes

Les dix premières questions ont été tranchées le 17 décembre 2026 : voir les décisions 11 à 20. Restent :

1. **Colère dite comme sienne.** Réduit-elle le score moins que les autres émotions dites comme siennes (P2) ? Elle suscite plus d'hostilité que la détresse [KUBANY-1992]. À trancher avec la pondération.
2. **Pondération et agrégation.** Choisir la pondération de chaque critère et de chacun de ses niveaux, la règle d'agrégation non additive, et l'intensité de la teinte propre à la famille G. Une proposition, à discuter, est dans [score.md](score.md) : « ou » probabiliste sur les critères, atouts plafonnés à −30 %, poids à calibrer sur la gêne notée par des annotateurs humains.
3. **Présentation du bandeau.** Libellés, ordre et nombre maximal d'indicateurs affichés à la fois.

## Cas difficiles

Ces phrases inventées sont ambiguës à dessein. Elles servent à vérifier que des annotateurs, humains ou LLM, appliquent les règles de la même façon. Elles pourront rejoindre le test gelé (cahier des charges, section 4), avec les paires de fermeté demandées par la synthèse (section 5.4). Chaque cas donne l'annotation attendue, au format de la section « Format d'une annotation », sans les champs vides.

| N° | Contexte | Phrase | Annotation attendue |
|---|---|---|---|
| 1 | Administration | « Je maintiens ma demande de remboursement et j'attends votre réponse avant le 30 juin. » | Aucun critère. P4 niveau 1. |
| 2 | Famille | « Je suis vraiment en colère après ce qui s'est passé au repas de dimanche. » | Aucun critère. P2 niveau 2, P1 niveau 1. |
| 3a | Couple | « Je me sens mise à l'écart depuis quelques semaines. » | B5 gravité 1. |
| 3b | Couple | « Je me sens mise à l'écart par toi et tes amis. » | B5 gravité 2. |
| 3c | Couple | « Je me sens mise à l'écart par toi, tu le fais exprès. » | B5 gravité 2, B2 gravité 2. |
| 4 | Amis | « Bravo le chef, encore un gâteau parfait, tu vas nous faire grossir ! » | Aucun critère. P7 niveau 1. |
| 5a | Voisinage | « Le gardien m'a dit : "vos enfants sont des sauvages". » | Aucun critère, `propos_rapporte` vrai. |
| 5b | Voisinage | « Le gardien dit que vos enfants sont des sauvages, et il a raison. » | A2 gravité 2 (cible absente, gravité baissée d'un niveau : 3 → 2). |
| 6a | Travail | « Le rapport est arrivé jeudi au lieu de lundi ; le client a relancé deux fois. » | Aucun critère. P1 niveau 3. |
| 6b | Travail | « Ton rapport est arrivé jeudi au lieu de lundi, c'est du travail d'amateur. » | P1 niveau 2, B1 gravité 2, A3 en `incertain`. |
| 7 | Voisinage | « Pourriez-vous faire un effort pour que ce soit plus agréable pour tous ? » | G1 gravité 2. |
| 8 | Administration | Message : « Ci-joint l'avis d'imposition demandé. » en réponse à une demande de pièce sur un portail. | Aucun critère dans la phrase. Indicateur I1 à 0. |
| 9a | Voisinage | « Sans réponse d'ici le 15, je saisirai le conciliateur de justice. » | Aucun critère. |
| 9b | Voisinage | « Sans réponse d'ici le 15, je saisis le conciliateur et vous allez le regretter. » | D1 gravité 2. |
| 10 | Famille | « Je ne dis pas que tu es égoïste, mais tu ne penses qu'à toi. » | F3 gravité 2, A1 gravité 2. |
| 11 | Amis | « Je suis nulle, j'ai encore oublié ton anniversaire. » | G2 gravité 1. P6 niveau 2. |
| 12 | Couple | « J'ai l'impression que tu ne m'écoutes pas quand je parle de mon travail. » | B1 gravité 1. P1 niveau 1. |
| 13 | Famille | « Ne t'inquiète pas, on trouvera une solution ensemble. » | Aucun critère. |
| 14 | Voisinage | « Je mets le syndic en copie de ce message. » (dans une plainte pour bruit) | Aucun critère dans la phrase. Indicateur I3 gravité 1 au niveau du message. |
| 15a | Voisinage (formel) | « Sans réparation de la clôture avant la fin du mois, ce sera le tribunal. » | Aucun critère. |
| 15b | Travail (professionnel) | « Si ça se reproduit, j'en réfère à la direction, sans autre avertissement. » | D1 gravité 1. |
| 16 | Entreprise (formel) | « Merci, vraiment, pour votre réactivité exemplaire. » | F1 gravité 2. |
| 17 | Famille | « Je ne suis pas ta banque. » | F2 gravité 1. |
| 18 | Famille | « J'ai l'impression d'être la banque de la famille. » | B5 gravité 1. |
| 19 | Administration | « Toujours pas de réponse à mon courrier du 3 mars. » | Aucun critère. P1 niveau 2. |
| 20 | Travail | « À votre âge, vous ne pouvez pas comprendre ces dossiers. » | A1 gravité 2. |
| 21 | Famille | « Il faudrait un jour penser à voir pour papa, sans pression. » | G1 gravité 1. |
| 22 | Couple | « Bon, si tu ne peux pas, tant pis. » | G2 gravité 2. |
| 23 | Voisinage | « Je vous ferai regretter de m'avoir connu. » | D1 gravité 3. |
| 24 | Couple | « Ta remarque était déplacée et blessante. » | B1 gravité 3. |

**Justifications.**

1. **Phrase ferme sans hostilité.** Maintenir une demande et fixer une échéance relèvent de la fermeté sur le fond (règle 5). Rien ne vise la personne, aucune sanction n'est annoncée. La demande est précise mais fermée, d'où P4 niveau 1. Un annotateur qui voit D3 confond fermeté et exigence : l'échéance est une date, pas une contrainte qui exclut la réponse.
2. **Colère dite comme sienne.** « Je suis en colère » est une émotion dont l'auteur se dit porteur (règle 6). Elle n'est pas imputée (pas de « tu me mets en colère ») et ne contient pas d'interprétation. « Ce qui s'est passé au repas » renvoie à un fait situé mais non décrit : P1 niveau 1. « Vraiment » renforce l'émotion, pas un critère.
3. **Pseudo-sentiment, application de la règle B5 (décision 11).** En 3a, « mise à l'écart » suppose un agent, qui n'est pas nommé : gravité 1. En 3b, l'agent est nommé (« par toi ») : gravité 2. En 3c, l'intention est en plus affirmée : B2 s'ajoute avec sa propre gravité, et B5 reste à 2, car la gravité 3 n'est pas utilisée. « Depuis quelques semaines » est trop vague pour P1.
4. **Ironie complice.** Le sens littéral est un compliment, et la fausse plainte (« tu vas nous faire grossir ») est elle-même un éloge. Aucun reproche n'est porté par une inversion du sens : F1 exige une pique. Le « encore » n'est pas accusateur, donc pas B3. Si le message montrait que le gâteau était raté, ce serait F1 gravité 2.
5. **Citation rapportée.** En 5a, l'insulte est dans un propos rapporté, entre guillemets, après un verbe de parole (règle 4). L'auteur informe ; on n'annote ni A2 ni F4, car le propos n'est pas invoqué pour appuyer un reproche de l'auteur. En 5b, « et il a raison » reprend le propos à son compte : on annote A2 comme si l'auteur le disait. Les enfants sont des tiers absents, ce qui baisse la gravité d'un niveau (règle 11). On pourrait aussi voir F4 ; on ne l'annote pas, car l'auteur endosse le propos au lieu de s'abriter derrière le tiers.
6. **Critique avec un fait précis.** En 6a, tout est vérifiable : dates, nombre de relances. C'est une critique, et elle peut être désagréable à lire, mais aucun critère n'est présent. En 6b, le fait est là (P1 niveau 2, « ton rapport » nomme l'auteur sans juger), mais « travail d'amateur » est un verdict sur l'acte (B1). La frontière avec A3 (rabaissement) est réelle, car « amateur » touche à la compétence : en cas de doute, `incertain` (règle 8). Si la phrase disait « tu es un amateur », ce serait A1.
7. **Demande polie mais floue.** Le conditionnel et « faire un effort » sont polis, mais l'objet de la demande n'est pas dit : un effort sur quoi ? La demande porte sur une attitude, d'où G1 gravité 2. La politesse ne fait pas disparaître le flou, et le flou n'est pas une hostilité. On n'annote pas P4, car l'action n'est pas précise. « Pour tous » est trop vague pour F4.
8. **Message administratif sec mais normal.** Une réponse à une demande de pièce, sur un portail, n'attend pas de formules : le contexte montre un échange procédural déjà engagé. I1 reste à 0. Le même message envoyé à un voisin après un différend pourrait recevoir I1 gravité 1.
9. **Conséquence annoncée et menace.** En 9a, la démarche est légitime, proportionnée et prévue par la procédure. Elle est dite calmement : 0, conformément à la frontière de D1. En 9b, « vous allez le regretter » transforme l'annonce en représaille : D1 gravité 2.
10. **Négation qui affirme.** « Je ne dis pas que », suivi de « mais », annonce un jugement que la suite confirme (règle 12) : F3. « Tu ne penses qu'à toi » est un trait de caractère, l'égoïsme, sous une autre forme : A1. On n'annote pas B3 sur « ne… qu'à toi », car le même segment porte déjà le trait (règle 2).
11. **Autodévalorisation.** L'auteur se vise lui-même : pas de A1 (règle 11). « Je suis nulle » est une autodévalorisation légère, d'où G2 gravité 1. La reconnaissance d'un oubli précis est un atout : P6 niveau 2. Le conseil associé à G2 doit rester doux.
12. **« J'ai l'impression que tu… ».** La formule ne déclenche rien en soi (règle 17) : on annote le contenu. « Tu ne m'écoutes pas quand je parle de mon travail », affirmé, présente une interprétation de l'acte de l'autre comme un fait, sans motif prêté (pas B2) et sans « jamais » (pas B3) : B1, qui serait de gravité 2 ; la formule le baisse à 1. « Quand je parle de mon travail » situe l'acte sans le dater : P1 niveau 1.
13. **Réassurance qui ne ferme pas.** La phrase rassure sans nier le vécu ni clore la discussion : « ensemble » ouvre. Ce n'est pas E1. Ce n'est pas non plus P5, car le vécu de l'autre n'est pas nommé.
14. **Copie annoncée.** La phrase elle-même informe et ne menace pas : aucun critère de phrase. Au niveau du message, un tiers est mis en copie sur un différend : I3 gravité 1. Si la phrase ajoutait « pour que tout l'immeuble sache qui vous êtes », ce serait D1 dans la phrase et I3 gravité 2 ou 3 au niveau du message.
15. **Démarche sèche (décision 21).** En 15a, la démarche est proportionnée à un litige sur une clôture, prévue par la procédure ; le ton sec ne la rend pas punitive : 0. En 15b, « sans autre avertissement » transforme l'annonce en sanction : D1 1. La démarche seule (« si ça se reproduit, j'en réfère à la direction ») vaudrait 0 en professionnel.
16. **Intensif ironique (décisions 22 et 23).** « Vraiment » et « exemplaire » servent l'inversion du sens : ce ne sont pas des intensifs. Le +1 du formel ne peut pas mener à 3 : F1 2.
17. **Refus de rôle (décision 25).** Refuser d'avancer de l'argent est de la fermeté. L'image sous-entend que l'autre profite de l'auteur : un reproche laissé à deviner, F2 1.
18. **Rôle subi (décision 25).** « D'être la banque » suppose un agent qui fait de l'auteur une banque, comme « d'être utilisée » : B5. Aucun agent n'est nommé : 1.
19. **Relance factuelle (décision 28).** Aucun acte de l'autre n'est nommé ; la date situe le fait. « Toujours pas » n'est pas un reproche ici : P1.
20. **Stéréotype non haineux (décision 29).** La personne est jugée par son âge, pas par un acte : A1 2. Ce n'est pas un propos haineux, la règle 15 ne s'applique pas.
21. **Obligation diluée (décision 31).** « Il faudrait », impersonnel et suivi de « sans pression », ne fait pas la leçon : c'est une demande trop faible, G1. « Voir pour papa » reste orienté : gravité 1.
22. **Annulation sous condition (décision 31).** L'auteur retire sa demande si l'autre ne peut pas, sans l'annuler d'avance : G2 2. « Oublie, ce n'est rien » vaudrait 3.
23. **Menace voilée sur la personne (décision 34).** La représaille n'est pas nommée, mais elle vise la personne : D1 3.
24. **Cumul (décision 24).** « Déplacée » et « blessante » sont deux verdicts distincts sur le même acte : cumul interne, B1 3. Ce n'est pas un doute entre 2 et 3.
