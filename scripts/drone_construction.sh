#!/usr/bin/env bash
# Assemble la vidéo drone (25 i/s, 1920x1080) à partir de 07_SUIVI/drone_images/v*.png, avec légendes et crédit.
# Les images se rendent d'abord : blender.sh drone_construction.py video 07_SUIVI/drone_images 1 600
set -eu
ICI="$(cd "$(dirname "$0")/.." && pwd)"
exec "$HOME/.venvs/blender-skills/bin/python" "$ICI/06_SCRIPTS/drone_assembler.py" "$ICI/07_SUIVI/drone_images" "$ICI/07_SUIVI/avancement/SION_drone_construction.mp4"
