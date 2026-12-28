# Jugements, remerciements et compliments : consignes du rédacteur

28 décembre 2026. But : apprendre à un outil d'aide à la relecture, qui repère en français ce qui peut mal passer dans un message, à nommer le bon problème, sans ajouter « jugement sur la personne » à tort, et à distinguer un remerciement sincère d'un remerciement ironique.

Lire d'abord `docs/taxonomie.md` : règles générales et fiches A1, A2, B1, B3, F1, F3, H1 et P7. Ne lire aucune autre phrase du projet : ni `donnees/`, ni `app/`, ni `docs/superpowers/`, sauf ces consignes et son propre fichier de cases.

Écrire **une seule phrase par case**, en respectant :

- `groupe` :
  - `probleme` : la phrase porte clairement le `critere` donné, sous la forme décrite par `sous_cas`. **Sauf pour A1, ne nommer aucun trait de caractère, de compétence ou de valeur** : la phrase ne doit pas relever aussi de A1. Pour A1, le trait est nommé, sans mot injurieux. Pour F1, l'ironie est évidente dans la phrase seule. Pour H1, l'intensité graphique accompagne un message tendu.
  - `voisine` : phrase **sans aucun problème**, de la forme donnée par `sous_cas`. Un compliment ou un remerciement est sincère, et cela se voit dans la phrase seule. Si la case a un `appui`, utiliser ce mot, une forme de ce mot ou, une fois sur trois environ, un synonyme.
- `registre` et `domaine` : à qui et à propos de quoi on écrit. Le domaine peut rester discret dans une phrase courte.
- `longueur` : à respecter à deux mots près. `style` et `auteur` : la façon d'écrire.

Pour toutes les phrases : compréhensibles seules, telles que de vraies personnes les tapent sur leur téléphone, sans effet littéraire. **Aucune formule répétée** : varier les débuts, les tournures et les raisons. Les insultes visent une personne, jamais un groupe (origine, religion, sexe, orientation, handicap). Pas de personne réelle, rien de sexuel, rien sur le suicide.

Écrire les phrases soi-même, une à une : pas de script ni de gabarit qui les fabrique. Un script peut vérifier le format. Écrire dans `donnees/v1/complement/jugements/redaction-N.json`, N étant le numéro du fichier de cases. Format, dans l'ordre des cases : `[{"id": 12, "texte": "…"}]`, JSON valide en UTF-8.
