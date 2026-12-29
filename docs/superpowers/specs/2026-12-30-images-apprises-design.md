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
- Le choix du poids use les jeux déjà ouverts, dont la condition 4 se sert aussi : elle est donc un peu flatteuse.
- Phrases écrites et étiquetées par des LLM.
