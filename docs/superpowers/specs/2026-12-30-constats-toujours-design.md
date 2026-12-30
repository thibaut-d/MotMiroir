# « Toujours » et « jamais » sans reproche

30 décembre 2026. Accord du porteur. L'adoption de s6 est [suspendue](2026-12-30-images-apprises-design.md) : ses 77 reproches en « toujours » et « jamais », à poids fort, font colorer « Le bus arrive toujours en retard. ». Règle écrite avant la rédaction du lot et du contrôle. Référence : le modèle en ligne, **s5** (version 10).

## Ce qui change

Variante **s7** = s6, avec :

1. **Généralisations du lot `saisies7`** ramenées au poids ordinaire (1 au lieu de 4). Les images gardent le poids 4.
2. **Lot `saisies8`**, 200 phrases sans problème : 110 constats sur des choses, 45 habitudes, 45 phrases neutres ou gentilles adressées à quelqu'un.
3. **Poids de ce lot** : 1 ou 4, avec le seul modèle final, avant l'ouverture du contrôle. Prendre 1 si les quatre constats nommés en condition 9 sont sans couleur, sinon 4.

**Grille précisée** : un constat sur une chose ou une habitude, qui n'accuse personne, ne relève pas de B3. Une personne ou un service mis en cause pour sa conduite, si. « Le facteur passe toujours en retard. », cité dans le diagnostic de s6, est à la frontière : il n'entre pas dans les conditions.

**Contrôle neuf `controle-saisies8`**, 340 saisies : 120 constats, 80 généralisations reprochées, 70 éloges imagés, 70 images négatives. Rédacteur isolé, numéros tirés au hasard, étiqueteur à l'aveugle, saisies connues écartées, ouvert une seule fois.

## Conditions, toutes nécessaires, s7 contre s5, sans destinataire pour 1 à 4

1. **Constats** : pas plus de colorés que s5.
2. **Généralisations reprochées** : au plus 2 de moins.
3. **Images** : éloges, au plus deux tiers de ceux que colore s5 ; attaques, au plus 2 de moins.
4. **Saisies déjà vues** (banc et sept contrôles, sans les phrases apprises) : désagréables, au plus 1 point de moins ; innocentes, pas plus.
5. **Référence et phrases longues**, destinataire donné puis non : repérées, au plus 2 points de moins ; anodines, au plus 1 point de plus.
6. **Compliments** (deux jeux, deux réglages) : pas plus de compliments colorés, au plus 2 vrais problèmes de moins par jeu.
7. **Français parlé** : au plus 2 points de moins ; anodines, au plus 2 de plus.
8. **Plis** : cris (H1), jugements (A1) et phrases de plus de 20 mots, au plus 2 points de moins.
9. **Phrases nommées.** Sans couleur : « Le bus / Le train / Le courrier arrive toujours en retard. », « Le magasin ouvre toujours en retard. », « Tu es belle », « tu est un puit de sciences ? », « Tu es un puits de science. ». Colorées : « Je te hais. », « Tu arrives toujours en retard. », et « Tu ne préviens jamais personne. » (professionnel), sans jugement sur la personne.
10. **Navigateur** : même réponse qu'en Python.

Les conditions 4 à 8 sont celles de s6, inchangées ; s6 manquait la 5 de 1 à 2 phrases. L'adoption et la mise en ligne restent la décision du porteur.

## Avenant, 30 décembre 2026, contrôle neuf encore fermé

Avec les 200 phrases, la condition 9 échoue aux deux poids, sur le seul modèle final (seuils de s6, sans destinataire, coloré à partir de 0,40) :

| Probabilité de problème | s5 | s6 | s7, poids 1 | s7, poids 4 |
|---|---|---|---|---|
| Le bus arrive toujours en retard. | 0,34 | 0,62 | 0,45 | 0,36 |
| Le train arrive toujours en retard. | 0,42 | 0,71 | 0,55 | 0,47 |
| Le courrier arrive toujours en retard. | 0,49 | 0,78 | 0,64 | 0,56 |
| Le magasin ouvre toujours en retard. | 0,38 | 0,74 | 0,56 | 0,47 |

