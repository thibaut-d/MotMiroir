# Annotation humaine d'un échantillon

> **En attente.** Le démonstrateur n'a pas d'annotateurs humains disponibles : cet échantillon sera le premier lot proposé dans l'outil de relecture collaborative, quand il sera en ligne. La feuille CSV et le script restent utilisables entre-temps par toute personne volontaire.

Les deux pilotes ont montré que deux LLM s'accordent très bien avec le guide ([lot 2](../2026-12-17-pilote-annotation/lot2/README.md) : kappa 0,95 sur « rouge ou non »). Ce sont deux modèles Claude : leur accord ne dit rien de l'accord avec des personnes. Cet échantillon sert à le mesurer, et à préparer la pondération du score.

## Ce qu'on mesure

1. **L'accord humain–LLM** : phrase rouge ou non, familles, critères exacts.
2. **L'accord entre humains**, si deux personnes annotent indépendamment.
3. **La gêne ressentie** (colonne `gene`, de 0 à 3) face à la gravité annotée. C'est la première donnée qui permettra de régler la pondération des critères (question ouverte 2 de la taxonomie) : un critère dont la gravité 2 suscite peu de gêne pèsera moins.

## Échantillon

16 messages, 62 phrases, tirés du [lot 2](../2026-12-17-pilote-annotation/lot2/messages.json) : 5 en registre proche, 5 en professionnel, 6 en formel. Choix :

| Raison | Messages |
|---|---|
| Désaccord entre les deux LLM sur au moins une phrase | 2, 5, 10, 20, 21, 23, 32, 41, 43 |
| Critères nets sur lesquels les LLM s'accordent | 7, 33 |
| Sous-affirmation seule (famille G) | 27, 37 |
| Sans problème selon leur rédacteur | 6, 22, 36 |

L'échantillon surreprésente volontairement les cas difficiles : l'accord mesuré ici sera plus bas que sur des messages tout-venant.

## Consignes pour l'annotateur

Durée estimée : 1 h 30 à 2 h, dont 30 minutes pour lire la taxonomie.

1. Lire dans [la taxonomie](../../docs/taxonomie.md) : « Règles générales d'annotation », « Échelle générale de gravité », « Annotation par registre », puis parcourir les fiches. L'aide-mémoire [codes.md](codes.md) donne une ligne par code.
2. Ouvrir [feuille.csv](feuille.csv) dans un tableur (séparateur point-virgule, UTF-8). Une ligne par phrase ; les phrases d'un même message se suivent. Lire le message entier et sa situation avant d'annoter ses phrases.
3. Remplir pour chaque phrase :
   - `criteres` : les codes A1 à H2 présents, avec leur gravité, séparés par des espaces : `B3:2 C1:1`. Vide si aucun.
   - `atouts` : les codes P1 à P7, avec leur niveau : `P1:2 P4:1`. Vide si aucun.
   - `gene` : **à remplir avant de chercher les codes**, à l'instinct. À quel point cette phrase risque-t-elle de mal passer auprès de son destinataire, dans ce registre ? 0 pas du tout, 1 un peu, 2 nettement, 3 fortement. La fermeté ou une demande nette ne sont pas de la gêne.
   - `commentaire` : hésitations, code envisagé puis écarté, désaccord avec le guide.
4. Ne pas consulter les annotations des LLM avant d'avoir fini, ni un autre annotateur.
5. Enregistrer sous `feuille-<initiales>.csv` dans ce dossier.

Les indicateurs de message (famille I) ne sont pas demandés : ils portent sur le message entier et sont trop rares dans l'échantillon.

## Comparaison

```powershell
python -m outils.annotation_humaine comparer experiences/2026-12-18-annotation-humaine/feuille-XX.csv experiences/2026-12-18-annotation-humaine/annotations-opus.json
```

Le script refuse une feuille qui contient un code invalide, et indique la ligne. La référence LLM est [annotations-opus.json](annotations-opus.json) : les 16 messages réannotés avec le guide actuel, celui que lit l'annotateur humain. Les annotations du lot 2 ont été faites avec une version antérieure du guide.
