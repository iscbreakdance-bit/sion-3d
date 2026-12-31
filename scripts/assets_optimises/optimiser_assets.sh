#!/usr/bin/env bash
# Attend que la machine soit libre (règle du jour de la file Blender), puis lance optimiser_assets.py. Code 75 = toujours occupée.
set -u
ICI="$(cd "$(dirname "$0")" && pwd)"; R="$(cd "$ICI/../.." && pwd)"
Q="$HOME/Documents/Claude/reports/BLENDER_QUEUE.txt"
G="$HOME/Documents/fss-merge-032/tests/blender_splitter/tools/run_guarded.sh"
sw(){ sysctl -n vm.swapusage | awk '{gsub("M","",$6); print int($6)}'; }
pret(){
  [ -e "$R/06_SCRIPTS/.blender.pause" ] && return 1
  grep -q '^ACTUEL: libre' "$Q" || return 1
  pgrep -f 'Blender.app/Contents/MacOS/Blender -b|UnrealEditor' >/dev/null && return 1
  local libre l1 l2
  l1=$(sysctl -n vm.loadavg | awk '{print $2}'); sleep 20; l2=$(sysctl -n vm.loadavg | awk '{print $2}')
  libre=$(memory_pressure | awk '/free percentage/{gsub("%","",$NF); print $NF}')
  awk -v a="$l1" -v b="$l2" 'BEGIN{exit !(a<8 && b<8)}' && [ "$libre" -ge 60 ] && [ "$(sw)" -lt 12000 ]
}
for i in $(seq 1 180); do
  if pret && mkdir "$R/06_SCRIPTS/.blender.verrou" 2>/dev/null; then
    if grep -q '^ACTUEL: libre' "$Q"; then
      sed -i '' "s/^ACTUEL: libre.*/ACTUEL: Sion assets optimisation/" "$Q"
      trap 'sed -i "" "s/^ACTUEL: Sion assets optimisation.*/ACTUEL: libre/" "$Q"; rmdir "$R/06_SCRIPTS/.blender.verrou" 2>/dev/null' EXIT
      "$G" 12000 1500 /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --disable-autoexec \
        --python-exit-code 1 --python "$ICI/optimiser_assets.py" > "$ICI/optimisation.log" 2>&1
      code=$?; grep -E "RAPPORT|GUARD|Traceback|Error" "$ICI/optimisation.log" | tail -40; exit $code
    fi
    rmdir "$R/06_SCRIPTS/.blender.verrou"
  fi
  sleep 40
done
echo "machine restée occupée, rien lancé" >&2; exit 75
