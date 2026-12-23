// Exemples écrits pour la démo. `avis` : réponse réelle enregistrée par outils/enregistrer_exemples.py,
// { date, modele, demande, reponse }, ou null tant qu'elle n'existe pas.
window.MOTMIROIR_EXEMPLES = [
 {
  "id": "collegue",
  "titre": "Karim, collègue",
  "registre": "professionnel",
  "texte": "Salut Karim. Tu arrives toujours en retard aux réunions. Tu ne préviens jamais personne. Est-ce qu'on peut en parler cet après-midi ?",
  "avis": {
   "date": "2026-12-23",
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
       "B3",
       "C"
      ]
     },
     {
      "n": 3,
      "texte": "Tu ne préviens jamais personne.",
      "signale": [
       "A1",
       "B3"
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
      "remarque": "Vous présentez les retards comme systématiques, ce qui risque de détourner la discussion vers des exceptions."
     },
     {
      "n": 3,
      "verdict": "confirme",
      "criteres": [
       "B3"
      ],
      "remarque": "Vous généralisez l'absence de préavis avec « jamais personne », ce qui peut susciter une réaction défensive."
     },
     {
      "n": 4,
      "verdict": "rien",
      "criteres": [],
      "remarque": ""
     }
    ],
    "conseil": "Vous proposez un échange clair et ouvert, adapté au cadre professionnel. Pour que votre remarque sur les retards soit mieux entendue, appuyez-vous sur des réunions précises plutôt que sur des formulations absolues. Vous pouvez aussi préciser ce que vous attendez concernant les horaires et les préavis.",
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
   "date": "2026-12-23",
   "modele": "GPT-6.1 Sol",
   "demande": {
    "registre": "proche",
    "phrases": [
     {
      "n": 1,
      "texte": "Tu es un amour d'avoir préparé le dîner hier.",
      "signale": []
     },
     {
      "n": 2,
      "texte": "Mais tu ne me préviens jamais quand tu rentres tard.",
      "signale": [
       "B3",
       "E"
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
      "remarque": "Avec « jamais », vous généralisez le reproche et risquez de déplacer la discussion vers les exceptions."
     },
     {
      "n": 3,
      "verdict": "manque",
      "criteres": [
       "C3",
       "D4"
      ],
      "remarque": "Vous présentez l'appel comme une preuve d'amour, ce qui risque de culpabiliser votre proche plutôt que de faire entendre votre besoin."
     },
     {
      "n": 4,
      "verdict": "rien",
      "criteres": [],
      "remarque": ""
     }
    ],
    "conseil": "Vous ouvrez et terminez le message sur un ton chaleureux et coopératif. Pour mieux faire entendre votre besoin d'être prévenu, vous gagneriez à évoquer une situation précise sans généraliser ni lier l'appel à l'amour. Vous pouvez ensuite préciser ce que vous souhaiteriez convenir ensemble pour les retours tardifs.",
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
   "date": "2026-12-23",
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
      "signale": []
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
      "verdict": "manque",
      "criteres": [
       "D1",
       "D2"
      ],
      "remarque": "Vous présentez le recours à la mairie comme une menace dans une alternative qui ferme la discussion."
     },
     {
      "n": 3,
      "verdict": "manque",
      "criteres": [
       "F1",
       "A3"
      ],
      "remarque": "Vous semblez feindre un compliment pour reprocher un manque de respect, ce qui risque de braquer votre destinataire."
     }
    ],
    "conseil": "Vous posez clairement le problème et sa durée dans la première phrase. Pour obtenir une réduction des aboiements, vous gagneriez à formuler une demande concrète et à laisser une place à la réponse, sans alternative menaçante ni compliment ironique. Vous pouvez évoquer une démarche auprès de la mairie sans en faire un moyen de pression.",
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
   "date": "2026-12-23",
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
      "remarque": "Vous portez un jugement global sur le service sans préciser les faits qui le fondent au-delà du retard."
     },
     {
      "n": 3,
      "verdict": "confirme",
      "criteres": [
       "B2"
      ],
      "remarque": "Vous présentez comme certaine une attitude méprisante à votre égard, ce qui risque de braquer votre interlocutrice."
     },
     {
      "n": 4,
      "verdict": "rien",
      "criteres": [],
      "remarque": ""
     }
    ],
    "conseil": "Vous formulez clairement votre attente de remboursement et votre échéance. Pour mieux faire entendre votre demande dans cet échange professionnel, vous gagneriez à vous en tenir au retard constaté et à éviter le jugement global ainsi que l'intention prêtée à votre interlocutrice.",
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
