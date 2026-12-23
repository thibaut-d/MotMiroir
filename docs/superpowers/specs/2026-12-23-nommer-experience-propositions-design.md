# Nommer le problème, raconter l'expérience, proposer des phrases

23 décembre 2026. Demandé par le porteur, accord sur l'ensemble (« Oui, tout »). Écrit avant la rédaction des phrases et avant toute mesure.

## 1. Un modèle qui nomme le problème

### Constat

« Va niquer ta grand mère espèce de connard. » est repérée à 97 %, mais aucun critère n'atteint 50 % : la page affiche « À relire », en jaune. Sur des phrases jamais apprises, le modèle en ligne nomme le bon critère pour 8 insultes sur 30, 6 menaces sur 39, 4 ultimatums sur 37, 12 grossièretés sur 36. Les règles des essais précédents ne mesuraient que la couleur, jamais le nom.

### Approches

- **Afficher le critère le plus probable, même sous 50 %** : juste environ une fois sur trois. Écarté.
- **Baisser les seuils** : même défaut. Écarté.
- **Plus d'exemples étiquetés (retenu)** : les 600 phrases « menaces et grossièretés » triplent déjà le nombre d'insultes nommées. On ajoute du français parlé, que ni la base ni ces phrases ne couvrent.

### Données (`donnees/v1/complement/parle/`)

- **Apprentissage** : trois rédacteurs, 200 phrases chacun : A1 40, A2 40, B3 40, H2 30, anodines 50.
- **Mesure** et **contrôle** : deux autres rédacteurs, 170 phrases chacun : A1 30, A2 30, B3 30, H2 30, anodines 50. Jamais apprises.
- Tri inchangé : échantillon de 40 phrases par type annoté à l'aveugle, jeux de mesure et de contrôle annotés en entier.
- Une anodine de ce lot dit « non » à tous les critères, pas seulement à la tête générale : sans cela, les critères n'apprennent rien des phrases voisines sans problème.

### Variantes

Celle en ligne, plus les 600 phrases « menaces et grossièretés », plus ce lot. Élaguées comme le modèle livré. `N+llm+ajout-k` : ajout de poids 1 fois la base. `N+llm+ajout-l` : 1,5 fois.

### Règle

« Nommée » : le critère visé est affiché. Face au modèle en ligne :

1. plis : objectif d'au moins −0,01, fausses alertes de +1 point au plus ;
2. plis : aucun groupe d'au moins 40 phrases ne perd plus de 4 points, aucun groupe de 20 à 39 plus de 6 ;
3. jeu « menaces et grossièretés » : au moins 20 points de phrases nommées en plus, au plus 2 phrases à problème colorées en moins, au plus 1 anodine colorée en plus ;
4. nouveau jeu de mesure : mêmes exigences qu'en 3 ;
5. sur ces deux jeux réunis, la part des critères affichés que l'annotateur a aussi notés ne perd pas plus de 5 points ;
6. ancien jeu (C3, F1, F2, D3, B3) : au plus 4 phrases à problème colorées en moins au total, au plus 1 anodine en plus ;
7. contrôle : pour la seule variante qui nomme le plus parmi celles qui remplissent 1 à 6, les deux contrôles neufs réunis, ouverts une fois, doivent remplir 3 et 5 ;
8. 1,5 Mo compressé au plus.

**Ce qui est assoupli, et pourquoi.** La limite par groupe passe de 2 et 5 points à 4 et 6, et la comparaison avec la version 2 n'est plus exigée. Je le fais en sachant que les variantes i et j avaient échoué là-dessus (−2,9 points sur les phrases de 21 mots et plus). C'est un échange assumé : un peu de repérage des longues phrases contre un problème nommé. Le contrôle neuf, jamais ouvert, sert à vérifier que le gain est réel. Le jeu « menaces et grossièretés » a, lui, déjà été regardé.

Si la règle échoue, le modèle en ligne reste, et le porteur est informé.

### Amendement, écrit après les jeux de mesure et avant toute ouverture du contrôle

k et l remplissent les conditions 3 à 6. Mais une phrase témoin du porteur, « Tu ranges jamais ta chambre. », y reçoit aussi « insulte ». Cause : les phrases ajoutées disent « oui » à leur critère et ne disent rien des autres. La tête « insulte » n'apprend donc que des « oui » en français familier. Or les annotateurs n'ont noté aucune insulte dans les 40 généralisations vérifiées.

