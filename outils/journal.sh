#!/usr/bin/env bash
# Joue la démonstration de l'aperçu Godot sans écran et résume les états : « image état x=… ».
#   outils/journal.sh [nombre d'images, 1200 par défaut] [fichier où garder le journal complet]
# Lignes du journal : J image état n°image sens x y vx vy au_sol
set -euo pipefail
ICI="$(cd "$(dirname "$0")" && pwd)"
N="${1:-1200}"
SORTIE="${2:-/tmp/verif/journal.txt}"
mkdir -p "$(dirname "$SORTIE")"
godot --headless --path "$ICI/../apercu-jeu" res://apercu.tscn --fixed-fps 60 --quit-after "$N" -- --demo --journal > "$SORTIE" 2>&1 || true
grep -E "ERROR|SCRIPT ERROR|Parse Error" "$SORTIE" && echo "!! erreurs ci-dessus" || true
awk '/^J/{ if ($3 != p) { printf "%s %s x=%d, ", $2, $3, $6; p = $3 } } END { print "" }' "$SORTIE"
echo "journal complet : $SORTIE"
