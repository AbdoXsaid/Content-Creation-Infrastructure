#!/usr/bin/env bash
# Image -> background removed, then upscaled. Usage: 04_image_cleanup.sh in.jpg
set -euo pipefail
cd "$(dirname "$0")/.."
IN="${1:?give an image}"
BASE="${IN%.*}"

venvs/rembg/bin/python Visuals/remove_bg.py "$IN" --out "${BASE}_cutout.png"
venvs/upscale/bin/python Visuals/upscale.py esrgan "${BASE}_cutout.png" "${BASE}_final.png" \
  --models "$HOME/.cci/models"
echo "wrote ${BASE}_final.png"
