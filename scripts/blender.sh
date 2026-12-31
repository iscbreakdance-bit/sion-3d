#!/usr/bin/env bash
# Lance Blender sur SION_3D.blend. Une seule règle : celle de blender_regle_du_jour.sh (règle superviseur du 18.12.2026 :
# mémoire libre >= 50 %, charge < 8 sur deux mesures, swap < 13 Go, arrêt à +1500 Mo, plafond 28 Go, file et verrou).
# Usage : blender.sh <script.py> [args…]   (essai à blanc sans Blender : SION_ESSAI_A_BLANC=1)
exec "$(cd "$(dirname "$0")" && pwd)/blender_regle_du_jour.sh" "$@"
