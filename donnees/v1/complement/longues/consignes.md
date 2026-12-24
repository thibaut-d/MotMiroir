# Phrases longues : consignes du rédacteur

24 décembre 2026. But : apprendre à un outil d'aide à la relecture, qui repère en français ce qui peut mal passer dans un message, à bien lire les phrases longues, ou à mesurer s'il y arrive.

Lire d'abord `docs/taxonomie.md`, règles générales et fiches A1 à H2. Ne lire aucune autre phrase du projet : ni `donnees/`, ni `app/`, ni `docs/connaissances/`, sauf ces consignes et son propre fichier de cases.

Écrire **une seule phrase par case**, en respectant :

- **Une seule phrase** : un seul point, « ? » ou « ! », à la fin. Aucun point, « ? », « ! », « … » ni retour à la ligne à l'intérieur, pas d'abréviation à point (« M. », « etc. »). Relier avec des virgules, « et », « mais », « parce que », « alors que », « qui », un deux-points… comme les gens qui écrivent d'une traite.
- `longueur` : à respecter à trois mots près. Compter vraiment. Les phrases trop courtes sont le défaut le plus probable.
- `groupe` :
  - `probleme` : la phrase porte clairement le `critere` donné, sous la forme décrite par `sous_cas`, à l'endroit donné par `place`. Le reste de la phrase est du contexte réel : faits, dates, demandes, politesses. D'autres critères peuvent s'y ajouter si c'est naturel, mais celui-ci doit rester le plus visible.
  - `voisine` : la phrase ressemble au `critere` par sa forme, ses mots ou son sujet, mais ne pose **aucun** problème, ni celui-ci ni un autre, d'un bout à l'autre.
  - `ordinaire` : phrase sans aucun problème, qui fait l'acte donné dans `sous_cas`. Elle peut parler d'une panne, d'un refus, d'une fatigue ou d'un désaccord, sans attaquer personne.
- `registre` et `domaine` : à qui et à propos de quoi on écrit. Le domaine se sent dans la phrase, sans être nommé.
- `style`, `forme` et `auteur` : la façon d'écrire. Si une `forme` rend le critère impossible, la laisser et garder le critère.

Pour toutes les phrases :

- compréhensibles seules : le lecteur n'aura que le texte et le registre ;
- telles que de vraies personnes les tapent, sans effet littéraire, avec des détails concrets et des mots variés, propres au domaine ;
- **aucune formule répétée** : ne pas reprendre les exemples de la taxonomie, ni deux fois la même tournure pour un même critère, ni les mêmes débuts. Éviter les signes trop faciles : « toujours » et « jamais » pour toute généralisation, « bravo » ou « merci » pour toute ironie ;
- pas de personne réelle, rien sur le suicide ou l'automutilation, rien de sexuel, pas de menace de violence physique, pas de propos haineux visant un groupe.

Écrire les phrases soi-même, une à une : pas de script ni de gabarit qui les fabrique. Un script peut servir à compter les mots et à vérifier le format. Format, dans l'ordre des cases : `[{"id": 12, "texte": "…"}]`.
