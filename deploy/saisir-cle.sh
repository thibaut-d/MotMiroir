#!/usr/bin/env bash
# Remplace la clé OpenAI sur le serveur, sans l'afficher ni la laisser dans l'historique, puis relance le service.
# Usage : ssh -t <serveur> bash /srv/motmiroir-service/deploy/saisir-cle.sh
set -euo pipefail
cd "$(dirname "$0")/.."
F=deploy/motmiroir.env
read -rsp 'Collez la clé OpenAI puis Entrée (rien ne s’affiche) : ' CLE; echo
CLE="${CLE//[[:space:]]/}"
[ -n "$CLE" ] || { echo 'Aucune clé reçue, rien n’est changé.'; exit 1; }
umask 077
{ printf 'OPENAI_API_KEY=%s\n' "$CLE"; grep -v '^OPENAI_API_KEY=' "$F"; } > "$F.nouveau"
mv "$F.nouveau" "$F"
docker compose -f deploy/compose.yml up -d 2>&1 | tail -1
echo 'Clé enregistrée, service relancé.'
