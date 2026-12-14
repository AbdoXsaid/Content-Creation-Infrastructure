#!/usr/bin/env bash
# Audio/video -> word-level captions (JSON + SRT). Two passes because the
# memory ceiling on a small machine will not fit small+alignment in one process.
# Usage: 02_captions.sh input.wav outdir
set -euo pipefail
cd "$(dirname "$0")/.."
IN="${1:?give an audio or video file}"
OUTDIR="${2:-captions}"
mkdir -p "$OUTDIR"

# normalise to 48k mono wav so whisperx and deepfilternet both accept it
ffmpeg -y -v error -i "$IN" -ac 1 -ar 16000 "$OUTDIR/audio.wav"

venvs/whisperx/bin/whisperx "$OUTDIR/audio.wav" --model small --language ar --no_align \
  --compute_type int8 --device cpu --vad_method silero \
  --output_dir "$OUTDIR/tx" --output_format json

venvs/whisperx/bin/python Video_Automation/wx_align_pass2.py \
  "$OUTDIR/audio.wav" "$OUTDIR/tx/audio.json" "$OUTDIR/aligned.json"

echo "wrote $OUTDIR/aligned.json  (word-level timings)"
