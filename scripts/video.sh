#!/usr/bin/env bash
# Rend la visite par créneaux (une image sur deux), puis assemble le MP4 à 24 i/s. Reprend là où il s'est arrêté.
set -u
ICI="$(cd "$(dirname "$0")/.." && pwd)"
IMG="$ICI/07_SUIVI/visite_images"
MP4="$ICI/07_SUIVI/SION_visite.mp4"
# Des images plus anciennes que la maquette montreraient l'ancienne ville : rendre.py les garderait telles quelles.
vieille=$(find "$IMG" -name 'v*.png' ! -newer "$ICI/05_BLENDER/moderne/SION_3D.blend" 2>/dev/null | head -1)
[ -z "$vieille" ] || { echo "ARRET : images anterieures a la maquette dans $IMG (les mettre de cote)"; exit 1; }
for essai in $(seq 1 12); do
  "$ICI/06_SCRIPTS/blender.sh" "$ICI/06_SCRIPTS/rendre.py" video "$IMG" 1 1009 2 > "$IMG.log" 2>&1
  code=$?
  n=$(ls "$IMG" 2>/dev/null | grep -c png)
  echo "creneau $essai code $code images $n/505 $(date +%H:%M)"
  [ "$n" -ge 505 ] && break
  [ "$code" != 0 ] && [ "$code" != 137 ] && [ "$code" != 75 ] && { tail -20 "$IMG.log"; exit 1; }
  swap=$(sysctl -n vm.swapusage | awk '{gsub("M","",$6); print int($6)}')
  [ "$swap" -gt 12288 ] && { echo "ARRET SERIE : swap ${swap} Mo > 12 Go, prevenir superviseur"; exit 2; }
  sleep 60
done
[ "${n:-0}" -ge 505 ] || { echo "ARRET : ${n:-0}/505 images, aucune video assemblee"; exit 1; }
ffmpeg -y -loglevel error -framerate 12 -pattern_type glob -i "$IMG/v*.png" \
  -vf "minterpolate=fps=24:mi_mode=mci,format=yuv420p" \
  -c:v libx264 -crf 19 "$MP4" || { echo "ARRET : ffmpeg a echoue"; exit 1; }
ls -l "$MP4"
