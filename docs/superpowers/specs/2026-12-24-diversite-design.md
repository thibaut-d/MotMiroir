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
