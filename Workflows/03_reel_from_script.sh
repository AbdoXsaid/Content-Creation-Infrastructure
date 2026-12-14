#!/usr/bin/env bash
# Script text -> finished vertical reel with synced Arabic captions.
# Usage: 03_reel_from_script.sh script.txt out.mp4 [voice] [size]
set -euo pipefail
cd "$(dirname "$0")/.."
SCRIPT="${1:?give a script file}"
OUT="${2:-reel.mp4}"
VOICE="${3:-ar-EG-SalmaNeural}"
SIZE="${4:-720x1280}"

venvs/edit/bin/python Video_Automation/make_reel.py \
  --script "$SCRIPT" --out "$OUT" --voice "$VOICE" --size "$SIZE" \
  --whisperx venvs/whisperx/bin/whisperx \
  --edge-tts venvs/light/bin/edge-tts \
  --ffmpeg-normalize venvs/light/bin/ffmpeg-normalize
