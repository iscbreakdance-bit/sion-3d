#!/usr/bin/env bash
# Lance un script Blender dans un créneau superviseur (conditions du 24.12, plus strictes que blender.sh) :
# swap < 11264 Mo (1 Go de marge sous l'arrêt), charge < 8 sur deux mesures, mémoire libre >= 60 %, aucun Blender, file « libre ».
# Pendant le calcul : arrêt de NOTRE Blender si swap > 12288 Mo ou durée > LIMITE_S (défaut 2400 s).
# Attend au plus ATTENTE_S (défaut 3600 s). La file ACTUEL est écrite puis remise à « libre » par blender.sh.
# Usage : creneau.sh <script.py> [args…]
cd "$(dirname "$0")" || exit 1
Q="$HOME/Documents/Claude/reports/BLENDER_QUEUE.txt"; MAXI=12288
sw(){ sysctl -n vm.swapusage | awk '{gsub("M","",$6); print int($6)}'; }
ch(){ sysctl -n vm.loadavg | awk '{print $2}'; }
fin=$(( $(date +%s) + ${ATTENTE_S:-3600} ))
while :; do
  a=$(ch); sleep 15; b=$(ch); s=$(sw); m=$(memory_pressure | awk '/free percentage/{gsub("%","",$NF); print $NF}')
  if awk -v a="$a" -v b="$b" 'BEGIN{exit !(a<8 && b<8)}' && [ "$s" -lt $((MAXI - 1024)) ] && [ "$m" -ge 60 ] \
     && ! pgrep -x Blender >/dev/null && grep -q '^ACTUEL: libre' "$Q"; then
    echo "$(date +%T) conditions remplies : swap $s, charge $a/$b, mémoire $m %"
    ./blender.sh "$@" & P=$!; debut=$(date +%s)
    while kill -0 $P 2>/dev/null; do
      sleep 5
      if [ "$(sw)" -gt $MAXI ] || [ $(( $(date +%s) - debut )) -gt "${LIMITE_S:-2400}" ]; then
        echo "ARRÊT : swap $(sw) Mo ou durée dépassée" >&2
        pkill -f "Blender.app/Contents/MacOS/Blender -b.*SION_3D.blend"; sleep 5
      fi
    done
    wait $P; r=$?
    [ $r != 75 ] && { echo "$(date +%T) code $r, swap $(sw)"; exit $r; }
  fi
  [ "$(date +%s)" -gt $fin ] && { echo "conditions non tenues, rien lancé (swap $s, charge $a/$b, mémoire $m %)" >&2; exit 75; }
  sleep 15
done
