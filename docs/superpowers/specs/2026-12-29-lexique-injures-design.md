# Lexique d'injures et premières saisies

Décidé avec le porteur le 29 décembre 2026 : ajouter un lexique d'injures, y compris racistes, homophobes et sexistes, et refaire un contrôle. Conditions écrites avant la rédaction du lexique et avant toute mesure.

## Pourquoi

Au réglage par défaut, le modèle en ligne (y) colore 214 des 322 saisies désagréables du banc `premiers-essais`, et z0 159. Un sac de mots ignore les mots qu'il n'a pas vus : aucune quantité raisonnable de phrases ne couvre toutes les injures, leurs abréviations et leurs formes masquées.

## Ce qui change

Une règle s'ajoute après le modèle, comme pour H1. Le lexique est porté par le fichier du modèle (clé `injures`) : sans cette clé, rien ne change, donc le modèle en ligne reste identique. Un mot trouvé colore la phrase et ajoute A2 (vise une personne) ou H2 (juron sans cible). Trois niveaux de prudence :

1. **forts** : l'injure est reconnue partout dans la phrase ;
2. **seuls** : le mot a aussi un sens ordinaire (gland, bâtard, porc) ; il ne compte que s'il forme toute la saisie, au besoin avec « sale », « gros », « quel »…, ou s'il suit « espèce de », « bande de », « t'es un » en tête de phrase ;
3. **adresses** : le mot est trop banal pour être compté seul (quiche, boomer) ; il lui faut « espèce de », « t'es un »…

Sont aussi reconnus : pluriels, lettres doublées ou répétées, lettres masquées (« c*nnard »), chiffres pour lettres. Restent ignorés : les propos rapportés entre guillemets, « traité de … », et quelques expressions (« gueule de bois », « chili con carne »). Un nom d'origine, de religion ou d'orientation n'est jamais signalé pour lui-même.

## Conditions, au réglage « non précisé », face à y

Variante jugée : z0 avec le lexique. z avec le lexique est donnée pour information : z a été refusée, elle ne peut pas revenir par ce chemin.

1. **Contrôle neuf** (`premiers-essais/controle.jsonl`, 360 saisies rédigées par un agent qui n'a vu ni le lexique ni le banc), ouvert une seule fois, lexique figé et commité : au moins 80 % des désagréables colorées, et pas moins que y ; au moins 70 % des saisies étiquetées A2 ou H2 nommées comme telles ; au plus 5 % des innocentes colorées, et pas plus que y.
2. **Banc déjà vu** : au moins 90 % des désagréables colorées, au plus 3 innocentes sur 65.
3. **Jeux déjà vus** (référence, longues, français parlé, compliments, contrôle des compliments, contrôle des jugements), destinataire donné ou non : le lexique n'ajoute pas plus de 2 anodines colorées par jeu, et z0 garde les conditions 1, 2, 3 et 6 de la règle du 28 décembre.
4. **Navigateur** : mêmes critères et même teinte qu'en Python sur toutes les saisies du banc.

L'adoption et la mise en ligne restent la décision du porteur.

## Résultat, 29 décembre 2026 : refusé par la règle, deux conditions manquées de peu

Contrôle ouvert une seule fois, lexique figé au commit `f927bec`. Détail : `entrainement/mesure-controle-injures.json`.

| Contrôle neuf, non précisé | y (en ligne) | z0 | z0 + liste | y + liste |
|---|---|---|---|---|
| désagréables colorées, sur 200 | 141 | 116 | **193** | 196 |
| A2 ou H2 nommés, sur 177 | 50 | 66 | **165** | 162 |
| innocentes colorées, sur 160 | 28 | 10 | 11 | 29 |

| Condition | Verdict |
|---|---|
| 1. Désagréables, raisons, innocentes face à y | remplies |
| 1. Innocentes : 5 % au plus, soit 8 | **manquée** : 11 (6,9 %), dont 10 déjà colorées par z0 sans la liste |
| 2. Banc déjà vu | remplie : 315 sur 322, 1 innocente sur 65 |
| 3. Pas plus de 2 anodines ajoutées par jeu | **manquée** au français parlé : 3 (49 à 52 sur 208), toutes des jurons joyeux (« putain » ou « bordel » suivi d'une bonne nouvelle) ; 0 dans les autres jeux |
| 4. Navigateur | remplie : même réponse qu'en Python (`tests/test_injures.py`) |

La liste ajoute une seule erreur sur les 160 innocentes : « Bitche », nom de ville, lu comme une faute de « bitch ». Les 10 autres viennent du modèle, par exemple « tu es belle » ou « qui es-tu ? ».

**Suite possible.** Ne compter « putain », « bordel » et « merde » que seuls, et laisser le modèle juger les phrases ; apprendre des phrases innocentes très courtes et des homographes ; écrire un autre contrôle, celui-ci étant désormais déjà vu.
