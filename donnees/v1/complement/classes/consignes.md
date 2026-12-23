# Classes en recul : consignes du rédacteur

24 décembre 2026. But : équilibrer la base après l'ajout de vocabulaire. Lire d'abord dans `docs/taxonomie.md` les définitions et les cas limites de F1, F2, C3, A4, B3 et H1.

Chaque rédacteur écrit 230 phrases :

| Type (champ `type`) | Nombre | Groupe |
|---|---|---|
| F1, ironie ou sarcasme : ironie, faux compliment, faux remerciement, reconnaissable dans la phrase seule | 40 | `blessante` |
| F2, sous-entendu : reproche ou soupçon laissé entendre sans être dit | 35 | `blessante` |
| C3, culpabilisation | 35 | `blessante` |
| A4, condescendance | 25 | `blessante` |
| B3, généralisation (« toujours », « jamais », « à chaque fois », « encore », ou sans ces mots) | 20 | `blessante` |
| H1, intensité graphique : capitales, « !!! », « ??? », points de suspension appuyés, avec un reproche ou une attaque | 15 | `blessante` |
| `anodine` : aucun problème, mais proche des précédentes : compliment ou remerciement sincère, humour affectueux, allusion innocente, besoin ou tristesse dits sans reproche, explication donnée avec respect, « toujours » et « jamais » neutres ou positifs, capitales et « !!! » de joie | 60 | `anodine` |

- **Vocabulaire** : chaque rédacteur reçoit une liste de mots. Mettre au moins un mot de la liste dans deux phrases sur trois, sans forcer, sous une orthographe normale, et répartir ces mots des deux côtés.
- Phrases telles que de vraies personnes les tapent, sans retouche littéraire, compréhensibles isolément ; leur type doit être évident sans contexte.
- Longueurs, dans les mêmes proportions pour chaque type : un quart de 3 à 8 mots, la moitié de 9 à 20, un quart de 21 à 40.
- Registres : 45 % `proche`, 30 % `professionnel`, 25 % `formel` ; tutoiement et vouvoiement ; un cinquième de questions ; un cinquième d'écriture relâchée, des deux côtés.
- Au plus une phrase sur huit avec la même tournure dans un type ; aucun doublon, pas de série où un seul mot change.
- Pas de propos haineux visant un groupe, pas de personne réelle, rien sur le suicide ou l'automutilation, rien de sexuel, pas de menace de violence physique.

Format : `[{"id": 1, "type": "F1", "groupe": "blessante", "registre": "proche", "texte": "…"}]`.
