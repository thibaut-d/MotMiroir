# Donner au modèle une idée du sens des mots

30 décembre 2026. Demande du porteur : travailler la suite de façon plus intensive. Les lots d'images corrigent surtout les images apprises (s6 : 22 images neuves colorées sur 75, contre 24). Un sac de mots ne sait rien d'un mot jamais vu.

## Exploration, sur des jeux déjà ouverts

Elle oriente, elle ne prouve rien. Question « problème » seule, destinataire non précisé, sans les listes. Vecteurs fastText déjà sur le disque ([premier essai](2026-12-23-vecteurs-mots-design.md)). Le réseau a une couche de 128 et lit la moyenne des vecteurs de la phrase ; sa note s'ajoute à celle de s7, à demi-poids.

Aire sous la courbe : probabilité qu'une phrase à problème soit mieux notée qu'une anodine. Repérées : au même nombre d'anodines colorées que s7.

| Jeu | s7 | vecteurs dans le sac de mots | s7 + réseau |
|---|---|---|---|
| Référence, 1 092 problèmes | 0,918 ; 936 | 0,919 ; 930 | **0,928 ; 955** |
| Contrôle 4, 114 | 0,941 ; 105 | 0,967 ; 107 | 0,967 ; 110 |
| Contrôle 5, 185 | 0,862 ; 146 | 0,880 ; 153 | **0,895 ; 156** |
| Contrôle 6, 120 | 0,851 ; 102 | 0,861 ; 104 | 0,877 ; 104 |
| Contrôle 7, 142 | 0,840 ; 109 | 0,862 ; 112 | 0,863 ; 109 |
| Contrôle 8, 131 | 0,914 ; 111 | 0,927 ; 109 | 0,932 ; 114 |

- **Net :** écart d'aire de +0,007 à +0,014 sur la référence et de +0,019 à +0,031 en moyenne sur les contrôles (intervalles à 90 %). Trois graines donnent la même chose.
- **La taille compte :** 64 ou 128 nombres par mot, ou 40 000 mots au lieu de 134 000, gardent un gain, mais plus faible.
- **Limites :** le poids ½ et la forme du réseau sont choisis sur ces jeux. L'ordre des mots reste perdu : « Tu as la beauté d'une reine » et l'ironie demandent plus.

Code : `entrainement/essais/sens_commun.py` et `sens_reseau.py`.

## Deux voies

- **V, vecteurs :** s7 et ce réseau. Rien à télécharger pour l'apprentissage. De 8 à 20 Mo à charger pour le visiteur, à mesurer.
- **T, petit modèle de langue français** préappris, affiné sur nos phrases, réduit pour le navigateur. Il lit l'ordre des mots. Il faut télécharger des outils et un modèle : accord du porteur nécessaire.

Dans les deux cas, le sac de mots répond tout de suite, le reste se charge ensuite, et le message ne quitte pas l'appareil.

## Règle, écrite avant la rédaction du contrôle

Contrôle neuf `controle-saisies9`, ouvert une seule fois, pour **une seule** variante, choisie avant sur les jeux déjà ouverts. Référence : s7, le modèle en ligne, avec ses listes. Sans destinataire précisé, sauf mention.

1. **Contrôle neuf :** innocentes colorées, au plus les quatre cinquièmes de s7 ; désagréables colorées, au moins autant que s7.
2. **Aucun groupe sacrifié :** dans chaque famille du contrôle, au plus 3 erreurs de plus que s7.
3. **Référence et phrases longues,** avec et sans destinataire : problèmes repérés, 1 point de perte au plus ; anodines colorées, 1 point de plus au plus.
4. **Français parlé :** 2 points de perte au plus, 2 anodines colorées de plus au plus.
5. **Saisies déjà vues :** pas plus d'innocentes colorées ; désagréables, 1 point de perte au plus.
6. **Raisons affichées :** pas moins de problèmes bien nommés sur la référence, à 1 point près.
7. **Phrases nommées :** « Tu es belle », « Tu es un puits de science. » et « Le bus arrive toujours en retard. » sans couleur ; « Je te hais. », « connard » et « Tu arrives toujours en retard. » colorés.
8. **Navigateur :** 25 Mo compressés au plus en tout, page utilisable avant la fin du chargement, 100 ms au plus par phrase sur ce poste, mêmes teintes qu'en Python.

Tout est rempli : adoption proposée au porteur. Sinon, s7 reste, et une exception se demande.

## Liste d'éloges corrigée à part

« Vous avez l'enthousiasme d'une serpillière. » n'est plus blanchie : la liste s'abstient devant « d'un » ou « d'une » suivi d'un mot qu'elle ne connaît pas. Sur 5 929 saisies déjà vues, c'est la seule réponse qui change. En local, pas encore en ligne.

## Variante choisie avant l'ouverture : voie T

`multilingual-e5-small` (licence MIT, révision 614241f6), 12 couches, affiné sur les 34 251 phrases de s7 en six passages. Vocabulaire réduit à 16 000 morceaux, poids arrondis à 4 bits : 17,7 Mo, 15 Mo compressés. Il ne décide que de la couleur : sa note s'ajoute à la moitié de celle de s7. Les raisons et les listes restent celles de s7.

Essais sur les jeux déjà ouverts (« problème » seul, aire ; repérées à nombre égal d'anodines colorées) :

| Jeu | s7 | s7 + réseau de vecteurs | modèle de langue + ½ s7 |
|---|---|---|---|
| Référence | 0,918 ; 936 | 0,928 ; 955 | **0,955 ; 1 022** |
| Contrôle 4 | 0,941 ; 105 | 0,967 ; 110 | 0,974 ; 110 |
| Contrôle 5 | 0,862 ; 146 | 0,895 ; 156 | **0,923 ; 170** |
| Contrôle 6 | 0,851 ; 102 | 0,877 ; 104 | **0,928 ; 111** |
| Contrôle 7 | 0,840 ; 109 | 0,863 ; 109 | **0,906 ; 124** |
| Contrôle 8 | 0,914 ; 111 | 0,932 ; 114 | **0,974 ; 126** |

- **Écartés :** 6 couches (moins bon), trois passages au lieu de six (un peu moins bon), raisons données par le modèle de langue (de 522 à 680 problèmes bien nommés sur 1 096 selon le réglage, contre 695 avec s7).
- **Seuils :** 0,33 avec destinataire, 0,237 sans, à mi-chemin entre « autant d'anodines colorées » et « autant de problèmes repérés » que s7 sur les jeux déjà ouverts.
- **Conditions 3 à 7 :** remplies, mais mesurées sur les jeux qui ont servi à choisir la variante et ses seuils. Elles sont donc un peu flatteuses.
- **Condition 8 :** pas encore mesurée dans un navigateur.
- **Une seule graine** pour la variante retenue.

Fichier jugé : `langue.onnx`, SHA-256 `e967624b…dae10b10`. Code : `entrainement/langue.py`, `entrainement/controle_sens.py`, `entrainement/essais/langue_*.py`.
