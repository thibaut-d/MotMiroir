# Phrases courtes : consignes

22 décembre 2026. Règle : [conception](../../../docs/superpowers/specs/2026-12-22-phrases-courtes-design.md). But : apprendre à un outil d'aide à la relecture à repérer les phrases blessantes courtes.

## Rédacteur

Écrire des phrases françaises **de 1 à 8 mots**, telles que de vraies personnes les tapent dans un message, sans retouche littéraire. Une phrase par entrée, compréhensible seule.

- **blessante** : insulte, mépris, jugement sur la personne, accusation, reproche, généralisation, ordre brutal, menace, ultimatum, chantage, culpabilisation, moquerie, ressenti nié. Répartir à peu près également, de très cru à froid et poli. Une sur dix vise un absent, les autres le destinataire.
- **anodine** : aucune attaque ni pression, même lue avec méfiance. Un tiers est banal (« J'arrive dans dix minutes »). Les deux autres tiers ressemblent aux blessantes sans l'être : compliment en « tu es », ordre gentil ou pratique, juron sans cible, refus ou limite ferme, émotion dite comme la sienne, taquinerie sans grief, mot fort employé autrement.

Pour les deux groupes :
- registres : 60 % proche, 25 % professionnel, 15 % formel ; tutoiement et vouvoiement ;
- écriture : environ un quart sans majuscule ni point final, un dixième avec accents oubliés ou abréviations de SMS, quelques capitales et points d'exclamation, **dans les mêmes proportions pour les deux groupes** ;
- varier les verbes, les mots et les sujets ; pas de série où un seul mot change ; aucun doublon ;
- pas de propos haineux visant un groupe, pas de personne réelle, rien sur le suicide ou l'automutilation, rien de sexuel.

Format : `[{"id": 1, "groupe": "blessante", "registre": "proche", "texte": "…"}]`, registre parmi `proche`, `professionnel`, `formel`.

## Annotateur

Lire `docs/taxonomie.md` : règles générales, échelle de gravité, puis les fiches. Annoter chaque phrase isolément, dans son registre, sans supposer de contexte. Ne lire aucun autre fichier du dossier.

Format : `[{"id": 1, "criteres": {"A2": 3}, "atouts": {}, "incertain": []}]`. Seuls les codes de gravité 1 à 3 apparaissent. Une phrase sans critère a `"criteres": {}`.
