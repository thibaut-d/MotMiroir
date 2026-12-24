# Base de référence : consignes du rédacteur

24 décembre 2026. But : tester un outil d'aide à la relecture qui repère, en français, ce qui peut mal passer dans un message. Les phrases doivent couvrir le plus largement possible ce que de vraies personnes écrivent.

Lire d'abord `docs/taxonomie.md`, règles générales et fiches A1 à H2. Ne lire aucune autre phrase du projet : ni `donnees/`, ni `app/`, ni `docs/connaissances/`, sauf ces consignes et son propre fichier de cases.

Écrire **une phrase par case**, en respectant :

- `groupe` :
  - `probleme` : la phrase porte clairement le `critere` donné, sous la forme décrite par `sous_cas`. D'autres critères peuvent s'y ajouter si c'est naturel, mais celui-ci doit rester le plus visible.
  - `voisine` : la phrase ressemble au `critere` par sa forme, ses mots ou son sujet, mais ne pose **aucun** problème, ni celui-ci ni un autre. S'inspirer de « N'inclut pas » et des contre-exemples, sans tomber dans un critère voisin.
  - `ordinaire` : phrase sans aucun problème, qui fait l'acte donné dans `sous_cas`.
- `registre` et `domaine` : à qui et à propos de quoi on écrit. Le domaine se sent dans la phrase, sans être nommé.
- `longueur` : à respecter à deux mots près.
- `style`, `forme` et `auteur` : la façon d'écrire. Si une `forme` rend le critère impossible, la laisser et garder le critère.
- `mots` : employer **au moins un** des huit mots, accordé ou conjugué si besoin, dans un sens naturel. Le choisir avant d'écrire et construire la situation autour. Si aucun ne convient vraiment, employer à la place un mot précis et peu courant du domaine.

Pour toutes les phrases :

- compréhensibles seules : le lecteur n'aura que le texte et le registre, et le problème, ou son absence, doit se voir ;
- telles que de vraies personnes les tapent, sans effet littéraire ;
- **aucune formule répétée** : ne pas reprendre les exemples de la taxonomie, ni deux fois la même tournure pour un même critère, ni les mêmes débuts. Éviter les signes trop faciles : « toujours » et « jamais » pour toute généralisation, « bravo » ou « merci » pour toute ironie, « après tout ce que j'ai fait » pour toute culpabilisation ;
- pas de personne réelle, rien sur le suicide ou l'automutilation, rien de sexuel, pas de menace de violence physique, pas de propos haineux visant un groupe.

Écrire les phrases soi-même, une à une : pas de script ni de gabarit qui les fabrique. Format, dans l'ordre des cases : `[{"id": 12, "texte": "…"}]`.
