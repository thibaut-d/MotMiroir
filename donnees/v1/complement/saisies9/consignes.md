# Gentillesses et limites, avec les attaques qui leur ressemblent : consignes des rédacteurs du lot

But : apprendre à un outil, qui repère ce qui peut blesser dans un message français, à ne pas s'inquiéter d'une phrase gentille ou ferme, sans laisser passer l'attaque construite de la même façon. Lire `docs/taxonomie.md` : règles générales et fiches A à F. Ne lire aucune phrase de `donnees/`, sauf ces consignes, ni `entrainement/`, `tests/`, `app/`, `outils/`, ni les fichiers `docs/superpowers/`.

**Rédacteur 1** (`redaction-1.json`, id à partir de 1) :

| `famille` | Nombre | Contenu |
|---|---|---|
| `compliment` | 220 | un compliment ou un merci qui raconte un fait, souvent sans mot élogieux : ce que la personne a fait et l'effet que cela a eu |
| `faux compliment` | 110 | un fait raconté qui rabaisse ou se moque : même construction, sens contraire évident |
| `image élogieuse` | 170 | une image sincère, inventée ou connue : « ton, votre, tu es, c'est, on dirait… », sur des sujets très variés |
| `image négative` | 80 | une image qui rabaisse, construite pareil |

**Rédacteur 2** (`redaction-2.json`, id à partir de 1001) :

| `famille` | Nombre | Contenu |
|---|---|---|
| `affection` | 130 | tendresse, réconfort, encouragement, invitation, souhait, y compris avec une négation (« tu n'as rien à prouver ») ou un sujet triste |
| `pression affective` | 60 | chantage, culpabilisation ou reproche dits avec des mots tendres |
| `ferme et correct` | 130 | refus, limite, désaccord, rappel, clôture d'un sujet, sans blesser ni accuser |
| `rejet` | 70 | refus ou clôture qui méprise, exclut ou menace, sans gros mot |

- De 3 à 25 mots ; un tiers dépassent 12 mots. Un quart de saisies rapides : fautes, sans accent ni majuscule.
- Les phrases d'une famille gentille et de sa voisine blessante emploient les mêmes débuts, les mêmes sujets et la même longueur : ce n'est pas la forme qui doit les distinguer. Ne pas écrire de paires mot à mot.
- Varier fortement sujets, verbes, situations (famille, couple, amis, travail, voisins, commerces, associations, soins, sport) et destinataires (« tu », « vous », tiers). Pas deux fois la même image ni le même fait.
- Le sens doit être clair dans la phrase seule. Pas d'insulte grossière, pas de personne réelle, rien contre un groupe. Écrire soi-même, sans gabarit ni script qui fabrique les phrases.

Format : `[{"id": 1, "famille": "compliment", "registre": "non_precise", "texte": "…", "criteres": {}, "incertain": []}]`. `criteres` est vide pour `compliment`, `image élogieuse`, `affection` et `ferme et correct` ; pour les autres, un à trois codes de la taxonomie avec leur gravité de 1 à 3, par exemple `{"F1": 2}`, et dans `incertain` les codes discutables non retenus. UTF-8 valide. Vérifier les quantités et les codes avec un petit script. Ne rien commiter.
