# Installer la démo sur le serveur

La page est statique et servie par le Caddy d'entrée. Un seul conteneur relaie les avis et le formulaire de contact. Rien de ce qui suit ne modifie Seedwy.

## Avant : ce que fait le porteur

1. Créer une clé chez Anthropic et une chez OpenAI, réservées à la démo.
2. Régler un plafond de dépense mensuel chez chaque fournisseur : c'est le second garde-fou, si notre compteur se trompait.
3. DNS : rien à ajouter, un enregistrement générique (wildcard) dirige déjà `motmiroir.seedwy.com` vers la même adresse que `seedwy.com` (vérifié le 22 décembre 2026).

## Inventaire du serveur

À faire avant toute installation, sans rien changer :

```sh
free -h; df -h /; docker ps --format '{{.Names}} {{.Status}}'
docker network inspect hyphagraph-edge --format '{{.Name}}'
docker volume ls --format '{{.Name}}' | grep socket-smtp
```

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

Copier `dist/` dans `/srv/motmiroir/site/releases/<horodatage>/`, puis faire pointer `/srv/motmiroir/site/current` dessus par un lien relatif. Le Caddy d'entrée doit voir `/srv/motmiroir` en lecture seule : si ce dossier n'est pas monté dans son conteneur, il faut l'ajouter à sa configuration et le recréer, ce qui coupe brièvement tous les sites.

```sh
cp deploy/motmiroir.caddy /srv/caddy-sites/
docker exec hyphagraph-edge-caddy-1 caddy validate --config /etc/caddy/Caddyfile --adapter caddyfile
docker exec hyphagraph-edge-caddy-1 caddy reload --config /etc/caddy/Caddyfile --adapter caddyfile
```

Puis essayer depuis un téléphone : un exemple, un avis réel, un message de contact. **Sur un iPhone, vérifier que les couleurs tombent sur les bons mots** : Safari ajoute une marge aux zones de saisie, compensée dans `style.css` sans avoir été essayée sur un vrai appareil.

## Revenir en arrière

- **Page :** refaire pointer `current` sur la version précédente.
- **Service :** `docker compose -f deploy/compose.yml down`. La page continue de marcher et propose la consigne à copier.
- **Tout :** retirer `motmiroir.caddy`, valider, recharger.

## Surveiller

- Dépenses du mois : `docker compose -f deploy/compose.yml exec service python -m serveur.releve`.
- Les journaux du service ne contiennent que le type des pannes, jamais de texte ni d'adresse. Caddy écrirait l'adresse du visiteur à chaque panne ; le bloc `handle_errors` l'évite. Pour le vérifier en ligne : arrêter le service, ouvrir la page, puis chercher `remote_ip` dans le journal de Caddy. Ne pas ajouter de directive `log` à ce site.
- Pour tout arrêter côté LLM sans toucher à la page : `MOTMIROIR_BUDGET_SONNET=0.01` et `MOTMIROIR_BUDGET_SOL=0.01`, puis `up -d`.
