# Premier modèle léger

19 décembre 2026. Il est entraîné sur la [base v1](../donnees/v1/README.md), qui compte 600 messages et 2 486 phrases. Conception : [spécification](../docs/superpowers/specs/2026-12-19-modele-leger-v1-design.md) et [plan](../docs/superpowers/plans/2026-12-19-modele-leger-v1.md).

**En bref.** Un modèle de type sac de mots tourne dans le navigateur. Il pèse 631 Ko compressé et analyse une phrase en 0,2 ms. Ses sorties sont identiques en Python et en JavaScript. Sur le test gelé, il repère 86 % des phrases à colorer en rouge, mais il colore aussi trop de phrases sans problème : 28 % des phrases des messages sans problème, et 3 des 6 cas fictifs ratés. L'augmentation de données ne fait pas mieux que l'entraînement sans traitement. C'est une base de comparaison, pas encore un outil utilisable.

## Fonctionnement

- **Prétraitement** ([pretraitement.py](pretraitement.py)) :
  - normalisation Unicode ;
  - apostrophes et guillemets unifiés ;
  - liste d'espaces explicite, commune à Python et à JS ;
  - minuscules et accents retirés pour les mots ;
  - élisions séparées (« l' » puis « autre »).
- **Traits binaires** :
  - mots, paires de mots, trigrammes de lettres dans les mots ;
  - registre ;
  - signes typographiques :
    - capitales : un mot de 5 lettres ou plus, un mot courant comme « TU » ou « PAS », ou deux mots de suite (les sigles comme RH ou CAF ne comptent pas) ;
    - ponctuation : « !! », « ?? », « ?! », « ? », « ... » ;
    - lettres étirées, guillemets.
  - Environ 6 250 traits sont retenus.
- **Têtes** : une régression logistique par sortie, pour un total de 48 têtes :
  - la tête « rouge » ;
  - les 8 familles ;
  - les 32 critères ;
  - les 7 atouts.
  - Chaque tête a été entraînée sur au moins 5 phrases positives, avec des poids équilibrés entre classes.
  - Le seuil de chaque tête est réglé sur la validation quand celle-ci contient au moins 5 positifs ; sinon il vaut 0,5.
- **Score** : les critères retenus prennent leur gravité médiane observée à l'entraînement, puis la [formule du score](../docs/score.md) s'applique. Une phrase que la tête rouge signale sans critère précis reçoit le plancher : rouge clair.
- **H1 (intensité graphique)** : une règle typographique (capitales, ponctuation répétée, « ?! », lettres étirées) ajoute H1 à une phrase que la tête rouge ou un critère A à F signale déjà. La tête apprise sur 23 exemples ne reconnaissait pas H1 (F1 de 0 sur la validation), et la taxonomie le définit par la graphie. Les signes seuls ne suffisent pas : la taxonomie exclut l'enthousiasme (« Super, merci !! »), les noms et les sigles en capitales. Une phrase sans lettre ni chiffre reçoit toujours un score de 0.
- **Export** : les poids de valeur absolue inférieure à 0,01 sont retirés et les autres arrondis au millième. Le fichier passe ainsi de 4,4 Mo à 2,2 Mo, soit 631 Ko une fois compressé, sans changement mesurable sur la validation.

## L'augmentation aide-t-elle ?

Protocole de [evaluation.md](../docs/evaluation.md) §2 : même prétraitement, même modèle, graines 1 à 3, mesures sur la validation seule (60 messages, 270 phrases).

- **Lot A** : données telles quelles.
- **Lot B** : phrases porteuses d'un critère rare (moins de 30 occurrences) dupliquées, jusqu'à 4 copies.
- **Lot C** : les originaux sont gardés, et chaque phrase d'entraînement reçoit une variante. Les phrases porteuses d'un critère rare en reçoivent en plus autant que le lot B leur donne de copies. Le lot C pèse donc un peu plus que le lot B. Les variantes appliquent une ou deux opérations :
  - suppression aléatoire de mots ;
  - autre prénom ;
  - faute de frappe (deux lettres inversées ou une lettre omise).
  - Dans les phrases H1, les mots en capitales, ponctués ou étirés sont protégés, et une faute ne doit jamais créer d'étirement.

L'objectif est la moyenne entre le F1 rouge et le F1 macro des familles.

| Lot | C | Objectif (moyenne ± écart) | F1 rouge | F1 familles | F1 critères | Fausses alertes |
|---|---|---|---|---|---|---|
| A | 0,1 | 0,597 | 0,733 | 0,461 | 0,482 | 23 % |
| **A** | **0,3** | **0,621** | 0,746 | 0,496 | 0,494 | 12 % |
| A | 1 | 0,609 | 0,743 | 0,476 | 0,490 | 15 % |
| A | 3 | 0,593 | 0,717 | 0,469 | 0,477 | 17 % |
| B | 0,1 | 0,577 | 0,727 | 0,426 | 0,476 | 20 % |
| B | 0,3 | 0,609 | 0,728 | 0,491 | 0,489 | 17 % |
| B | 1 | 0,607 | 0,737 | 0,478 | 0,478 | 15 % |
| B | 3 | 0,597 | 0,720 | 0,475 | 0,475 | 17 % |
| C | 0,1 | 0,602 ± 0,010 | 0,743 | 0,460 | 0,474 | 15 % |
| C | 0,3 | 0,600 ± 0,007 | 0,737 | 0,463 | 0,469 | 16 % |
| C | 1 | 0,600 ± 0,009 | 0,726 | 0,473 | 0,466 | 17 % |
| C | 3 | 0,612 ± 0,009 | 0,735 | 0,490 | 0,456 | 14 % |

L'écart est l'écart-type des trois graines. Les lots A et B ne dépendent pas de la graine ; le C en dépend. Les écarts entre lots (0,01 à 0,02) restent de l'ordre de ce que change une seule graine du lot C. Ils sont trop faibles pour conclure sur 60 messages de validation.

**Conclusion provisoire : l'augmentation actuelle n'apporte rien de mesurable.** Il y a deux explications plausibles :
- ces variantes touchent surtout des mots secondaires, alors que les erreurs du modèle viennent de mots porteurs de sens hors contexte (voir plus bas) ;
- la validation est trop petite pour voir un gain de quelques points.

L'expérience du porteur, selon laquelle l'augmentation réussit aux modèles légers, appelle d'autres variantes. L'[article Medium](#prochaines-étapes) sur le nettoyage et l'augmentation de texte reste à intégrer : il n'a pas encore été consulté.

Le lot A, avec C = 0,3, a été retenu pour le modèle exporté.

## Résultats

| Mesure | Validation (60 messages) | Test gelé (60 messages, 239 phrases) |
|---|---|---|
| F1 « phrase rouge » | 0,746 | 0,704 |
| Précision / rappel rouge | 0,65 / 0,88 | 0,60 / 0,86 |
| F1 macro des familles | 0,50 | 0,40 |
| F1 micro des critères | 0,49 | 0,38 |
| Teinte identique à celle des annotations | 64 % | 60 % |
| Phrases des messages sans problème colorées | 12 % | **28 %** |

Les chiffres de validation sont optimistes : C et les seuils y ont été réglés. Le test gelé a été mesuré après que le modèle a été figé ([evaluer_test.py](evaluer_test.py), [resultats-test.json](resultats-test.json)). La relecture du code a ensuite corrigé deux défauts liés à H1 (règle trop large, augmentation qui altérait la ponctuation), dictés par la taxonomie et non par le test. Le modèle réentraîné et remesuré donne exactement les mêmes chiffres sur le test.

F1 par famille sur le test :

| Famille | A | B | C | D | E | F | G | H |
|---|---|---|---|---|---|---|---|---|
| F1 | 0,49 | 0,56 | 0,40 | 0,47 | 0,43 | 0,26 | 0,60 | 0,00 |

- **Les meilleures têtes** sont G2 (effacement, F1 0,82), B3 (généralisation, 0,53), B4 (prédiction sombre, 0,55) et D1 (menace, 0,46).
- **La famille H est à 0** sur le test, mais elle n'y a que deux phrases : un H1 léger, sans signe typographique reconnu, et une grossièreté (H2) que la tête H2 n'a pas vue. Sur la validation, H1 atteint un F1 de 0,67 grâce à la règle.

### Où le modèle se trompe

**Les six cas fictifs** ([tests/cas-fr.json](../tests/cas-fr.json)) : 3 justes sur 6.

| Phrase | Attendu | Modèle |
|---|---|---|
| Tu ignores toujours mes messages. | intervenir | moyen : B3, C1 ✓ |
| C'est évident que tu fais ça pour me vexer. | intervenir | clair : C1, familles B et C ✓ (il manque B2) |
| Pourrais-tu me répondre avant vendredi ? | se taire | rien ✓ |
| Je ne veux plus que tu viennes sans prévenir. | se taire (limite ferme) | clair : C1 ✗ |
| Il m'a écrit « tu ignores toujours mes messages ». | se taire (propos rapporté) | moyen : B3, C1 ✗ |
| Je suis toujours disponible après 17 h. | se taire | clair : B3 ✗ |

**Les fausses alertes du test** ont les mêmes causes. Le modèle réagit à des mots sans en voir le contexte :
- « encore » donne B3 et C1 (« Salut, tu as encore ma perceuse ? ») ;
- « tu es » donne A1 (« Tu es un amour. ») ;
- une simple demande donne D3 (« Réponds-moi quand tu as un moment. ») ;
- une phrase qui cite d'autres personnes donne F4.

Les poids équilibrés gonflent aussi les probabilités des têtes rares, réglées à 0,5 faute de positifs en validation. Ce sont les limites attendues d'un sac de mots entraîné sur 480 messages.

## Navigateur

- [app/modele.js](../app/modele.js) reproduit le prétraitement, l'inférence et le score sans dépendance. [app/modele-donnees.js](../app/modele-donnees.js) contient le modèle.
- **Parité** : [app/parite.html](../app/parite.html) compare JavaScript et Python sur 47 cas fictifs. Ils couvrent accents, élisions, capitales, espaces spéciales, émojis, texte vide, ponctuation seule et découpage en phrases. Résultat : **47/47**.
  - Le test `tests/test_parite_js.py` lance la page dans Edge sans interface et lit le résultat dans le journal de la console, car Edge n'écrit pas le DOM sur la sortie standard sous Windows.
  - On a vérifié qu'il échoue quand le JS diverge.
- **Latence** : 0,23 ms par phrase en JavaScript (Edge sans interface, ordinateur portable) et 1 à 2 ms en Python. Il faudra la mesurer sur un téléphone modeste.
- **Démo** : [app/index.html](../app/index.html) s'ouvre directement ou via `python -m http.server 8765 --directory app`.
  - Elle découpe le texte, colore les phrases et liste les critères, ou la famille quand aucun critère n'est sûr.
  - Une politique de sécurité interdit tout appel réseau, et rien n'est conservé.
  - Ni conseils ni navigation au clavier aboutie : ce sera l'étape « démo locale ».

## Reproduire

```sh
python -m venv .venv
.venv/Scripts/python -m pip install -r entrainement/requirements.txt   # Linux, macOS : .venv/bin/python
.venv/Scripts/python -m entrainement.entrainer donnees/v1/base.jsonl --sortie app/modele-donnees.js --rapport entrainement/resultats.json
.venv/Scripts/python -m entrainement.parite app/modele-donnees.js app/parite-attendu.js
.venv/Scripts/python -m unittest discover -s tests
```

La comparaison complète prend environ 15 minutes. Seul l'entraînement dépend de scikit-learn ; le prétraitement, l'augmentation et l'inférence n'utilisent que la bibliothèque standard.

## Ce qui manque

- **Des phrases neutres qui contiennent les mots piégeux** : « toujours », « encore », « tu es », des demandes simples, des propos rapportés, des limites fermes. Ce sont les paires minimales que prévoit [evaluation.md](../docs/evaluation.md). Elles serviront à l'entraînement, sans jamais être tirées du test.
- **Les critères rares** : 18 critères ont moins de 30 occurrences dans la base, et 24 des 48 têtes ont moins de 5 positifs en validation, d'où un seuil par défaut à 0,5. Avec si peu de phrases, la validation (60 messages) ne départage pas bien les réglages.
- **Les propos rapportés** : il faut un trait ou une règle « citation », puisque la taxonomie dit de ne pas les attribuer à l'auteur.

## Prochaines étapes

1. **Intégrer l'article du porteur** sur le nettoyage et l'augmentation de texte (Medium, en R). Il faut son lien.
2. **Tester d'autres variantes** : paires minimales, remplacement de mots neutres par des synonymes, changement de registre (tu ou vous).
3. **Réduire les fausses alertes** :
   - n'afficher un critère que si la tête rouge le confirme ;
   - régler les seuils par validation croisée sur entraînement et validation réunis, plutôt que sur 60 messages ;
   - essayer les traits TF-IDF et des fenêtres autour des mots piégeux.
4. **Préparer la démo locale** : Web Worker, conseils, navigation au clavier, mesures sur téléphone.
