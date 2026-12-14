#!/usr/bin/env bash
# Remove silence. Usage: 05_silence_cut.sh in.mp4 out.mp4
set -euo pipefail
cd "$(dirname "$0")/.."
IN="${1:?give a video}"
OUT="${2:-out.mp4}"
venvs/edit/bin/auto-editor "$IN" --output "$OUT" --quiet
echo "wrote $OUT"
