# Brouillon du post LinkedIn

Statut au 22 décembre 2026 : texte accepté, publication reportée à une période plus propice, choisie par le porteur.

Vérifié le 22 décembre 2026 sur 15 vrais appels à GPT-6.1 Sol : de 0,14 à 0,74 centime par avis, et le LLM corrige bien le compliment et l'ironie des exemples. Le site est en ligne.

**Deux paragraphes repris le 31 décembre 2026** pour la relecture à deux vitesses : « Un premier modèle… » et « Aucun des deux… ». À relire par le porteur. Chiffres mis à jour le même jour avec le nouveau modèle de langue : les 88 % et 10 % viennent du contrôle 11 (582 phrases fictives, surtout des cas difficiles, sans destinataire précisé) : c'est la mesure la plus sévère, sur des phrases qui n'ont servi ni à l'apprentissage ni aux réglages. **Début repris le 1er janvier 2027**, à relire aussi : le porteur veut qu'on comprenne que l'appli explique et suggère, et qu'on réécrit soi-même au lieu de le demander à ChatGPT. Le reste du texte n'a pas changé. La phrase sur les données d'apprentissage a été retirée à sa demande ; la page Méthode les décrit. `tests/test_textes.py` échoue si un chiffre ou l'exemple devient faux.

---

J'aime les LLM, mais je n'ai pas envie de leur faire écrire mes messages à ma place.

Alors j'ai construit Le pèse-mots, une démo qui aide à relire un message délicat avant de l'envoyer. Elle montre la phrase qui peut coincer, explique pourquoi et suggère une piste. Elle ne réécrit rien : c'est vous qui trouvez vos mots.

Un premier modèle de 1,6 Mo tourne dans votre navigateur et colore chaque phrase tout de suite. Un second, d'environ 64 Mo, se charge ensuite et corrige ses couleurs. C'est gratuit, et votre texte ne quitte pas votre appareil. Si vous voulez un avis plus fin, vous demandez au LLM, qui consomme sans doute bien plus d'électricité.

Aucun des deux ne comprend vraiment ce qu'il lit. « Tu es un sorcier du clavier » les inquiète, et l'ironie leur échappe parfois. Sur 582 phrases difficiles, inventées pour les tester et jamais vues avant, ils repèrent ensemble 88 % des messages désagréables, mais colorent à tort 10 % des messages innocents.

Ce qui m'a le plus servi : écrire ma règle de décision avant de mesurer. Plusieurs de mes idées n'y ont pas survécu, et je les raconte aussi.

Je ne l'ai pas encore mesuré sur de vrais messages. Il me reste à voir ce que cela donne dans la vraie vie.

À essayer ici : https://pesemots.seedwy.com

Quelle phrase arrive à le piéger ?
