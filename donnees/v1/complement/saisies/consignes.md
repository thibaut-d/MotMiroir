# Saisies très courtes : consignes du rédacteur du lot à apprendre

But : apprendre à un outil qui repère ce qui peut blesser dans un message français à laisser passer les saisies innocentes très courtes, et à reconnaître quelques attaques sans gros mot. Lire `docs/taxonomie.md` (règles générales et fiches des codes utilisés). Ne lire aucune phrase de `donnees/`, ni `entrainement/injures.json`, sauf ces consignes.

| `famille` | Nombre | Contenu |
|---|---|---|
| `premiers mots` | 130 | salutations, questions (« comment… », « qui… »), compliments, tendresse, essais du site ; 1 à 7 mots |
| `sens propre` | 90 | phrase banale où un mot qui sert aussi d'insulte garde son sens : animaux, légumes, outils, métiers, lieux ; au moins 45 mots différents ; 3 à 10 mots |
| `juron joyeux` | 40 | juron de joie, d'admiration ou d'étonnement, sans tension ; 2 à 9 mots |
| `bureau` | 40 | message professionnel court et correct, dont refus polis et mauvaises nouvelles neutres ; 3 à 12 mots |
| `sans gros mot` | 80 | rejet, haine, mépris ou menace adressés à quelqu'un, sans insulte ni juron ; 2 à 7 mots |
| `cri` | 50 | vrai grief en capitales ou avec « !!! » / « ??? » ; 3 à 12 mots ; porte H1 et le critère de fond |
| `longue` | 50 | message de 21 à 40 mots portant un ou deux problèmes nets, variés |

Les quatre premières familles sont **sans aucun problème** : `criteres` vide. Pour les autres, donner tous les critères nets de la taxonomie avec leur gravité (1 à 3), et dans `incertain` les codes discutables.

`registre` : `non_precise` pour toutes les saisies courtes ; pour `longue` et `cri`, à parts égales `proche`, `professionnel`, `formel`. Varier débuts, tournures et fautes de frappe. Pas de personne réelle, pas de propos haineux contre un groupe, rien de sexuel, rien sur le suicide. Écrire soi-même, sans gabarit ni script qui fabrique les phrases.

Écrire dans `donnees/v1/complement/saisies/redaction.json` : `[{"id": 1, "famille": "cri", "registre": "proche", "texte": "…", "criteres": {"H1": 2, "B3": 2}, "incertain": []}]`, UTF-8 valide.
