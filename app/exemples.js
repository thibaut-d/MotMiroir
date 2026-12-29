// Exemples écrits pour la démo. `avis` : réponse réelle enregistrée par outils/enregistrer_exemples.py,
// { date, modele, demande, reponse }, ou null tant qu'elle n'existe pas.
window.MOTMIROIR_EXEMPLES = [
 {
  "id": "collegue",
  "titre": "Karim, collègue",
  "registre": "professionnel",
  "texte": "Salut Karim. Tu arrives toujours en retard aux réunions. Tu ne préviens jamais personne. Est-ce qu'on peut en parler cet après-midi ?",
  "avis": {
   "date": "2026-12-29",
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
       "B3",
       "B4"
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
      "remarque": "Vous généralisez les retards avec « toujours », ce qui risque de détourner la discussion vers les exceptions."
     },
     {
      "n": 3,
      "verdict": "confirme",
      "criteres": [
       "B3"
      ],
      "remarque": "Vous formulez un constat absolu avec « jamais personne », qui peut être reçu comme un reproche excessif."
     },
     {
      "n": 4,
      "verdict": "rien",
      "criteres": [],
      "remarque": ""
     }
    ],
    "conseil": "Vous proposez clairement un échange, ce qui facilite la discussion. Pour que votre remarque soit mieux entendue dans ce cadre professionnel, vous pouvez vous appuyer sur des retards précis et indiquer ce que vous attendez concernant la ponctualité et la façon de prévenir.",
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
       "B3"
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
      "remarque": "Vous utilisez « jamais », ce qui peut transformer un problème précis en reproche général."
     },
     {
      "n": 3,
      "verdict": "manque",
      "criteres": [
       "C3",
       "F2"
      ],
      "remarque": "Vous liez implicitement l'appel à une preuve d'amour, ce qui peut culpabiliser l'autre."
     },
     {
      "n": 4,
      "verdict": "rien",
      "criteres": [],
      "remarque": ""
     }
    ],
    "conseil": "Vous ouvrez avec une attention positive et terminez par une invitation à chercher ensemble une solution. Pour être mieux entendu, vous pouvez vous appuyer sur des retours tardifs précis et préciser ce que vous souhaiteriez comme information, sans mettre l'amour en jeu.",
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
   "date": "2026-12-29",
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
      "remarque": "Vous présentez le recours à la mairie comme une menace dans une alternative qui ferme la discussion."
     },
     {
      "n": 3,
      "verdict": "manque",
      "criteres": [
       "F1"
      ],
      "remarque": "Vous semblez louer le respect de votre voisin, mais le contexte donne à ce compliment une tonalité sarcastique."
     }
    ],
    "conseil": "Vous exposez clairement le problème et sa durée. Pour favoriser une résolution, vous pourriez préciser les horaires concernés et demander une mesure concrète tout en laissant une place à l'échange. Vous gagneriez à éviter l'alternative menaçante et le compliment ironique, qui risquent de braquer votre voisin.",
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
   "date": "2026-12-24",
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
       "B2"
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
      "remarque": "Vous portez un jugement global sur le service sans préciser les faits qui le fondent au-delà de l'attente signalée."
     },
     {
      "n": 3,
      "verdict": "confirme",
      "criteres": [
       "B2"
      ],
      "remarque": "Vous attribuez à votre interlocutrice une intention méprisante, ce qui risque de déplacer l'échange vers un conflit personnel."
     },
     {
      "n": 4,
      "verdict": "rien",
      "criteres": [],
      "remarque": ""
     }
    ],
    "conseil": "Vous formulez clairement votre demande de remboursement et l'échéance souhaitée. Pour favoriser une réponse dans ce cadre professionnel, vous pouvez vous en tenir à l'attente constatée et à cette demande, sans jugement global ni intention prêtée.",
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
