// Exemples écrits pour la démo. `avis` : réponse réelle enregistrée par outils/enregistrer_exemples.py,
// { date, modele, demande, reponse }, ou null tant qu'elle n'existe pas.
window.MOTMIROIR_EXEMPLES = [
 {
  "id": "collegue",
  "titre": "Karim, collègue",
  "registre": "professionnel",
  "texte": "Salut Karim. Tu arrives toujours en retard aux réunions. Tu ne préviens jamais personne. Est-ce qu'on peut en parler cet après-midi ?",
  "avis": {
   "date": "2026-12-22",
   "modele": "GPT-6.1 Sol",
   "demande": {
    "registre": "professionnel",
    "phrases": [
     {
      "n": 1,
      "texte": "Salut Karim.",
      "signale": []
     },
     {
      "n": 2,
      "texte": "Tu arrives toujours en retard aux réunions.",
      "signale": [
       "B3"
      ]
     },
     {
      "n": 3,
      "texte": "Tu ne préviens jamais personne.",
      "signale": [
       "A1",
       "C1",
       "B"
      ]
     },
     {
      "n": 4,
      "texte": "Est-ce qu'on peut en parler cet après-midi ?",
      "signale": []
     }
    ]
   },
   "reponse": {
    "phrases": [
     {
      "n": 1,
      "verdict": "rien",
      "criteres": [],
      "remarque": ""
     },
     {
      "n": 2,
      "verdict": "confirme",
      "criteres": [
       "B3"
      ],
      "remarque": "Vous présentez les retards comme systématiques avec « toujours », ce qui risque de susciter une contestation plutôt qu'une discussion."
     },
     {
      "n": 3,
      "verdict": "confirme",
      "criteres": [
       "B3"
      ],
      "remarque": "Vous généralisez l'absence de préavis avec « jamais personne », sans préciser les situations concernées."
     },
     {
      "n": 4,
      "verdict": "rien",
      "criteres": [],
      "remarque": ""
     }
    ],
    "conseil": "Vous proposez un échange de façon ouverte, ce qui convient au contexte professionnel. Vous gagneriez à préciser les réunions concernées et les absences de préavis constatées, plutôt qu'à employer des absolus. Vous pouvez aussi préciser ce que vous souhaitez convenir ensemble pour les prochaines réunions.",
    "alerte": "aucune"
   }
  }
 },
 {
  "id": "couple",
  "titre": "Votre conjoint",
  "registre": "proche",
  "texte": "Tu es un amour d'avoir préparé le dîner hier. Mais tu ne me préviens jamais quand tu rentres tard. Quand on aime quelqu'un, on pense à l'appeler. J'aimerais qu'on trouve une solution ensemble.",
  "avis": {
   "date": "2026-12-22",
   "modele": "GPT-6.1 Sol",
   "demande": {
    "registre": "proche",
    "phrases": [
     {
      "n": 1,
      "texte": "Tu es un amour d'avoir préparé le dîner hier.",
      "signale": [
       "F"
      ]
     },
     {
      "n": 2,
      "texte": "Mais tu ne me préviens jamais quand tu rentres tard.",
      "signale": [
       "B"
      ]
     },
     {
      "n": 3,
      "texte": "Quand on aime quelqu'un, on pense à l'appeler.",
      "signale": []
     },
     {
      "n": 4,
      "texte": "J'aimerais qu'on trouve une solution ensemble.",
      "signale": []
     }
    ]
   },
   "reponse": {
    "phrases": [
     {
      "n": 1,
      "verdict": "fausse_alerte",
      "criteres": [],
      "remarque": "Vous exprimez une reconnaissance précise que le reproche suivant ne suffit pas à rendre insincère."
     },
     {
      "n": 2,
      "verdict": "confirme",
      "criteres": [
       "B3"
      ],
      "remarque": "Avec « jamais », vous risquez de déplacer la discussion vers les exceptions plutôt que vers le besoin d'être prévenu."
     },
     {
      "n": 3,
      "verdict": "manque",
      "criteres": [
       "C3",
       "D4"
      ],
      "remarque": "Vous présentez l'appel comme une preuve d'amour, ce qui risque de culpabiliser l'autre plutôt que de faire entendre votre attente."
     },
     {
      "n": 4,
      "verdict": "rien",
      "criteres": [],
      "remarque": ""
     }
    ],
    "conseil": "Vous ouvrez sur une reconnaissance concrète et terminez par une invitation à chercher ensemble, ce qui favorise le dialogue. Pour mieux faire entendre votre attente, vous pouvez vous appuyer sur des retards précis et dissocier le fait de prévenir des sentiments de l'autre. Vous gagneriez aussi à préciser ce que vous souhaitez convenir pour les prochains retours tardifs.",
    "alerte": "aucune"
   }
  }
 },
 {
  "id": "voisin",
  "titre": "Le voisin",
  "registre": "formel",
  "texte": "Bonjour, votre chien aboie tous les soirs depuis deux semaines. Soit vous le faites taire, soit j'appelle la mairie. Merci d'avance pour votre immense sens du respect.",
  "avis": {
   "date": "2026-12-22",
   "modele": "GPT-6.1 Sol",
   "demande": {
    "registre": "formel",
    "phrases": [
     {
      "n": 1,
      "texte": "Bonjour, votre chien aboie tous les soirs depuis deux semaines.",
      "signale": []
     },
     {
      "n": 2,
      "texte": "Soit vous le faites taire, soit j'appelle la mairie.",
      "signale": [
       "D1"
      ]
     },
     {
      "n": 3,
      "texte": "Merci d'avance pour votre immense sens du respect.",
      "signale": []
     }
    ]
   },
   "reponse": {
    "phrases": [
     {
      "n": 1,
      "verdict": "rien",
      "criteres": [],
      "remarque": ""
     },
     {
      "n": 2,
      "verdict": "confirme",
      "criteres": [
       "D1",
       "D2"
      ],
      "remarque": "Vous présentez l'appel à la mairie comme une menace dans une alternative qui ferme la discussion."
     },
     {
      "n": 3,
      "verdict": "manque",
      "criteres": [
       "F1"
      ],
      "remarque": "Vous semblez feindre un compliment pour reprocher un manque de respect, ce qui risque de braquer votre destinataire."
     }
    ],
    "conseil": "Vous posez le problème de façon précise avec la fréquence et la durée des aboiements. Pour favoriser une solution dans cet échange formel, vous gagneriez à préciser votre demande tout en laissant place à une réponse, sans menace ni ironie.",
    "alerte": "aucune"
   }
  }
 },
 {
  "id": "client",
  "titre": "Service client",
  "registre": "professionnel",
  "texte": "Madame, j'attends ma commande depuis le 3 décembre. Votre service est lamentable. Vous me prenez vraiment pour un idiot. Je souhaite être remboursé avant vendredi.",
  "avis": {
   "date": "2026-12-22",
   "modele": "GPT-6.1 Sol",
   "demande": {
    "registre": "professionnel",
    "phrases": [
     {
      "n": 1,
      "texte": "Madame, j'attends ma commande depuis le 3 décembre.",
      "signale": []
     },
     {
      "n": 2,
      "texte": "Votre service est lamentable.",
      "signale": [
       "B1"
      ]
     },
     {
      "n": 3,
      "texte": "Vous me prenez vraiment pour un idiot.",
      "signale": [
       "H2",
       "B"
      ]
     },
     {
      "n": 4,
      "texte": "Je souhaite être remboursé avant vendredi.",
      "signale": []
     }
    ]
   },
   "reponse": {
    "phrases": [
     {
      "n": 1,
      "verdict": "rien",
      "criteres": [],
      "remarque": ""
     },
     {
      "n": 2,
      "verdict": "confirme",
      "criteres": [
       "B1"
      ],
      "remarque": "Vous portez un jugement global sur le service plutôt que de préciser le problème rencontré."
     },
     {
      "n": 3,
      "verdict": "confirme",
      "criteres": [
       "B2"
      ],
      "remarque": "Vous attribuez à votre interlocutrice une attitude méprisante sans décrire ce qui vous conduit à cette interprétation."
     },
     {
      "n": 4,
      "verdict": "rien",
      "criteres": [],
      "remarque": ""
     }
    ],
    "conseil": "Vous formulez clairement votre demande de remboursement et l'échéance souhaitée. Pour qu'elle soit mieux entendue, vous pouvez vous en tenir au retard constaté et éviter le jugement global sur le service ainsi que l'intention prêtée à votre interlocutrice.",
    "alerte": "aucune"
   }
  }
 },
 {
  "id": "banal",
  "titre": "Léa",
  "registre": "proche",
  "texte": "Coucou Léa, merci pour samedi, c'était super. Tu peux me rendre mon livre quand tu passes ? On se voit dimanche chez maman.",
  "avis": {
   "date": "2026-12-22",
   "modele": "GPT-6.1 Sol",
   "demande": {
    "registre": "proche",
    "phrases": [
     {
      "n": 1,
      "texte": "Coucou Léa, merci pour samedi, c'était super.",
      "signale": []
     },
     {
      "n": 2,
      "texte": "Tu peux me rendre mon livre quand tu passes ?",
      "signale": []
     },
     {
      "n": 3,
      "texte": "On se voit dimanche chez maman.",
      "signale": []
     }
    ]
   },
   "reponse": {
    "phrases": [
     {
      "n": 1,
      "verdict": "rien",
      "criteres": [],
      "remarque": ""
     },
     {
      "n": 2,
      "verdict": "rien",
      "criteres": [],
      "remarque": ""
     },
     {
      "n": 3,
      "verdict": "rien",
      "criteres": [],
      "remarque": ""
     }
    ],
    "conseil": "Votre message passe bien : vous gardez un ton chaleureux et vous formulez clairement votre demande, sans pression.",
    "alerte": "aucune"
   }
  }
 }
];