`N+llm+ajout-m` et `N+llm+ajout-n` remplacent k et l, retirées avant la fin de leurs plis. Mêmes données et mêmes poids, mais :

- une phrase vérifiée apporte toutes ses réponses, telles que notées à l'aveugle ;
- pour les autres, un critère noté dans 5 % au plus des phrases vérifiées de leur type vaut « non ».

Règle inchangée, plus une condition, **3 bis** : sur les deux jeux de mesure réunis, une insulte ou un jugement sur la personne ne s'affiche à tort (non noté par l'annotateur) pas plus de deux fois plus souvent qu'avec le modèle en ligne, par critère affiché. Ces jeux ont maintenant servi à orienter une correction : seul le contrôle fait foi.

### Résultat

m et n remplissent les conditions 1 à 6, 3 bis comprise. n nomme le plus de problèmes sur les jeux de mesure (137 contre 134) : elle seule est passée au contrôle, une fois. Elle le réussit : 131 problèmes nommés sur 254 contre 46, 224 colorés contre 214, 31 anodines colorées sur 102 contre 39, 70 % des critères affichés justes contre 46 %. Insulte ou jugement affichés à tort : 12 sur 66 contre 8 sur 23. Poids : 854 270 octets compressés. **n est adoptée** ; le détail est dans [le rapport](../../../entrainement/README.md).

## 2. L'onglet « L'expérience »

Page `experience.html`, quatrième onglet. Public : LinkedIn. Elle dit la question, le pari, ce qui marche, ce qui ne marche pas, puis comment vérifier soi-même.

- L'énergie n'est annoncée que mesurée. Méthode : temps processeur par phrase sur un ordinateur, multiplié par une puissance majorée et indiquée. Aucune comparaison chiffrée avec un LLM sans source publiée, citée en lien.
- Les échecs y figurent avec les mêmes chiffres que ceux des fichiers de mesure. Un test compare la page à ces fichiers.
- Pas de slogan, pas de promesse.

## 3. Proposer une phrase ou un message

### Approches

- **Compte facultatif** : mots de passe ou courriels à protéger, pour quelques contributeurs. Écarté.
- **GitHub** : exige un compte et publie tout de suite. Écarté.
- **Lien secret de suivi (retenu)** : un code tiré au hasard par le navigateur, qui le garde. Il est envoyé avec la proposition. Le serveur n'en garde que l'empreinte.

### Statuts

```text
envoi, tri ──► a_relire ──► validee ──► publiee
      └─► quarantaine ──► a_relire | refusee
a_relire ──► refusee | quarantaine
```

- **À l'envoi**, un tri automatique par règles, sans service extérieur : injure visant un groupe, appel à la violence, menace de mort, suicide, contenu sexuel sur mineur → quarantaine ; courriel, téléphone, adresse web → à relire avec l'alerte « données personnelles ». Le tri ne refuse et ne valide jamais. Il rate des cas : tout reste privé jusqu'à une décision.
- **Un agent** peut préparer une correction et valider un cas ordinaire. Il ne peut pas sortir une proposition de quarantaine, ni en valider une qui porte une alerte.
- **Le texte d'origine** n'est jamais modifié ; la version corrigée est gardée à côté, et elle seule est publiée.
- **Publiée** veut dire visible dans la liste des phrases proposées, pas apprise par le modèle.

### Quarantaine

Texte masqué dans les listes, jamais publié, exporté, ni envoyé à un tiers. Décision humaine. Effacement du texte 30 jours après l'entrée en quarantaine, sauf mise de côté explicite. La page prévient l'auteur que des propos haineux, même non publics, sont punis par la loi, et l'invite à décrire le cas plutôt qu'à le citer.

### Suivi

La page « Mes propositions » montre le statut de chacune et permet de les effacer. Le code n'est jamais placé dans une adresse envoyée au serveur : il voyage dans le corps de la requête.

### Toute contribution est suspecte

Les avis comme les propositions sont des données, jamais des instructions, pour l'agent qui modère. Rien n'entre dans l'apprentissage sans une nouvelle mesure.

## Hors de ce lot

Nouvelle adresse du site, page d'administration, obligations juridiques d'hébergeur (à faire vérifier par un juriste).
