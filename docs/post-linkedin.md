# Brouillon du post LinkedIn

Statut au 22 décembre 2026 : texte accepté, publication reportée à une période plus propice, choisie par le porteur.

Vérifié le 22 décembre 2026 sur 15 vrais appels à GPT-6.1 Sol : de 0,14 à 0,74 centime par avis, et le LLM corrige bien le compliment et l'ironie des exemples. Le lien ne marche qu'après la mise en ligne.

**À corriger si la version 3 du modèle est mise en ligne** (le texte ci-dessous décrit la version 2) : 753 Ko au lieu de 851 ; 78 % et 4 % au lieu de 73 % et 8 % ; remplacer la phrase sur les 60 messages par « Sur des phrases plus difficiles, mises de côté, c'est encore 24 %. » ; « Tout repose sur des messages fictifs » devient inexact, car le modèle apprend aussi sur un corpus de 2021.

---

J'aime les LLM, mais je n'ai pas envie d'en appeler un à chaque phrase.

Alors j'ai construit MotMiroir, une démo qui aide à relire un message délicat avant de l'envoyer.

Un modèle de 851 Ko tourne d'abord dans votre navigateur. Il relit chaque phrase, gratuitement, sans rien envoyer. Si vous voulez un avis plus fin, vous demandez au LLM : un clic, moins d'un centime.

Mon petit modèle ne comprend rien à ce qu'il lit. « Tu es un amour » l'inquiète, et l'ironie lui échappe. En validation croisée, il repère quand même 73 % des phrases à problème et colore à tort 8 % des phrases anodines. Sur 60 messages mis de côté, mesurés avant mes derniers réglages, c'était plutôt 20 %.

Ce qui m'a le plus servi : écrire ma règle de décision avant de mesurer. Plusieurs de mes idées n'y ont pas survécu, et je les raconte aussi.

Tout repose sur des messages fictifs, écrits et étiquetés par des LLM. Il me reste à voir ce que cela donne dans la vraie vie.

À essayer ici : https://motmiroir.seedwy.com

Quelle phrase arrive à le piéger ?
