# Brouillon du post LinkedIn

Statut au 22 décembre 2026 : texte accepté, publication reportée à une période plus propice, choisie par le porteur.

Vérifié le 22 décembre 2026 sur 15 vrais appels à GPT-6.1 Sol : de 0,14 à 0,74 centime par avis, et le LLM corrige bien le compliment et l'ironie des exemples. Le site est en ligne.

**Chiffres et exemple repris le 30 décembre 2026**, d'après la version 11 du modèle (nom repris le 26). Le reste du texte n'a pas changé. À relire par le porteur : la phrase sur les 79 %, les 16 % et les 12 %, et l'exemple « Tu es un sorcier du clavier », qui remplace « Tu es un puits de science », mieux compris maintenant. La phrase sur les données d'apprentissage a été retirée à sa demande ; la page Méthode les décrit. `tests/test_textes.py` échoue si un chiffre ou l'exemple devient faux.

---

J'aime les LLM, mais je n'ai pas envie d'en appeler un à chaque phrase.

Alors j'ai construit Le pèse-mots, une démo qui aide à relire un message délicat avant de l'envoyer.

Un modèle de 1,6 Mo tourne d'abord dans votre navigateur. Il relit chaque phrase, gratuitement, sans rien envoyer. Si vous voulez un avis plus fin, vous demandez au LLM : un clic, moins d'un centime.

Mon petit modèle ne comprend rien à ce qu'il lit. « Tu es un sorcier du clavier » l'inquiète, et l'ironie lui échappe. En validation croisée, il repère quand même 79 % des phrases à problème et colore à tort 16 % des phrases sans problème. Sur des phrases plus variées, c'est 12 %.

Ce qui m'a le plus servi : écrire ma règle de décision avant de mesurer. Plusieurs de mes idées n'y ont pas survécu, et je les raconte aussi.

Je ne l'ai pas encore mesuré sur de vrais messages. Il me reste à voir ce que cela donne dans la vraie vie.

À essayer ici : https://pesemots.seedwy.com

Quelle phrase arrive à le piéger ?
