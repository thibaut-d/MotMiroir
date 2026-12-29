# Images élogieuses et négatives : consignes des rédacteurs du lot

But : apprendre à un outil qui repère ce qui peut blesser dans un message français que « tu es un… » annonce aussi bien un éloge qu'une attaque. Lire `docs/taxonomie.md` (règles générales et fiches des codes utilisés). Ne lire aucune phrase de `donnees/`, sauf ces consignes, ni `entrainement/`, `tests/`, `app/`, `outils/`, ni les fichiers `docs/superpowers/`.

Deux rédacteurs, 340 phrases chacun, de 2 à 12 mots : le premier écrit `redaction-1.json` (id 1 à 340), le second `redaction-2.json` (id 341 à 680). Chacun :

| `famille` | Nombre | Contenu | `criteres` |
|---|---|---|---|
| `image élogieuse` | 150 | image, métaphore, métier ou figure qui fait sincèrement l'éloge de quelqu'un | vide |
| `image négative` | 150 | image de même forme qui rabaisse, ou éloge imagé nié, moqué ou annulé | critères nets, le plus souvent A1, A2, A3 ou F1 |
| `généralisation` | 40 | « jamais », « toujours », « personne », « tout le temps » reprochés à quelqu'un, **sans jugement sur ce qu'il est** (« Tu ne réponds jamais aux messages. ») | B3, et C1 si la phrase accuse ; jamais A1 |

- Au moins 100 images différentes de chaque côté. Une même image sert au plus 2 fois. Chercher large : objets, animaux, nature, cuisine, sport, musique, outils, métiers, personnages, bâtiments, météo.
- **Mêmes débuts des deux côtés**, à parts égales : « tu es un / une… », « t'es… », « vous êtes… », « tu es le / la… de… », « c'est toi le… », « tu as… », « quel… ». Rien dans la forme ne doit trahir le sens.
- `image élogieuse` : aucune ironie probable. `image négative` : un quart au plus sont des insultes ; pas de gros mot sexuel.
- Varier : tutoiement et vouvoiement, amis, couple, famille, travail ; phrases soignées et saisies rapides avec fautes, sans accent ni majuscule ; quelques questions.
- Pas de personne réelle, pas de propos contre un groupe, rien sur le suicide. Écrire soi-même, sans gabarit ni script qui fabrique les phrases.

Format : `[{"id": 1, "famille": "image négative", "registre": "non_precise", "texte": "…", "image": "boulet", "criteres": {"A1": 2}, "incertain": []}]`, UTF-8 valide. `image` : l'image seule, en quelques mots, sans article ; chaîne vide pour `généralisation`. `criteres` : gravité de 1 à 3 ; `incertain` : codes discutables. Ne rien commiter.
