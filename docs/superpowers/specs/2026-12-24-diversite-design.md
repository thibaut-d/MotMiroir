# Diversité : moins de fausses alertes, et les capitales

Demandé par le porteur le 24 décembre 2026, après l'adoption de q. Écrit avant la rédaction des phrases.

## Pourquoi

Sur la base de référence, q colore à tort une anodine sur cinq (253 sur 1 244). H1 (capitales, « !!! ») est la seule classe en baisse visible : 26 sur 39, contre 29.

## Ce qu'on ajoute

3 000 cases tirées par programme (`outils/diversite.py`), dix rédacteurs, une annotation à l'aveugle par un autre LLM ; une phrase dont l'annotation contredit le statut est écartée.

| Groupe | Cases |
|---|---|
| Ordinaires, 24 actes de parole | 1 520 |
| Voisines anodines, 25 par critère, plus 120 en capitales ou « !!! » de joie ou d'urgence | 895 |
| À problème, 15 par critère, plus 120 pour H1 | 585 |

Les phrases à problème évitent qu'un sujet, un mot nouveau ou un style annonce à lui seul une phrase anodine.

## Garder la base de référence honnête

- Elle n'est ni lue, ni montrée aux rédacteurs, ni apprise. Seuls ses totaux publiés ont orienté ce lot.
- Autres sujets, autres actes, autres mots : aucun mot proposé pour elle n'est proposé ici.
- Une phrase trop proche d'une des siennes est écartée.
- Restent communs : la taxonomie, les longueurs, les styles et la méthode. Le gain mesuré peut donc être un peu flatteur. C'est le deuxième usage de cette base pour décider.

## Mesure et règle

Deux variantes, seuil calibré comme d'habitude (4,4 % hors pli) : **s**, chaque phrase ajoutée pèse comme dans q ; **t**, l'ajout garde le poids total qu'il a dans q. Elles sont comparées au modèle en ligne, q, par les quatre conditions de la base de référence, inchangées. S'il y en a deux, la meilleure note l'emporte.

Si un critère recule nettement, on enrichit ce critère et on remesure. Les plis et les anciens contrôles sont affichés, sans décider. Le contrôle « vocabulaire » reste fermé.

## Résultat : s et t acceptées, s retenue

2 876 phrases gardées sur 3 000 : 123 désaccords avec l'annotateur et une phrase trop proche d'une autre écartés. 2 348 anodines et 528 à problème, dont 118 portent H1.

| Base de référence | q, en ligne | s | t |
|---|---|---|---|
| Seuil calibré | 0,446 | 0,428 | 0,434 |
| Repérées, sur 1 096 | 886 | 890 | 883 |
| Bien nommées, sur 1 096 | 496 | 579 | 578 |
| Anodines colorées, sur 1 244 | 253 | 213 | 215 |
| dont ordinaires, sur 615 ; voisines, sur 606 | 125 ; 112 | 102 ; 97 | 105 ; 96 |
| H1 repérées, sur 39 | 26 | 30 | 30 |
| Écart de note, points (95 %) | | +3,3 (1,3 à 5,4) | +2,5 (0,6 à 4,6) |
| Critères en recul net | | aucun | aucun |
| Ko compressés | 1 210 | 1 324 | 1 299 |

Les quatre conditions sont remplies par les deux ; s a la meilleure note.

**Plis, pour information.** s : problèmes repérés −0,1 point, fausses alertes −0,3, objectif −0,004, précision −1,0 ; tous ces intervalles contiennent zéro. Les plus fortes baisses par critère : C3 −5,0 points, B2 −4,3, F4 −2,8. La base de référence ne les confirme pas (C3 : 35 et 35 sur 40 ; B2 : 32 puis 34 sur 39 ; F4 : 36 puis 35 sur 39).

**Anciens contrôles déjà ouverts, pour information.** Problèmes colorés : 423 sur 444, contre 414. Anodines colorées : 83 sur 297, contre 76. Le gain sur les anodines ne s'y retrouve donc pas, comme pour q. La cause n'est pas établie ; le lot diversité partage la méthode de rédaction de la base de référence, ce qui peut flatter le gain mesuré.

## Adoption de s (24 décembre 2026)

Le porteur a accepté l'adoption, après avoir vu les réserves ci-dessus. Le modèle livré est refait par `entrainement.mesure_vocabulaire --adopter` ; ses poids et son seuil (0,428) sont ceux du s mesuré ici. L'exemple « voisin » de la page a reçu un nouvel avis du LLM, car le modèle y signale maintenant D1.
