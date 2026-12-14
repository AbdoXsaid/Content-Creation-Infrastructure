#!/usr/bin/env bash
# Text -> speech.  Usage: 01_voiceover.sh "النص" out.mp3 [voice]
set -euo pipefail
cd "$(dirname "$0")/.."
TEXT="${1:?give the text}"
OUT="${2:-voice.mp3}"
VOICE="${3:-ar-EG-SalmaNeural}"
venvs/light/bin/python Audio/voiceover.py --text "$TEXT" --out "$OUT" --voice "$VOICE"
