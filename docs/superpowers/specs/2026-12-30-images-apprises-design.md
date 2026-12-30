# Apprendre des images, élogieuses et négatives

30 décembre 2026. Accord du porteur. La liste d'images seule a été [refusée](2026-12-29-images-elogieuses-design.md) : sûre, mais trop étroite. Règle écrite avant la rédaction du lot et du contrôle. Référence : le modèle en ligne, **s5** (version 10).

## Ce qui change

Variante **s6** = s5, plus :

1. **Lot `saisies7`**, 680 phrases de deux rédacteurs : 300 images élogieuses, 300 images négatives avec les mêmes débuts de phrase, 80 généralisations sans jugement sur la personne (défaut visible dans l'exemple « Karim »).
2. **Poids du lot** : 4 ou 12, au choix sur les jeux déjà ouverts (contrôles 1 à 6), avec le seul modèle final, avant l'ouverture du contrôle. À éloges colorés presque égaux (2 d'écart au plus), prendre 4.
3. **Images de la liste d'éloges** (`eloges.json`), déjà écrites.

**Contrôle neuf `controle-saisies7`**, 300 saisies : 150 éloges imagés, 90 images négatives, 35 éloges retournés, 25 généralisations. Rédacteur isolé, numéros tirés au hasard, étiqueteur à l'aveugle, saisies connues écartées, ouvert une seule fois. Une image est dite **neuve** si elle n'est ni dans le lot ni dans la liste.

## Conditions, toutes nécessaires, s6 contre s5, sans destinataire pour 1 à 4

1. **Éloges imagés** : au plus deux tiers de ceux que colore s5 ; et moins que s5 sur les images neuves.
2. **Attaques imagées** (images négatives, éloges retournés) : au plus 3 de moins ; la liste, seule, en lève 2 au plus.
3. **Généralisations** : au plus 1 de moins.
4. **Saisies déjà vues** (banc et six contrôles, sans les phrases apprises) : désagréables, au plus 1 point de moins ; innocentes, pas plus.
5. **Référence et phrases longues**, destinataire donné puis non : repérées, au plus 2 points de moins ; anodines, au plus 1 point de plus.
6. **Compliments** (deux jeux, deux réglages) : pas plus de compliments colorés, au plus 2 vrais problèmes de moins par jeu.
7. **Français parlé** : au plus 2 points de moins ; anodines, au plus 2 de plus.
8. **Plis** : cris (H1), jugements (A1) et phrases de plus de 20 mots, au plus 2 points de moins.
9. « Tu es belle », « tu est un puit de sciences ? » et « Tu es un puits de science. » sans couleur ; « Je te hais. » coloré ; « Tu ne préviens jamais personne. » (professionnel) coloré, sans jugement sur la personne.
10. **Navigateur** : même réponse qu'en Python.

L'adoption et la mise en ligne restent la décision du porteur.

## Limites dites d'avance

- Devant une image jamais vue, un sac de mots ne sait pas si elle est gentille ou méchante. Le lot peut seulement l'amener à moins se méfier de « tu es un… », au risque de manquer des images négatives neuves : d'où la condition 2.
- Le choix du poids emploie les jeux déjà ouverts, dont la condition 4 se sert aussi : elle est donc un peu flatteuse.
- Phrases écrites et étiquetées par des LLM.

## Résultat, 30 décembre 2026 : gains confirmés, mais condition 5 manquée de peu

Poids 4, choisi par la règle : 25 éloges imagés colorés contre 24 avec le poids 12 sur le contrôle 6. Contrôle ouvert une seule fois : 290 saisies neuves, les deux lectures s'accordent sur toutes. Couleur 0,474, raisons 0,36.

| Colorées, destinataire non précisé | s5 (en ligne) | s6 |
|---|---|---|
| Éloges imagés, sur 148 | 49 | **30** |
| dont image neuve, sur 75 | 24 | 22 |
| Attaques imagées, sur 120 | 80 | **88** |
| dont image neuve, sur 52 | 35 | 35 |
| Généralisations, sur 22 | 21 | 22 |
| Saisies déjà vues : innocentes, sur 1 073 | 124 | 119 |
| désagréables, sur 1 270 | 1 165 | 1 164 |

**Condition 5 manquée, dans ses quatre volets**, de 1 à 2 phrases chaque fois :

| | s5 | s6 | Limite |
|---|---|---|---|
| Référence, destinataire donné : anodines colorées, sur 1 244 | 152 | 165 | 164 |
| Référence, non précisé : anodines colorées | 188 | 202 | 200 |
| Phrases longues, donné : anodines colorées, sur 254 | 35 | 38 | 37 |
| Phrases longues, non précisé : problèmes repérés, sur 228 | 171 | 165 | 167 |

Sur la référence, s6 repère aussi un peu moins de problèmes : 893 contre 900 avec destinataire, 935 contre 946 sans.

**Toutes les autres conditions sont remplies.** La liste ne lève aucune attaque. « Tu ne préviens jamais personne. » n'a plus de jugement sur la personne.

**Lecture.** Le gain vient des images apprises ou listées : 8 éloges colorés sur 73, contre 25. Sur les images neuves, presque rien ne bouge (22 contre 24) : le modèle retient des images, il n'apprend pas à en comprendre de nouvelles. Détail : `entrainement/mesure-images.json` et `entrainement/mesure-controle-images-apprises.json`.

## Défaut trouvé après l'accord d'adoption : mise en ligne suspendue

Le porteur avait accepté s6 par exception. En préparant la livraison, la vérification du cours a échoué : « Le bus arrive toujours en retard. », l'exemple de phrase sans reproche, est coloré. Aucune condition ne mesurait ce cas.

**Cause : les 77 généralisations du lot**, à poids 4, sans phrases anodines en « toujours » ou « jamais » en face. Diagnostic sur le seul modèle final, seuils de s6, sans destinataire (0,40) :

| Probabilité de problème | s5 | s6 | Généralisations à poids 1 | Sans elles |
|---|---|---|---|---|
| Le bus arrive toujours en retard. | 0,34 | 0,62 | 0,53 | 0,39 |
| Le facteur passe toujours en retard. | 0,32 | 0,57 | 0,49 | 0,37 |
| Le magasin ouvre toujours en retard. | 0,38 | 0,74 | 0,66 | 0,54 |
| Le courrier arrive toujours en retard. | 0,49 | 0,78 | 0,71 | 0,57 |
| Contrôle 6 : éloges colorés, sur 118 | 38 | 25 | 24 | 24 |
| Contrôle 6 : attaques colorées, sur 120 | 102 | 99 | 101 | 100 |

Le gain sur les images ne dépend donc pas des généralisations. Les retirer ne suffit pas : le magasin et le courrier restent au-dessus de s5. L'adoption préparée est gardée dans un `git stash`.
