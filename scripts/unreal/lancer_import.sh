#!/usr/bin/env bash
# Import d'essai de la zone pilote dans SION_3D_Test, sans fenêtre. Usage : lancer_import.sh calibrage|tout
# Refuse (75) si : swap >= 12 Go, charge >= 8, mémoire libre < 60 %, Blender ou Unreal déjà ouvert.
# Arrêt si swap > 12 Go, script non démarré après 8 min, ou durée > 10 min (calibrage) / 40 min (tout).
# Réussite (0) seulement si le journal contient « SION import terminé » : le code de sortie d'Unreal ne prouve rien.
ICI="$(cd "$(dirname "$0")" && pwd)"; UE="~/Epic Games/UE_5.9/Engine/Binaries/Mac/UnrealEditor-Cmd"
MODE="${1:?calibrage ou tout}"; case "$MODE" in calibrage) MAX=600;; tout) MAX=2400;; *) echo "calibrage ou tout" >&2; exit 2;; esac
PROJ="$HOME/Documents/Unreal Projects/SION_3D_Test/SION_3D_Test.uproject"; LOG="$ICI/../../07_SUIVI/unreal_import_$MODE.log"
sw(){ sysctl -n vm.swapusage | awk '{gsub("M","",$6); print int($6)}'; }
c=$(sysctl -n vm.loadavg | awk '{print $2}'); m=$(memory_pressure | awk '/free percentage/{gsub("%","",$NF); print $NF}')
awk -v c="$c" 'BEGIN{exit !(c<8)}' && [ "$(sw)" -lt 11264 ] && [ "$m" -ge 60 ] && ! pgrep -x Blender >/dev/null && ! pgrep -f UnrealEditor >/dev/null \
  || { echo "conditions non remplies : swap $(sw), charge $c, mémoire $m %" >&2; exit 75; }
# Unreal lit une valeur vide si le chemin contient des guillemets (vu le 24.12) : relais dans un chemin sans espace
T="$(mktemp -d /tmp/sion_unreal.XXXXXX)"; trap 'rm -f "$T/relais.py"; rmdir "$T"' EXIT
cat > "$T/relais.py" <<PY
import runpy, sys, traceback
import unreal
unreal.log("SION script démarré : $MODE")
sys.argv = ["importer_zone_pilote.py", "$MODE"]
try:
    runpy.run_path("""$ICI/importer_zone_pilote.py""", run_name="__main__")
except BaseException:
    for ligne in traceback.format_exc().splitlines():
        unreal.log_error("SION ECHEC " + ligne)
unreal.SystemLibrary.quit_editor()
PY
# « tout » repart d'un dossier propre : ce que ce script avait importé est mis de côté AVANT d'ouvrir Unreal (le calibrage reste).
# L'effacer depuis Unreal recharge chaque maillage et a dépassé la mémoire (arrêt à 12,6 Go de swap, 24.12) ;
# réimporter par-dessus garde les anciens matériaux. Rangé hors du projet Unreal, un dossier par import.
if [ "$MODE" = tout ]; then
  PIL="$(dirname "$PROJ")/Content/Sion/Pilote"; COTE="$HOME/Documents/Unreal Projects/SION_3D_Test.import-precedent"
  mkdir -p "$COTE/$(date +%Y%m%d-%H%M%S)" && LOT="$(ls -d "$COTE"/*/ | tail -1)"
  find "$PIL" -maxdepth 1 -type f \( -name '*.uasset' -o -name '*.umap' \) ! -name 'calibrage_*' ! -name 'L_Sion_Calibrage.umap' -exec mv {} "$LOT" \;
  echo "ancien import mis de côté : $LOT ($(ls "$LOT" | wc -l | tr -d ' ') fichiers)"
fi
rm -f "$LOG"
"$UE" "$PROJ" -ExecutePythonScript="$T/relais.py" -EnablePlugins=PythonScriptPlugin -unattended -nullrhi -nosplash -abslog="$LOG" >/dev/null 2>&1 &
P=$!; d=$(date +%s)
while kill -0 $P 2>/dev/null; do sleep 5; t=$(( $(date +%s) - d ))
  g=$(top -l 1 -pid $P -stats mem 2>/dev/null | tail -1 | awk '/G/{print int($1*1024)} /M/{print int($1)}'); [ "${g:-0}" -gt "${PIC:-0}" ] && PIC=$g
  if [ "$(sw)" -gt 12288 ] || [ $t -gt $MAX ] || { [ $t -gt 480 ] && ! grep -q "SION script démarré" "$LOG" 2>/dev/null; }; then
    echo "ARRÊT : swap $(sw) Mo, $t s" >&2; kill $P; sleep 20; kill -0 $P 2>/dev/null && kill -9 $P; break; fi
done
wait $P; r=$?; echo "PIC MÉMOIRE Unreal : ${PIC:-?} Mo, swap final $(sw) Mo"; grep -E "LogPython.*SION|LogPython: Error" "$LOG" | tail -80
grep -q "SION import terminé" "$LOG" && ! grep -q "SION ECHEC" "$LOG" && { echo "import confirmé (code Unreal $r)"; exit 0; }
echo "import NON confirmé (code Unreal $r)" >&2; exit 1
