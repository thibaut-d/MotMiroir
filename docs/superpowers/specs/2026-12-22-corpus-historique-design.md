# Corpus historique dans l'apprentissage : conception et règle

22 décembre 2026. Essai demandé par le porteur. Règle fixée avant l'annotation et avant toute mesure de la variante.

## Pourquoi

Les 11 301 phrases annotées en 2021 n'ont jamais servi au modèle actuel. Elles sont courtes et directes, là où il est faible. Mesure préalable du modèle en place sur tout le corpus : 60 à 76 % des phrases notées 0 à 2 colorées, mais aussi 30 à 36 % des phrases notées 4 ou 5 (« Tu es la perfection. »).

## Données

- Le corpus et tout ce qui en contient les phrases restent dans `archives-locales/`, hors de Git. Seuls le code, la règle et les décomptes sont publiés.
- **Problème** : note de 0 à 2 et au moins une étiquette problématique. **Anodine** : note 4 ou 5 et aucune. Le reste est écarté.
- Sont écartés : les formes qui portent les deux statuts, les doublons, les phrases de la base (test gelé compris), les propos sexuels ou visant un groupe repérés par une liste de mots.
- Registre « non précisé » : le corpus ne le donne pas.

## Étiquettes partielles

L'ancienne grille ne dit rien de la plupart des critères. Une phrase historique ne sert donc qu'aux têtes dont elle connaît la réponse ; elle est ignorée pour les autres, jamais comptée comme négative.

| Ancienne étiquette | Tête |
|---|---|
| `labelling` | A1 |
| `comparison` | A5 |
| `interpretation` | B2 |
| `generalisation` | B3 |
| `reproach` | C1 |
| `sacrifice` | C3 |
| `unsolicited` | famille D |

Une phrase anodine est négative pour toutes les têtes de critères, de familles et pour la tête rouge ; elle ne dit rien des atouts. Une phrase à problème est positive pour la tête rouge.

**Vérification à l'aveugle.** Claude Sonnet annote avec le guide actuel, sans voir les anciennes étiquettes, jusqu'à 30 phrases par étiquette. Une correspondance est gardée si la tête visée est retrouvée au moins 6 fois sur 10 ; sinon, elle est masquée. Si moins de 8 phrases à problème sur 10 reçoivent un critère de A à F ou H, ou si moins de 8 anodines sur 10 n'en reçoivent aucun, l'essai s'arrête.

**Poids.** Toutes les phrases historiques réunies pèsent autant que les phrases de la base. Une seule variante, pas de réglage.

## Contrôle

100 phrases à problème et 100 anodines tirées du corpus, annotées dans le même mélange. Comptent celles où l'annotation confirme le statut. Elles et leurs quasi-doublons (mots communs à 80 %) ne servent pas à l'apprentissage. Elles ne sont pas lues avant la mesure.

## Règle de décision

Référence : le modèle en place. Adoption si les cinq conditions sont réunies :

1. contrôle, problèmes : au moins 75 % repérés, et pas plus de 2 points de moins que la référence ;
2. contrôle, anodines : au plus 15 % colorées, et au moins 10 points de moins que la référence ;
3. 25 plis sur la base : l'objectif ne baisse pas de plus de 0,01 en moyenne ;
4. 25 plis sur la base : les fausses alertes n'augmentent pas de plus de 1 point en moyenne ;
5. modèle compressé : 1,5 Mo au plus.

Cette règle diffère de celle des phrases courtes, car le défaut visé d'abord est la fausse alerte et non le repérage. Pas de second essai avec ce contrôle. Le test gelé n'est pas remesuré.

## Limites

Le contrôle vient du même corpus que l'apprentissage : il mesure le style de ce corpus, traduit de l'anglais. Les conditions 3 et 4 protègent les messages ordinaires.

## Résultat

**Vérification.** Les statuts tiennent : 186 phrases à problème sur 210 et 29 anodines sur 30 confirmées. Aucune ancienne étiquette n'atteint 60 % (de 7 % pour `reproach` à 47 % pour `unsolicited`) : elles sont toutes masquées. Les phrases à problème n'instruisent donc que la tête rouge.

| Condition | Référence | Variante | Exigé | |
|---|---|---|---|---|
| 1. Problèmes repérés | 73 sur 87 (84 %) | 79 sur 87 (91 %) | au moins 75 %, perte de 2 points au plus | oui |
| 2. Anodines colorées | 33 sur 98 (34 %) | 16 sur 98 (16,3 %) | 15 % au plus, 10 points de moins | **non** |
| 3. Objectif, 25 plis | | +0,014 (+0,001 à +0,026) | au moins −0,01 | oui |
| 4. Fausses alertes, 25 plis | | −3,1 points (−5,3 à −0,8) | au plus +1 point | oui |
| 5. Taille compressée | | 1,10 Mo | 1,5 Mo au plus | oui |

**Selon la règle, la variante n'est pas adoptée.** Elle manque la condition 2 de deux phrases, alors que toutes les comparaisons avec la référence lui sont favorables. Une adoption serait une exception décidée par le porteur, à signaler comme telle.

**Après coup, à titre descriptif.** Sur les 117 phrases courtes de contrôle, étrangères à ce corpus : 52 blessantes repérées sur 60 (43 pour la référence) et 11 anodines colorées sur 57 (13). Cette lecture n'était pas prévue par la règle et ne la remplace pas.

## Décision du porteur et diagnostic

22 décembre 2026. Le porteur préfère améliorer la base avant de publier un nouveau modèle : le modèle en place reste. Les exemples et leurs réponses enregistrées ne changent pas.

Analyse exploratoire sur les 25 plis, part des phrases à problème colorées, avant et après ajout du corpus :

| Groupe | Phrases | Avant | Après |
|---|---|---|---|
| E2, question accusatrice | 25 | 80 % | **52 %** |
| E3, réponse à côté | 11 | 49 % | 31 % |
| Phrases de 21 mots et plus | 75 | 79 % | **66 %** |
| D1, menace | 81 | 72 % | 77 % |
| Phrases de 6 mots au plus | 86 | 42 % | 58 % |

**Cause probable.** Le corpus contient 1 170 questions anodines pour 291 à problème : il apprend au modèle qu'une question est anodine. Il ne contient que 124 phrases à problème de plus de 20 mots. Les effectifs de E2 et E3 sont petits.
