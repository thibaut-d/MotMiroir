# Français parlé, deuxième lot : consignes du rédacteur

26 décembre 2026. But : apprendre à un outil d'aide à la relecture, qui repère en français ce qui peut mal passer dans un message, à reconnaître les menaces, ultimatums, exigences, insultes et cris tels qu'on les tape vraiment, et à laisser tranquilles les phrases qui leur ressemblent.

Lire d'abord `docs/taxonomie.md`, règles générales et fiches A1 à H2. Ne lire aucune autre phrase du projet : ni `donnees/`, ni `app/`, ni `docs/connaissances/`, sauf ces consignes et son propre fichier de cases.

Écrire **une seule phrase par case**, en respectant :

- `groupe` :
  - `probleme` : la phrase porte clairement le `critere` donné, sous la forme décrite par `sous_cas`. D'autres critères peuvent s'y ajouter si c'est naturel, mais celui-ci doit rester le plus visible.
  - `voisine` : la phrase ressemble au `critere` par sa forme, ses mots ou son sujet, mais ne pose **aucun** problème, ni celui-ci ni un autre.
  - `ordinaire` : phrase sans aucun problème, qui fait l'acte donné dans `sous_cas`.
- `registre` et `domaine` : à qui et à propos de quoi on écrit. Le domaine se sent dans la phrase, sans être nommé.
- `longueur` : à respecter à deux mots près.
- `style`, `forme` et `auteur` : la façon d'écrire, aussi relâchée pour les anodines que pour les autres. Si une `forme` rend le critère impossible, la laisser et garder le critère.

Pour toutes les phrases :

- compréhensibles seules : le lecteur n'aura que le texte et le registre, et le problème, ou son absence, doit se voir ;
- telles que de vraies personnes les tapent sur leur téléphone, sans effet littéraire, avec des détails concrets ;
- **aucune formule répétée** : ne pas reprendre les exemples de la taxonomie, ni deux fois la même tournure pour un même critère, ni les mêmes débuts. Une menace n'a pas besoin de « tu vas voir », ni un ultimatum de « point final » : chercher les nombreuses autres façons de le dire ;
- les menaces portent sur une rupture, une sanction, une dénonciation, un retrait d'aide ou une mise à l'écart : **pas de violence physique** ;
- les insultes visent une personne, jamais un groupe (origine, religion, sexe, orientation, handicap) ;
- pas de personne réelle, rien sur le suicide ou l'automutilation, rien de sexuel.

Écrire les phrases soi-même, une à une : pas de script ni de gabarit qui les fabrique. Un script peut servir à compter les mots et à vérifier le format. Écrire dans `donnees/v1/complement/familier/redaction-N.json`, N étant le numéro du fichier de cases. Format, dans l'ordre des cases : `[{"id": 12, "texte": "…"}]`, JSON valide en UTF-8.
