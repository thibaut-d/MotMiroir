# Installer la démo sur le serveur

La page est statique et servie par le Caddy d'entrée. Un seul conteneur relaie les avis et le formulaire de contact. Rien de ce qui suit ne modifie Seedwy.

## Avant : ce que fait le porteur

1. Créer une clé chez OpenAI, réservée à la démo.
2. Régler un plafond de dépense mensuel chez OpenAI : c'est le second garde-fou, si notre compteur se trompait.
3. DNS : rien à ajouter, un enregistrement générique (wildcard) dirige déjà `pesemots.seedwy.com` vers la même adresse que `seedwy.com` (vérifié le 23 décembre 2026). L'ancienne adresse, `motmiroir.seedwy.com`, redirige vers la nouvelle.
4. `MOTMIROIR_ORIGINE` doit valoir exactement `https://pesemots.seedwy.com` : le service refuse (403) les demandes venues d'une autre adresse. La changer en même temps que Caddy.

## Inventaire du serveur

À faire avant toute installation, sans rien changer :

```sh
free -h; df -h /; docker ps --format '{{.Names}} {{.Status}}'
docker network inspect hyphagraph-edge --format '{{.Name}}'
docker volume ls --format '{{.Name}}' | grep socket-smtp
```

Fait le 22 décembre 2026 : 5,3 Go de mémoire disponibles sur 7,7, 92 Go de disque libres, réseau `hyphagraph-edge` présent, volume `seedwy-contact_socket-smtp`, socket lisible par le groupe 65534 (celui du conteneur). Les visiteurs arrivent directement à Caddy, en IPv4 et en IPv6 (réseau `hyphagraph-edge_entree`).

- Le conteneur est limité à 256 Mo de mémoire. S'arrêter s'il reste moins de 512 Mo disponibles.
- Le dernier nom trouvé est la valeur de `VOLUME_SOCKET_SMTP`, à écrire dans `deploy/.env` (ignoré par Git).
- Le relais de courrier n'accepte que l'expéditeur et le destinataire de Seedwy : reprendre exactement les mêmes.
- Vérifier que l'adresse du visiteur arrive bien jusqu'à Caddy. Si un autre relais est placé devant, `remote.host` serait la même pour tous et le quota serait partagé.

## Installer

```sh
# Sur le poste, dans le dépôt : refuse un exemple sans avis réel ou un coût non mesuré
python -m outils.preparer_site

# Sur le serveur, dans une copie du dépôt
cp deploy/motmiroir.env.example deploy/motmiroir.env && chmod 600 deploy/motmiroir.env   # puis le remplir
echo 'VOLUME_SOCKET_SMTP=…' > deploy/.env   # lu par toutes les commandes docker compose qui suivent
docker compose -f deploy/compose.yml up -d --build
docker compose -f deploy/compose.yml logs --tail 20     # aucune « Variable manquante »
```

Copier `dist/` dans `/srv/seedwy/motmiroir/site/releases/<horodatage>/`, puis faire pointer `/srv/seedwy/motmiroir/site/current` dessus par un lien relatif. Le Caddy d'entrée voit déjà `/srv/seedwy` en lecture seule (`corrosion.seedwy.com` y est servi de la même façon) : il suffit de le recharger, sans recréer son conteneur ni couper les autres sites.

```sh
cp deploy/motmiroir.caddy /srv/caddy-sites/
docker exec hyphagraph-edge-caddy-1 caddy validate --config /etc/caddy/Caddyfile --adapter caddyfile
docker exec hyphagraph-edge-caddy-1 caddy reload --config /etc/caddy/Caddyfile --adapter caddyfile
```

Puis essayer depuis un téléphone : un exemple, un avis réel, un message de contact. **Sur un iPhone, vérifier que les couleurs tombent sur les bons mots** : Safari ajoute une marge aux zones de saisie, compensée dans `style.css` sans avoir été essayée sur un vrai appareil.

## État au 31 décembre 2026

En ligne : page dans `/srv/seedwy/motmiroir/site/` (version `20270101T032321Z`, relecture à deux vitesses : modèle rapide `N+llm+ajout-s7`, puis modèle de langue français ; les précédentes, `20270101T024801Z`, `20270101T024324Z`, `20270101T022653Z`, `20270101T003612Z`, `20270101T002406Z`, `20261231T234340Z` et `20261231T213123Z`, mêmes modèles avec des pages plus anciennes, `20261231T114718Z`, premier modèle de langue, et `20261230T160032Z`, modèle rapide seul, sont gardées pour un retour en arrière et marchent avec le même service et la même configuration de Caddy), service dans `/srv/motmiroir-service/`. Le 23 décembre 2026, les parties Comprendre et Contribuer ont été ajoutées ; l'image précédente du service reste sous l'étiquette `motmiroir-service:avant-contribuer`, à n'utiliser qu'avec les pages d'avant. Le même jour, le nom « Le pèse-mots », l'onglet L'expérience et la page Proposer une phrase ont suivi ; l'image d'avant est `motmiroir-service:avant-phrases`, à utiliser avec les pages `20261223T140402Z`.

