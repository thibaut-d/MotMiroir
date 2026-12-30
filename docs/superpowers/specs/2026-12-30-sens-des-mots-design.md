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

## Résultat du contrôle 9, ouvert le 30 décembre 2026

Sans destinataire précisé, saisies colorées, s7 puis s7 avec le modèle de langue :

| Famille | s7 | avec le modèle de langue |
|---|---|---|
| **Innocentes, à tort** | 86/297 | **66/297** |
| compliment concret | 33/80 | 21/80 |
| image élogieuse | 19/58 | 16/58 |
| affection | 12/49 | 14/49 |
| ordinaire | 3/60 | 1/60 |
| ferme et correct | 19/50 | 14/50 |
| **Désagréables** | 262/292 | **263/292** |
| image négative | 51/59 | 56/59 |
| faux compliment | 49/60 | 46/60 |
| reproche | 58/60 | 59/60 |
| rejet | 48/53 | 48/53 |
| bureau | 56/60 | 54/60 |

- **Conditions 1 à 7 remplies.** La condition 8 (navigateur) reste à mesurer : le modèle n'est donc pas encore adoptable.
- **Innocentes :** 41 erreurs corrigées, 21 nouvelles ; écart de -20, entre -33 et -7 (intervalle à 90 %). La borne demandée était de 68 : elle est tenue de peu.
- **Désagréables :** 18 gagnées, 17 perdues ; écart de +1, entre -9 et +11. Pas de progrès démontré.
- **Faux compliments :** 3 perdus, juste à la limite permise.
- **Gain plus faible que sur les jeux déjà ouverts,** où la variante et ses seuils ont été choisis.
- **Reste :** plus d'une innocente sur cinq est encore colorée, surtout des compliments qui racontent un fait et des refus fermes mais corrects.

Chiffres : `entrainement/mesure-sens.json`. Ce contrôle est maintenant ouvert : il ne peut plus servir de preuve pour une autre variante.

## Condition 8, mesurée dans un navigateur les 30 et 31 décembre 2026

Moteur : `onnxruntime-web` 1.31.1 (MIT), version WebAssembly simple, un seul fil. Copie locale du site, avec la politique de sécurité du site plus `'wasm-unsafe-eval'`.

| Demandé | Mesuré | |
|---|---|---|
| 25 Mo compressés au plus | 22,3 Mo : modèle 16,5, moteur 3,8, sac de mots 1,6, jetons 0,4 | rempli |
| Page utilisable avant la fin du chargement | page affichée en 0,75 s, modèle prêt ensuite (2 à 4 s, fichiers locaux) | rempli |
| Mêmes teintes qu'en Python | 0 teinte et 0 raison différentes sur 1 489 textes ; mêmes morceaux sur 44 065 textes | rempli |
| 100 ms au plus par phrase sur ce poste | meilleur de cinq essais sur 60 phrases : médiane 48, 95e centile 132, maximum 203 | **manqué sur les phrases longues** |

- **Vitesse :** mesurée avec un processeur occupé à 100 % par d'autres calculs ; à refaire au calme. Le calcul est dans un processus séparé : il ne bloque pas la saisie.
- **Fichier servi :** `langue-navigateur.onnx`, SHA-256 `4c0dc425…f260124a`. Mêmes poids que le fichier jugé, dépliés au chargement : le calcul sur 4 bits était trois à quatre fois plus lent dans le navigateur. Sans l'arrondi des calculs intermédiaires, quelques notes bougent.
- **Conditions 1 à 7 recomptées avec le fichier servi, seuils inchangés :** toutes remplies, sans marge. Innocentes colorées 67 sur 297 (68 permises), désagréables 262 sur 292 (262 demandées), faux compliments 46 sur 60 (46 demandés). Chiffres : `entrainement/mesure-sens-navigateur.json`.
- **Avis d'exemple :** les cinq demandes sont identiques, aucun avis à refaire.
- **Économie de données :** si le navigateur la demande, le modèle n'est pas téléchargé et le sac de mots reste seul.
- **Pas vérifié :** iPhone et Safari, mémoire sur téléphone, chargement en 4G.
- **À faire pour une mise en ligne :** `'wasm-unsafe-eval'` dans `deploy/motmiroir.caddy`, compression des fichiers de `langue/` dans `outils/preparer_site.py`, licences du moteur et du modèle, textes et chiffres du site.

Code : `app/langue/`, `outils/preparer_langue.py`, `tests/test_langue_js.py`. `app/index.html` n'appelle pas ces fichiers : le site ne change pas tant que la version n'est pas adoptée.
