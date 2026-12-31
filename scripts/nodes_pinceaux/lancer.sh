#!/usr/bin/env bash
# Lance la scène d'essai « pinceaux » en créneau léger (règle BLENDER_QUEUE : un seul Blender, ACTUEL libre,
# mémoire libre >= 25 %, charge < 8 sur deux mesures, swap +3000 Mo max, plafond 4 Go). Code 75 = attendre.
# Usage : lancer.sh [dossier_sortie]      (n'ouvre jamais SION_3D.blend)
set -u
ICI="$(cd "$(dirname "$0")" && pwd)"
SORTIE="${1:-$ICI/sortie}"
Q="$HOME/Documents/Claude/reports/BLENDER_QUEUE.txt"
G="$HOME/Documents/fss-merge-032/tests/blender_splitter/tools/run_guarded.sh"
sw(){ sysctl -n vm.swapusage | awk '{gsub("M","",$6); print int($6)}'; }
S0=$(sw)
[ "$S0" -le 12000 ] || { echo "swap ${S0} Mo (limite 12000) : attendre" >&2; exit 75; }
libre=$(memory_pressure | awk '/free percentage/{gsub("%","",$NF); print $NF}')
l1=$(sysctl -n vm.loadavg | awk '{print $2}'); sleep 20; l2=$(sysctl -n vm.loadavg | awk '{print $2}')
awk -v a="$l1" -v b="$l2" 'BEGIN{exit !(a<8 && b<8)}' && [ "$libre" -ge 25 ] || { echo "charge ou mémoire : attendre" >&2; exit 75; }
pgrep -f 'Blender.app/Contents/MacOS/Blender .*(-b|--background)' >/dev/null && { echo "un Blender tourne déjà : attendre" >&2; exit 75; }
VERROU="$ICI/../.blender.verrou"
mkdir "$VERROU" 2>/dev/null || { echo "verrou occupé : attendre" >&2; exit 75; }
grep -q '^ACTUEL: libre' "$Q" || { rmdir "$VERROU"; echo "file occupée : attendre" >&2; exit 75; }
sed -i '' "s/^ACTUEL: libre.*/ACTUEL: Sion nodes pinceaux (leger)/" "$Q"
SURV=""
trap '[ -n "$SURV" ] && kill $SURV 2>/dev/null; sed -i "" "s/^ACTUEL: Sion nodes pinceaux.*/ACTUEL: libre/" "$Q"; rmdir "$VERROU" 2>/dev/null' EXIT
mkdir -p "$SORTIE"
( while sleep 5; do [ "$(sw)" -gt $((S0 + 3000)) ] && { echo "ARRET : swap +3000 Mo" >&2; pkill -f "$ICI/${SCRIPT:-pinceaux_nodes.py}"; break; }; done ) &
SURV=$!
/usr/bin/time -l "$G" 4000 600 /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --disable-autoexec \
  --python-exit-code 1 --python "$ICI/${SCRIPT:-pinceaux_nodes.py}" -- "$SORTIE"
