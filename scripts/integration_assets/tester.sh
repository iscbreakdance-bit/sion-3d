#!/usr/bin/env bash
# Essai de importer_assets.py sans interface, dans un projet Unreal jetable (jamais SION_3D_Test).
# Usage : tester.sh <dossier_de_travail_sans_espace> <id> [<id>…]     Code 75 = machine occupée, réessayer plus tard.
set -u
ICI="$(cd "$(dirname "$0")" && pwd)"
[ $# -ge 2 ] || { echo "usage : tester.sh <dossier_sans_espace> <id> [<id>…]" >&2; exit 2; }
T="$1"; shift
case "$T" in *" "*) echo "le dossier de travail ne doit pas contenir d'espace" >&2; exit 2;; esac
Q="$HOME/Documents/Claude/reports/BLENDER_QUEUE.txt"
G="$HOME/Documents/fss-merge-032/tests/blender_splitter/tools/run_guarded.sh"
grep -q '^ACTUEL: libre' "$Q" || { echo "file de calcul occupée" >&2; exit 75; }
pgrep -f 'Blender.app/Contents/MacOS/Blender .*(-b|--background)|UnrealEditor' >/dev/null && { echo "Blender ou Unreal tourne déjà" >&2; exit 75; }
swap=$(sysctl -n vm.swapusage | awk '{gsub("M","",$6); print int($6)}')
[ "$swap" -le 12000 ] || { echo "swap ${swap} Mo (limite 12000) : attendre" >&2; exit 75; }
l1=$(sysctl -n vm.loadavg | awk '{print $2}'); sleep 20; l2=$(sysctl -n vm.loadavg | awk '{print $2}')
libre=$(memory_pressure | awk '/free percentage/{gsub("%","",$NF); print $NF}')
awk -v a="$l1" -v b="$l2" 'BEGIN{exit !(a<8 && b<8)}' && [ "$libre" -ge 40 ] || { echo "charge ou mémoire : attendre" >&2; exit 75; }
sed -i '' "s/^ACTUEL: libre.*/ACTUEL: Sion import Unreal (essai)/" "$Q"
trap 'sed -i "" "s/^ACTUEL: Sion import Unreal.*/ACTUEL: libre/" "$Q"' EXIT
mkdir -p "$T"
printf '{"FileVersion":3,"EngineAssociation":"5.9","Plugins":[{"Name":"PythonScriptPlugin","Enabled":true},{"Name":"EditorScriptingUtilities","Enabled":true}]}\n' > "$T/EssaiAssets.uproject"
cp "$ICI/importer_assets.py" "$ICI/catalogue_assets.csv" "$T/"
"$G" 16000 1800 "~/Epic Games/UE_5.9/Engine/Binaries/Mac/UnrealEditor-Cmd" "$T/EssaiAssets.uproject" \
  -run=pythonscript -script="$T/importer_assets.py $T/catalogue_assets.csv $*" -nullrhi -unattended -nosplash -nop4 -stdout > "$T/unreal.log" 2>&1
code=$?
grep -E "SION_ASSET|LogPython: Error|GUARD" "$T/unreal.log" | cut -c1-400
[ -f "$T/rapport_import.json" ] && cp "$T/rapport_import.json" "$ICI/rapport_import.json"
exit $code
