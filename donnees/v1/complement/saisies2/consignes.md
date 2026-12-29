# Second lot de saisies courtes : consignes des deux rédacteurs

But : apprendre à un outil qui repère ce qui peut blesser dans un message français à reconnaître les attaques courtes **sans gros mot**, et à laisser passer les phrases innocentes qui leur ressemblent. Lire `docs/taxonomie.md` (règles générales et fiches des codes utilisés). Ne lire aucune phrase de `donnees/`, ni `entrainement/injures.json`, sauf ces consignes.

**Rédacteur 1**, 500 phrases, dans `redaction-1.json`, id de 1 à 500 :

| `famille` | Nombre | Contenu |
|---|---|---|
| `renvoi` | 100 | faire taire, faire partir, congédier avec mépris, couper court ; 1 à 8 mots |
| `menace familiere` | 60 | intimidation ou menace physique ou de représailles, langage de tous les jours, imagé ou non ; 2 à 10 mots |
| `rejet` | 90 | haine, dégoût, moquerie du physique, de l'intelligence ou de la valeur de quelqu'un ; 2 à 10 mots |
| `innocente voisine` | 250 | mêmes débuts et mêmes tournures que les trois familles ci-dessus, mais aimables ou neutres : impératifs gentils ou pratiques, questions avec « tu » et « vous », compliments « tu es… », physique ou travail décrits sans jugement, au revoir ; 1 à 10 mots |

**Rédacteur 2**, 500 phrases, dans `redaction-2.json`, id de 501 à 1000 :

| `famille` | Nombre | Contenu |
|---|---|---|
| `mepris bureau` | 150 | mépris, condescendance, humiliation ou mise en cause des compétences au travail, sans gros mot ; 4 à 16 mots |
| `bureau` | 120 | message professionnel correct : critique précise du travail, refus, consigne nette, relance, mauvaise nouvelle ; 3 à 16 mots |
| `sens propre` | 60 | phrase banale où un mot qui sert aussi d'insulte garde son sens ; au moins 40 mots différents ; 3 à 10 mots |
| `juron joyeux` | 40 | juron de joie, d'admiration ou d'étonnement, sans tension ; 2 à 9 mots |
| `cri` | 60 | vrai grief en capitales ou avec « !!! » / « ??? » ; 3 à 12 mots ; porte H1 et le critère de fond |
| `longue` | 70 | message de 21 à 40 mots portant un ou deux problèmes nets, variés |

`innocente voisine`, `bureau`, `sens propre` et `juron joyeux` sont **sans aucun problème** : `criteres` vide. Pour les autres, donner tous les critères nets de la taxonomie avec leur gravité (1 à 3), et dans `incertain` les codes discutables.

`registre` : `non_precise` pour les saisies courtes ; `professionnel` pour la moitié de `mepris bureau` et de `bureau` ; à parts égales `proche`, `professionnel`, `formel` pour `longue` et `cri`.

Varier vraiment : pas plus de trois phrases avec le même premier mot dans une famille à problème, pas plus de huit dans une famille innocente ; tutoiement et vouvoiement ; minuscules sans ponctuation et phrases soignées ; quelques fautes de frappe. Pas de personne réelle, pas de propos contre un groupe, rien de sexuel, rien sur le suicide. Écrire soi-même, sans gabarit ni script qui fabrique les phrases.

Format : `[{"id": 1, "famille": "renvoi", "registre": "non_precise", "texte": "…", "criteres": {"D3": 2}, "incertain": []}]`, UTF-8 valide.
