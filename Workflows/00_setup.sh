#!/usr/bin/env bash
# Install every tool in this repository, each in its own virtual environment.
# Separate environments are not optional: DeepFilterNet needs torchaudio 2.0.2
# while WhisperX needs torch 2.8, and they cannot coexist.
set -euo pipefail
cd "$(dirname "$0")/.."
ROOT="$(pwd)"
V="$ROOT/venvs"
mkdir -p "$V" "$ROOT/models"

say() { printf "\n\033[1;36m== %s\033[0m\n" "$1"; }

say "1/7 light tools (edge-tts, ffmpeg-normalize, yt-dlp)"
python3 -m venv "$V/light"
"$V/light/bin/pip" install -q --upgrade pip
"$V/light/bin/pip" install edge-tts ffmpeg-normalize yt-dlp

say "2/7 torch base + demucs + sherpa-onnx"
python3 -m venv "$V/torch"
"$V/torch/bin/pip" install -q --upgrade pip
"$V/torch/bin/pip" install torch torchaudio --index-url https://download.pytorch.org/whl/cpu
"$V/torch/bin/pip" install demucs sherpa-onnx "numpy<2.3"

say "3/7 DeepFilterNet (pinned torch 2.0.1 — it needs the old torchaudio.backend API)"
python3 -m venv "$V/df"
"$V/df/bin/pip" install -q --upgrade pip
"$V/df/bin/pip" install deepfilternet
"$V/df/bin/pip" install "torch==2.0.1+cpu" "torchaudio==2.0.2+cpu" \
  --index-url https://download.pytorch.org/whl/cpu

say "4/7 WhisperX"
python3 -m venv "$V/whisperx"
"$V/whisperx/bin/pip" install -q --upgrade pip
"$V/whisperx/bin/pip" install whisperx

say "5/7 editing (auto-editor, MoviePy)"
python3 -m venv "$V/edit"
"$V/edit/bin/pip" install -q --upgrade pip
# auto-editor 29.x is a Rust binary needing glibc 2.38; 24w03a is the last Python release
"$V/edit/bin/pip" install av moviepy
"$V/edit/bin/pip" install --no-deps "git+https://github.com/WyattBlue/auto-editor@24w03a"

say "6/7 rembg"
python3 -m venv "$V/rembg"
"$V/rembg/bin/pip" install -q --upgrade pip
"$V/rembg/bin/pip" install "rembg[cpu]" click filetype watchdog aiohttp

say "7/7 upscaling (Real-ESRGAN, GFPGAN)"
python3 -m venv "$V/upscale"
"$V/upscale/bin/pip" install -q --upgrade pip
"$V/upscale/bin/pip" install "torch==2.0.1+cpu" "torchvision==0.15.2+cpu" \
  --index-url https://download.pytorch.org/whl/cpu
"$V/upscale/bin/pip" install "numpy<2" opencv-python-headless pillow
"$V/upscale/bin/pip" install --no-build-isolation realesrgan gfpgan

say "model weights"
mkdir -p "$HOME/.cci/models"
[ -f "$HOME/.cci/models/RealESRGAN_x4plus.pth" ] || curl -L -o "$HOME/.cci/models/RealESRGAN_x4plus.pth" \
  https://github.com/xinntao/Real-ESRGAN/releases/download/v0.1.0/RealESRGAN_x4plus.pth
[ -f "$HOME/.cci/models/GFPGANv1.4.pth" ] || curl -L -o "$HOME/.cci/models/GFPGANv1.4.pth" \
  https://github.com/TencentARC/GFPGAN/releases/download/v1.3.0/GFPGANv1.4.pth

say "done — tools live in $V"
echo "RemBG weights download on first use into ~/.u2net"
