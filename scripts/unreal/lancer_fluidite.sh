#!/usr/bin/env bash
# Mesure la fluidité de L_Sion_Pilote en mode jeu (1920x1080, sans limite d'images), depuis deux points de vue.
# Mêmes conditions que lancer_images.sh. Résultat : 07_SUIVI/unreal_fluidite.txt. Mesure éditeur « -game », pas un jeu compilé.
ICI="$(cd "$(dirname "$0")" && pwd)"; UE="~/Epic Games/UE_5.9/Engine/Binaries/Mac/UnrealEditor-Cmd"
CSV="$HOME/Library/Application Support/Epic/UnrealEngine/5.9/Saved/Profiling/CSV"  # lancé par UnrealEditor-Cmd, Unreal écrit ici et non dans le projet
P0="$HOME/Documents/Unreal Projects/SION_3D_Test"; PROJ="$P0/SION_3D_Test.uproject"; S="$ICI/../../07_SUIVI"
sw(){ sysctl -n vm.swapusage | awk '{gsub("M","",$6); print int($6)}'; }
c=$(sysctl -n vm.loadavg | awk '{print $2}'); m=$(memory_pressure | awk '/free percentage/{gsub("%","",$NF); print $NF}')
awk -v c="$c" 'BEGIN{exit !(c<8)}' && [ "$(sw)" -lt 11264 ] && [ "$m" -ge 60 ] && ! pgrep -x Blender >/dev/null && ! pgrep -f UnrealEditor >/dev/null \
  || { echo "conditions non remplies : swap $(sw), charge $c, mémoire $m %" >&2; exit 75; }
garder(){ local p=$1 max=$2 d; d=$(date +%s)
  while kill -0 $p 2>/dev/null; do sleep 3
    if [ "$(sw)" -gt 12288 ] || [ $(( $(date +%s) - d )) -gt $max ]; then echo "ARRÊT : swap $(sw) Mo ou $max s" >&2; kill $p; sleep 15; kill -0 $p 2>/dev/null && kill -9 $p; break; fi
  done; wait $p; }
T="$(mktemp -d /tmp/sion_unreal.XXXXXX)"; trap 'rm -f "$T/relais.py"; rmdir "$T"' EXIT
printf 'import runpy\nrunpy.run_path("""%s/departs.py""", run_name="__main__")\n' "$ICI" > "$T/relais.py"
"$UE" "$PROJ" -ExecCmds="py $T/relais.py" -EnablePlugins=PythonScriptPlugin -unattended -nosplash -nullrhi -abslog="$S/unreal_departs.log" >/dev/null 2>&1 &
garder $! 600
grep -q "SION départs posés, enregistré : True" "$S/unreal_departs.log" || { echo "départs NON posés" >&2; exit 1; }
{ echo "Mesure du $(date '+%d.%m.%Y %H:%M'), charge du Mac avant : $c, réglages : ${REGLAGES:-Epic}"; } >> "$S/unreal_fluidite.txt"
for v in GRANDPONT PLANTA; do
  avant="$(ls "$CSV" 2>/dev/null)"
  "$UE" "$PROJ" "/Game/Sion/Pilote/L_Sion_Pilote#$v" -game -RenderOffscreen -ResX=1920 -ResY=1080 -ForceRes -unattended -nosplash -nosound \
    -ExecCmds="r.VSync 0,t.MaxFPS 0${REGLAGES:+,$REGLAGES}" -csvCaptureFrames=900 -ExitAfterCsvProfiling -abslog="$S/unreal_fluidite_$v.log" >/dev/null 2>&1 &
  garder $! 480
  f="$(ls "$CSV" 2>/dev/null | grep -vxF "${avant:-aucun}" | tail -1)"
  [ -n "$f" ] || { echo "$v : aucune mesure écrite" | tee -a "$S/unreal_fluidite.txt"; continue; }
  python3 "$ICI/lire_fluidite.py" "$v" "$CSV/$f" | tee -a "$S/unreal_fluidite.txt"
done
