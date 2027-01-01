# Brouillon du post LinkedIn

Statut au 1er janvier 2027 : texte choisi par le porteur, qui le publiera lui-même. Image à joindre : `docs/post-linkedin.png`, une capture de l'appli. La joindre évite la carte d'aperçu du lien.

Il remplace la version du 31 décembre (dans l'historique Git), jugée trop longue et pas assez naturelle. « Ils se trompent plus qu'un LLM » est une impression tirée des essais, pas une comparaison chiffrée. Les 60 fois sont une estimation, expliquée sur la page L'expérience. `tests/test_textes.py` échoue si l'exemple, la raison affichée ou ce chiffre ne correspondent plus au site.

---

« Tu arrives toujours en retard aux réunions. »

Faut-il vraiment un LLM pour voir que cette phrase va mal passer ?

J'ai ressorti un vieux projet pour vérifier. Deux micro-modèles, directement dans le navigateur, repèrent la phrase et expliquent le problème : « Généralisation. Dites plutôt quand, ou combien de fois. » Ensuite, c'est vous qui réécrivez.

Ils se trompent plus qu'un LLM, surtout sur l'ironie. Mais d'après mes estimations, ils consomment environ 60 fois moins d'électricité, et votre texte reste sur votre appareil.

Je ne dis pas qu'il faut jeter les LLM. Juste qu'on n'en a pas besoin partout.

Essayez de le piéger : https://pesemots.seedwy.com
