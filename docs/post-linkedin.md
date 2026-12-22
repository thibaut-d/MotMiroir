# Brouillon du post LinkedIn

À compléter avant publication : le coût réel d'un avis, et ce que le LLM a vraiment corrigé dans les exemples.

---

Faut-il un LLM pour chaque phrase ?

J'ai construit MotMiroir, une petite démo qui aide à relire un message délicat avant de l'envoyer. Elle fonctionne en deux temps :

1. Un modèle de 851 Ko tourne dans votre navigateur. Il relit chaque phrase en 0,15 ms environ, gratuitement, et votre texte ne quitte pas votre appareil.
2. Si vous voulez un avis plus fin, vous demandez au LLM. Un clic, un appel, environ [COÛT] centime.

Le petit modèle est un simple sac de mots avec des régressions logistiques. Il repère 73 % des phrases à problème et en colore 8 % à tort. Sur des phrases courtes, souvent écrites pour le piéger, il tombe à 72 % et 23 %.

Il ne comprend rien à ce qu'il lit. « Tu es un amour » l'inquiète, et l'ironie lui échappe. C'est justement là que le second recours devient utile.

Ce que j'en retiens :
• Écrire la règle de décision avant de mesurer change tout. Deux de mes quatre idées n'ont pas passé la mienne.
• Le gain le plus net sur les fausses alertes n'est pas venu de nouvelles données, mais d'une règle d'affichage : ne colorer que si le modèle confirme que la phrase pose problème. De 13 % à 8 %, au prix de quelques phrases manquées.
• Je ne compare pas les scores du petit modèle et du LLM. Les données et leurs étiquettes viennent de LLM : ce serait noter l'élève avec son propre corrigé.

La limite principale : tout a été appris et mesuré sur des messages fictifs. Il reste à voir ce que cela donne avec de vrais messages.

La démo, la méthode et les échecs sont ici : https://motmiroir.seedwy.com

Et vous, où mettez-vous un petit modèle avant le LLM ?
