#!/usr/bin/env bash
# Lance Blender sur SION_3D.blend avec la règle du jour écrite dans BLENDER_QUEUE.txt (ligne 16, 2026-12-18) :
# mémoire libre >= 50 %, charge < 8, swap absolu < 13 Go, croissance pendant le calcul <= 1500 Mo (arrêt sinon).
# Logique unique de lancement ; blender.sh l'appelle. Code 75 = « pas maintenant » (règle non remplie, file ou verrou occupé), pas une erreur. Usage : blender_regle_du_jour.sh <script.py> [args…]
# Plafond mémoire du rendu : 28000 Mo (accord de l'auteur, 2026-12-23 ; 20000 avant, la maquette n’y tient plus).
set -u
ICI="$(cd "$(dirname "$0")/.." && pwd)"
Q="$HOME/Documents/Claude/reports/BLENDER_QUEUE.txt"
G="$HOME/Documents/fss-merge-032/tests/blender_splitter/tools/run_guarded.sh"
sw(){ sysctl -n vm.swapusage | awk '{gsub("M","",$6); print int($6)}'; }
[ -e "$ICI/06_SCRIPTS/.blender.pause" ] && { echo "PAUSE superviseur, rien lancé" >&2; exit 75; }
S0=$(sw); libre=$(memory_pressure | awk '/free percentage/{gsub("%","",$NF); print $NF}')
l1=$(sysctl -n vm.loadavg | awk '{print $2}'); sleep 20; l2=$(sysctl -n vm.loadavg | awk '{print $2}')
disque=$(df -g "$ICI" | awk 'NR==2{print $4}')
echo "avant : swap ${S0} Mo, mémoire libre ${libre} %, charge $l1/$l2, disque ${disque} Go"
awk -v a="$l1" -v b="$l2" 'BEGIN{exit !(a<8 && b<8)}' && [ "$libre" -ge 50 ] && [ "$S0" -lt 13000 ] && [ "$disque" -gt 30 ] \
  || { echo "règle du jour non remplie, rien lancé" >&2; exit 75; }
[ "${SION_ESSAI_A_BLANC:-}" = 1 ] && { echo "essai à blanc : conditions remplies, Blender non lancé"; exit 0; }
pgrep -f 'Blender.app/Contents/MacOS/Blender -b' >/dev/null && { echo "un Blender tourne déjà, rien lancé" >&2; exit 75; }
mkdir "$ICI/06_SCRIPTS/.blender.verrou" 2>/dev/null || { echo "verrou occupé, rien lancé" >&2; exit 75; }
grep -q '^ACTUEL: libre' "$Q" || { rmdir "$ICI/06_SCRIPTS/.blender.verrou"; echo "file occupée, rien lancé" >&2; exit 75; }
sed -i '' "s/^ACTUEL: libre.*/ACTUEL: Sion 3D (session 86d36f04) - règle du jour/" "$Q"
trap 'sed -i "" "s/^ACTUEL: Sion 3D.*/ACTUEL: libre/" "$Q"; rmdir "$ICI/06_SCRIPTS/.blender.verrou" 2>/dev/null' EXIT
script="$1"; shift
# surveillance de la croissance du swap pendant le calcul
( while sleep 10; do [ "$(sw)" -gt $((S0 + 1500)) ] && { echo "ARRET : swap +1500 Mo" >&2; pkill -f "Blender.app/Contents/MacOS/Blender -b.*SION_3D.blend"; break; }; done ) &
SURV=$!
"$G" "${GARDE_MO:-28000}" 3000 /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --disable-autoexec \
  "$ICI/05_BLENDER/moderne/SION_3D.blend" --python-exit-code 1 --python "$script" -- "$@"
code=$?
kill $SURV 2>/dev/null
echo "après : swap $(sw) Mo (départ $S0)"
exit $code
