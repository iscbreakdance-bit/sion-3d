#!/usr/bin/env bash
# Images de contrôle dans Unreal (SION_3D_Test), sans enregistrer. Mêmes conditions et arrêts que lancer_import.sh ; 25 min au plus.
ICI="$(cd "$(dirname "$0")" && pwd)"; UE="~/Epic Games/UE_5.9/Engine/Binaries/Mac/UnrealEditor-Cmd"
PROJ="$HOME/Documents/Unreal Projects/SION_3D_Test/SION_3D_Test.uproject"; LOG="$ICI/../../07_SUIVI/unreal_images.log"
sw(){ sysctl -n vm.swapusage | awk '{gsub("M","",$6); print int($6)}'; }
c=$(sysctl -n vm.loadavg | awk '{print $2}'); m=$(memory_pressure | awk '/free percentage/{gsub("%","",$NF); print $NF}')
awk -v c="$c" 'BEGIN{exit !(c<8)}' && [ "$(sw)" -lt 11264 ] && [ "$m" -ge 60 ] && ! pgrep -x Blender >/dev/null && ! pgrep -f UnrealEditor >/dev/null \
  || { echo "conditions non remplies : swap $(sw), charge $c, mémoire $m %" >&2; exit 75; }
T="$(mktemp -d /tmp/sion_unreal.XXXXXX)"; trap 'rm -f "$T/relais.py"; rmdir "$T"' EXIT
printf 'import runpy\nrunpy.run_path("""%s/images_zone_pilote.py""", run_name="__main__")\n' "$ICI" > "$T/relais.py"
rm -f "$LOG"
"$UE" "$PROJ" -ExecCmds="py $T/relais.py" -EnablePlugins=PythonScriptPlugin -unattended -nosplash -RenderOffscreen -abslog="$LOG" >/dev/null 2>&1 &
P=$!; d=$(date +%s)
while kill -0 $P 2>/dev/null; do sleep 5; t=$(( $(date +%s) - d ))
  if [ "$(sw)" -gt 12288 ] || [ $t -gt 1500 ] || { [ $t -gt 600 ] && ! grep -q "SION images" "$LOG" 2>/dev/null; }; then
    echo "ARRÊT : swap $(sw) Mo, $t s" >&2; kill $P; sleep 20; kill -0 $P 2>/dev/null && kill -9 $P; break; fi
done
wait $P; grep -E "LogPython.*SION|LogPython: Error" "$LOG" | tail -30
grep -q "SION images terminées" "$LOG" || { echo "images NON confirmées" >&2; exit 1; }
