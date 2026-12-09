#!/usr/bin/env bash
# Filme la démonstration de l'aperçu Godot (écran virtuel, rendu réel) : images PNG + journal du même passage.
#   outils/film.sh [nombre d'images, 900 par défaut] [dossier, /tmp/verif/film par défaut]
# Ensuite : python3 outils/images_cles.py DOSSIER 96 176 229 …   (ou --mp4 pour une vidéo)
set -euo pipefail
ICI="$(cd "$(dirname "$0")" && pwd)"
N="${1:-900}"
D="${2:-/tmp/verif/film}"
rm -rf "$D" && mkdir -p "$D"
xvfb-run -a -s "-screen 0 1280x720x24" godot --path "$ICI/../apercu-jeu" res://apercu.tscn --rendering-driver opengl3 \
  --resolution 960x540 --fixed-fps 60 --write-movie "$D/f.png" --quit-after "$N" -- --demo --journal \
  > "$D/journal.txt" 2>&1 || true
echo "$(ls "$D" | grep -c '^f.*png$') images dans $D (journal : $D/journal.txt)"
