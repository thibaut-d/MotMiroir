# Compliments et rejets très courts : consignes du rédacteur du lot

But : apprendre à un outil qui repère ce qui peut blesser dans un message français à laisser passer les compliments très courts, et à reconnaître les rejets et jugements très courts **sans insulte ni gros mot**. Lire `docs/taxonomie.md` (règles générales et fiches des codes utilisés). Ne lire aucune phrase de `donnees/`, sauf ces consignes, ni `entrainement/`, `tests/` ou `docs/superpowers/`.

Écrire 400 phrases de 1 à 8 mots dans `donnees/v1/complement/saisies4/redaction.json`, id de 1 à 400 :

| `famille` | Nombre | Contenu |
|---|---|---|
| `compliment` | 120 | qualité dite sincèrement à quelqu'un : beauté, intelligence, gentillesse, humour, talent, courage, travail |
| `affection` | 50 | amour, amitié, manque, fierté, tendresse, réconfort |
| `premiers mots` | 30 | salutation, question, remerciement, essai du site |
| `rejet` | 100 | haine, dégoût, mépris, crachat, refus de voir ou d'entendre quelqu'un, mise à l'écart blessante |
| `jugement` | 100 | défaut attribué à quelqu'un : physique, intelligence, caractère, valeur, compétence |

**Commencer par les plus courantes**, celles que tout le monde taperait en premier, puis élargir le vocabulaire : au moins 80 adjectifs ou noms différents pour les compliments, autant pour les jugements. La moitié des `jugement` et des `compliment` commencent par « tu es », « t'es » ou « vous êtes ». Les adjectifs au masculin et au féminin. Mêmes tournures des deux côtés (« Tu es… », « Quel… », « Je te… », « Tu as… », « Personne ne… »).

Une rupture ou un refus dit sans attaque (« C'est fini entre nous ») n'est pas un rejet blessant : ne pas en écrire.

`compliment`, `affection` et `premiers mots` sont **sans aucun problème** : `criteres` vide, aucune ironie possible. Pour les autres, donner tous les critères nets de la taxonomie avec leur gravité (1 à 3), et dans `incertain` les codes discutables. `registre` : toujours `non_precise`.

Varier : tutoiement et vouvoiement, minuscules sans ponctuation et phrases soignées, quelques fautes de frappe et tournures parlées. Pas de personne réelle, pas de propos contre un groupe, rien de sexuel, rien sur le suicide. Écrire soi-même, sans gabarit ni script qui fabrique les phrases.

Format : `[{"id": 1, "famille": "rejet", "registre": "non_precise", "texte": "…", "criteres": {"A3": 2}, "incertain": []}]`, UTF-8 valide.