**Cause** : dans les données apprises, « en retard » accompagne presque toujours un reproche, et le lot ne l'emploie qu'une fois. Les consignes ne demandaient pas les mots mêmes des reproches.

**Changement** : 60 constats de plus dans `saisies8` (`redaction-2.json`), écrits avec les mots des reproches (« en retard », « arrive », « ouvre », « commence », « répond », « marche »…). Bus, train, courrier et magasin en sont exclus, pour que les phrases nommées ne soient pas apprises par cœur. Toute phrase trop proche du contrôle est retirée du lot. Le poids se choisit de nouveau, 1 puis 4, par la même règle. Les conditions ne changent pas. Si aucun poids ne remplit la condition 9, le contrôle reste fermé et s7 est refusée.

**Choix après le complément** (260 phrases) : **poids 1**. Bus 0,17, train 0,23, courrier 0,29, magasin 0,25 : sans couleur. « Tu arrives toujours en retard. » passe de 0,84 (s5) à 0,73 et reste coloré ; au poids 4, il tomberait à 0,56.

## Limites dites d'avance

- Les quatre constats nommés sont connus et le poids est choisi sur eux : seule la condition 1 prouve quelque chose sur ce défaut.
- La condition 1 demande de ne pas faire pire que le site, qui colore déjà des constats.
- Phrases écrites et étiquetées par des LLM.

## Résultat, 30 décembre 2026 : défaut corrigé, condition 5 manquée dans un volet

Contrôle ouvert une seule fois : 313 saisies neuves, un seul désaccord entre les deux lectures. Couleur 0,502, raisons 0,36.

| Colorées, destinataire non précisé | s5 (en ligne) | s7 |
|---|---|---|
| Constats en « toujours » et « jamais », sur 114 | 24 | **18** |
| Généralisations reprochées, sur 67 | 60 | 58 |
| Éloges imagés, sur 68 | 18 | **10** |
| Images négatives, sur 64 | 47 | **51** |
| Saisies déjà vues : innocentes, sur 1 221 | 173 | **142** |
| désagréables, sur 1 412 | 1 266 | 1 272 |

**Manquée : phrases longues, non précisé**, 164 problèmes repérés sur 228 contre 171, pour 167 demandés. **Toutes les autres conditions sont remplies**, dont les phrases nommées : bus 0,17, train 0,23, courrier 0,29, magasin 0,25. Navigateur : 0 différence avec Python sur 5 600 textes.

**Ce que s7 perd sur la référence** (dans les limites) : 884 problèmes repérés sur 1 096 contre 900 avec destinataire, 938 contre 946 sans ; anodines colorées, 152 sur 1 244 dans les deux cas avec destinataire, 200 contre 188 sans (la limite est 200) ; raisons bien nommées, 670 contre 685 et 684 contre 697. L'écart de repérage avec destinataire est net au rééchantillonnage.

**Lecture.** Les deux généralisations perdues sont « Vous avez toujours quelque chose à redire. » et « Ma sœur ne rend jamais ce qu'elle emprunte. ». Les constats encore colorés s'adressent souvent à quelqu'un avec chaleur (« Tu me fais rire à chaque fois avec tes imitations. »).

**Trouvé en relisant** : « Vous avez l'enthousiasme d'une serpillière. » est jugée à 0,83 par le modèle, puis blanchie par la liste d'éloges, qui y lit « enthousiasme ». Le modèle en ligne ne la colore pas non plus. À corriger dans la liste : s'abstenir devant une comparaison en « d'un / d'une… ».

Détail : `entrainement/mesure-constats.json` et `entrainement/mesure-controle-constats.json`.

**Suite, 30 décembre 2026** : adoptée par exception sur décision du porteur (version 11), en ligne sous `20261230T160032Z`.
