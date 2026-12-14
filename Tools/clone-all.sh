#!/usr/bin/env bash
# Clone the 10 GitHub projects into ../vendor (outside this repo).
# Shallow clones, so history is not downloaded.
set -euo pipefail
DEST="${1:-../vendor}"
mkdir -p "$DEST"
cd "$DEST"

clone() {
  if [ -d "$2/.git" ]; then echo "= $2 already present"; return; fi
  echo "> $1"
  git clone --depth 1 -q "https://github.com/$1.git" "$2"
}

clone VoltAgent/awesome-design-md        awesome-design-md
clone kajisho5/ffmpeg-skill              ffmpeg-skill
clone arjun988/blender-skills            blender-skills
clone mvanhorn/last30days-skill          last30days-skill
clone obra/superpowers                   superpowers
clone backnotprop/Plannotator            Plannotator
clone HKUDS/CLI-Anything                 CLI-Anything
clone stablyai/Orca                      Orca
clone pingdotgg/t3code                   t3code

# NOT cloned on purpose:
#   mksglu/context-mode   Elastic-2.0, not open source
#   Rudrabha/Wav2Lip      no open licence, research/non-commercial only
echo "done -> $(pwd)"