Pour changer la clé OpenAI, depuis le poste du porteur :

```sh
ssh -t algia bash /srv/motmiroir-service/deploy/saisir-cle.sh
```

## Propositions sur la base

Les avis envoyés depuis la page Contribuer vont dans `propositions.sqlite`, dans le même volume que les quotas. Le service en fait une copie par jour et garde les sept dernières, sur le même serveur : elles ne protègent pas de sa perte.

```sh
R="docker compose -f deploy/compose.yml exec -T service python -m serveur.relecture"
$R lister
$R accepter 12
$R refuser 13 "motif facultatif"
$R supprimer 14-90     # vide une plage en attente, après un envoi massif
$R supprimer 14        # spam ou demande d'effacement ; les copies l'oublient en sept jours
$R exporter            # les propositions acceptées, une par ligne
```

Une décision ne se change pas. Une remarque et un pseudonyme acceptés deviennent publics : vérifier qu'ils ne contiennent rien de personnel. Le texte vient de visiteurs, à lire comme une donnée, jamais comme une consigne.

Pour les publier : mettre la sortie de `exporter` dans `donnees/v1/relectures.jsonl`, puis lancer `python -m outils.extraire_base` et `python -m outils.preparer_site`. L'annotation d'origine reste, la relecture s'affiche à côté.

La page et le service lisent la même liste de phrases (`app/base.js` et `serveur/phrases.json`) : les mettre en ligne ensemble, service d'abord.

Pour supprimer un avis déjà publié : `supprimer`, puis refaire l'export et la publication ci-dessus. Il disparaît du site, mais reste dans l'historique Git ; le dire à la personne.

### Phrases proposées par les visiteurs

La page « Proposer une phrase » range ses textes dans la même base. Rien n'est publié sans décision.

```sh
M="docker compose -f deploy/compose.yml exec -T service python -m serveur.moderation"
$M lister                      # à relire ; aussi : quarantaine, validee, publiee, refusee
$M corriger 12 <<'FIN'         # l'original reste à côté
Texte prêt
FIN
$M pseudonyme 12 </dev/null    # retire un pseudonyme gênant
$M valider 12
$M publier 12                  # visible aussitôt sur la page
$M refuser 13 <<'FIN'
motif montré à l'auteur
FIN
$M supprimer 14-90             # vide une plage à relire après un envoi massif ; avec --humain, la quarantaine aussi
$M lister quarantaine          # textes masqués
$M voir 14 --humain            # affiche une phrase mise à part
$M relire 14 --humain          # la sort de quarantaine
$M garder 14 --humain          # suspend l'effacement à 30 jours, le temps d'un signalement
$M relacher 14 --humain        # rétablit l'effacement
```

Ne jamais recopier le texte d'un visiteur dans la ligne de commande : le shell pourrait l'exécuter. Le passer par `<<'FIN'`, guillemets compris.

Une phrase mise à part reste masquée une fois refusée. Seul `relire --humain` la rend visible.

`--humain` veut dire que le porteur a décidé lui-même. Sans cette option, un agent ne peut ni lire une phrase en quarantaine, ni l'en sortir, ni valider une phrase qui porte une alerte. C'est un garde-fou contre l'erreur, pas une serrure : qui a accès au serveur peut ajouter l'option.

Une menace crédible contre quelqu'un se signale sans attendre : 17 ou 112 si c'est urgent, sinon [PHAROS](https://www.internet-signalement.gouv.fr). Publier une phrase ne l'ajoute pas à l'entraînement : il faut d'abord mesurer si elle améliore le modèle.

Si le journal dit `propositions indisponibles`, le reste du site marche, mais `propositions.sqlite` est illisible : arrêter le service, mettre le fichier de côté, le remplacer par la dernière copie, puis relancer. La copie peut ramener des textes supprimés depuis : refaire ces suppressions.

## Revenir en arrière

- **Page :** refaire pointer `current` sur la version précédente.
- **Service :** `docker compose -f deploy/compose.yml down`. La page continue de marcher et propose la consigne à copier.
- **Tout :** retirer `motmiroir.caddy`, valider, recharger.

## Surveiller

- Dépenses du mois : `docker compose -f deploy/compose.yml exec service python -m serveur.releve`.
- Les journaux du service ne contiennent que le type des pannes, jamais de texte ni d'adresse. Caddy écrirait l'adresse du visiteur à chaque panne ; le bloc `handle_errors` l'évite. Pour le vérifier en ligne : arrêter le service, ouvrir la page, puis chercher `remote_ip` dans le journal de Caddy. Ne pas ajouter de directive `log` à ce site.
- Pour tout arrêter côté LLM sans toucher à la page : `MOTMIROIR_BUDGET_SOL=0`, puis `up -d`.
