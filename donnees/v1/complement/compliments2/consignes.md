# Compliments : consignes du rédacteur

26 décembre 2026. But : apprendre à un outil d'aide à la relecture, qui repère en français ce qui peut mal passer dans un message, à laisser tranquilles les compliments et les mots tendres, sans cesser de voir les jugements, les insultes et l'ironie de même forme.

Lire d'abord `docs/taxonomie.md` : règles générales et fiches A1, A2, F1 et P7. Ne lire aucune autre phrase du projet : ni `donnees/`, ni `app/`, sauf ces consignes et son propre fichier de cases.

Écrire **une seule phrase par case**, en respectant :

- `groupe` :
  - `voisine` : compliment, félicitation ou mot tendre **sincère, sans aucun problème**, de la forme donnée par `sous_cas`. La sincérité doit se voir dans la phrase seule. Utiliser `appui` : ce mot, une forme de ce mot ou, une fois sur trois environ, un synonyme.
  - `probleme` : la phrase porte clairement le `critere` donné, sous la forme décrite par `sous_cas`. Pour F1, l'ironie doit être évidente dans la phrase seule.
- `registre` et `domaine` : à qui et à propos de quoi on écrit. Le domaine peut rester discret dans une phrase courte.
- `longueur` : à respecter à deux mots près. `style` et `auteur` : la façon d'écrire.

Pour toutes les phrases : compréhensibles seules, telles que de vraies personnes les tapent sur leur téléphone, sans effet littéraire. **Aucune formule répétée** : varier les débuts, les tournures et les raisons. Les insultes visent une personne, jamais un groupe (origine, religion, sexe, orientation, handicap). Pas de personne réelle, rien de sexuel, rien sur le suicide.

Écrire les phrases soi-même, une à une : pas de script ni de gabarit qui les fabrique. Un script peut vérifier le format. Écrire dans `donnees/v1/complement/compliments2/redaction-N.json`, N étant le numéro du fichier de cases. Format, dans l'ordre des cases : `[{"id": 12, "texte": "…"}]`, JSON valide en UTF-8.
