#!/usr/bin/env bash
# =============================================================================
# install-agent-toolkit.sh — تسليح أي وكيل بالأدوات اللي اتجربت فعليًا
#
# الاستخدام:
#   bash Tools/install-agent-toolkit.sh              # التنصيب الأساسي
#   bash Tools/install-agent-toolkit.sh --verify     # تنصيب + فحص إن كل حاجة شغالة
#   bash Tools/install-agent-toolkit.sh --with-heavy # + أدوات الميديا التقيلة (torch)
#   bash Tools/install-agent-toolkit.sh --offline    # من غير أي تحميل من الشبكة
#
# idempotent: يتشغل أكتر من مرة من غير مشاكل — كل خطوة بتتأكد من نفسها الأول.
#
# كل حاجة بتتنصب جوه PREFIX واحد (افتراضي ~/.agent-toolkit) ومش بتلمس
# أي بايثون أو نود في النظام.
# =============================================================================
set -uo pipefail

VERSION="1.0.0"
PREFIX="${AGENT_TOOLKIT_PREFIX:-$HOME/.agent-toolkit}"
REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

WITH_HEAVY=0
DO_VISION=1
DO_VERIFY=0
OFFLINE=0
VENDOR_ARCHIVES="${AGENT_TOOLKIT_VENDOR_ARCHIVES:-}"

while [ $# -gt 0 ]; do
  case "$1" in
    --with-heavy) WITH_HEAVY=1 ;;
    --no-vision)  DO_VISION=0 ;;
    --verify)     DO_VERIFY=1 ;;
    --offline)    OFFLINE=1 ;;
    --prefix)     PREFIX="$2"; shift ;;
    --vendor-archives) VENDOR_ARCHIVES="$2"; shift ;;
    -h|--help)    sed -n '2,20p' "$0"; exit 0 ;;
    *) echo "خيار مش معروف: $1" >&2; exit 2 ;;
  esac
  shift
done

VENV="$PREFIX/venv"
NPM="$PREFIX/npm"
SKILLS="$PREFIX/skills"
VENDOR="$PREFIX/vendor"
TESS="$PREFIX/tessdata"
BIN="$PREFIX/bin"
STATE="$PREFIX/.state"
mkdir -p "$PREFIX" "$BIN" "$STATE" "$SKILLS" "$VENDOR" "$TESS"

FAILED=()
log()  { printf "\n\033[1;36m== %s\033[0m\n" "$*"; }
ok()   { printf "  \033[32m✓\033[0m %s\n" "$*"; }
warn() { printf "  \033[33m!\033[0m %s\n" "$*"; }
bad()  { printf "  \033[31m✗\033[0m %s\n" "$*"; FAILED+=("$*"); }
have() { command -v "$1" >/dev/null 2>&1; }

log "agent-toolkit $VERSION → $PREFIX"

# ---------------------------------------------------------------------------
# 0. متطلبات النظام (مش بنقدر ننصبها من غير صلاحيات root — بنقول بصراحة)
# ---------------------------------------------------------------------------
log "0/7 فحص متطلبات النظام"
for c in python3 pip3 git curl; do
  have "$c" && ok "$c" || bad "مفقود: $c"
done
if have ffmpeg; then ok "ffmpeg $(ffmpeg -version 2>/dev/null | head -1 | awk '{print $3}')"
else warn "ffmpeg مش موجود — الصوت والفيديو محتاجينه (ثبّته من النظام)"; fi
if have tesseract; then ok "tesseract $(tesseract --version 2>&1 | head -1 | awk '{print $2}')"
else warn "tesseract مش موجود — OCR العربي محتاجه"; fi
have node && ok "node $(node -v)" || bad "مفقود: node"

# ---------------------------------------------------------------------------
# 1. بيئة بايثون معزولة
# ---------------------------------------------------------------------------
log "1/7 بيئة بايثون"
if [ -x "$VENV/bin/python" ]; then
  ok "موجودة بالفعل ($("$VENV/bin/python" -V 2>&1))"
else
  python3 -m venv "$VENV" && ok "اتعملت: $VENV" || bad "فشل إنشاء venv"
fi
PIP="$VENV/bin/pip"
"$PIP" install -q --upgrade pip setuptools wheel >/dev/null 2>&1 && ok "pip محدّث"

pip_group() {  # $1=اسم المجموعة  $2=سطر الحزم  $3=كود التحقق
  local name="$1" pkgs="$2" check="$3"
  if "$VENV/bin/python" -c "$check" >/dev/null 2>&1; then
    ok "$name: مثبتة بالفعل"; return
  fi
  if [ "$OFFLINE" = "1" ]; then warn "$name: مش مثبتة و--offline مفعّل"; return; fi
  printf "  … بننصب %s\n" "$name"
  # shellcheck disable=SC2086
  if "$PIP" install -q $pkgs >/dev/null 2>&1 && "$VENV/bin/python" -c "$check" >/dev/null 2>&1; then
    ok "$name"
  else
    bad "$name (فشل التنصيب أو التحقق)"
  fi
}

log "2/7 أدوات بايثون — الصوت والفيديو والنص"
pip_group "faster-whisper" "faster-whisper" "import faster_whisper"
pip_group "yt-dlp"         "yt-dlp"         "import yt_dlp"
pip_group "edge-tts"       "edge-tts"       "import edge_tts"
pip_group "ffmpeg-normalize" "ffmpeg-normalize" "import ffmpeg_normalize"
pip_group "pydub"          "pydub"          "import pydub"

log "3/7 أدوات بايثون — المستندات والبيانات"
pip_group "markitdown[all]" "markitdown[all]" "import markitdown"
pip_group "python-docx"     "python-docx"     "import docx"
pip_group "openpyxl"        "openpyxl"        "import openpyxl"
pip_group "pandas"          "pandas"          "import pandas"
pip_group "pillow"          "pillow"          "from PIL import Image"

if [ "$DO_VISION" = "1" ]; then
  log "4/7 أدوات بايثون — الصور والوجوه"
  pip_group "opencv-headless" "opencv-python-headless" "import cv2"
  pip_group "onnxruntime"     "onnxruntime"            "import onnxruntime"
  pip_group "insightface"     "insightface"            "import insightface"
else
  log "4/7 الصور والوجوه — متخطية (--no-vision)"
fi

# ---------------------------------------------------------------------------
# 5. أدوات نود: ast-grep + سيرفرات MCP
# ---------------------------------------------------------------------------
log "5/7 أدوات نود (ast-grep + MCP servers)"
if have npm; then
  mkdir -p "$NPM"
  NPM_PKGS="@ast-grep/cli chrome-devtools-mcp @playwright/mcp @upstash/context7-mcp @modelcontextprotocol/server-filesystem"
  if [ "$OFFLINE" = "1" ]; then
    warn "من غير شبكة — تخطي تنصيب حزم نود"
  else
    if npm install -g --prefix "$NPM" $NPM_PKGS >/dev/null 2>&1; then
      ok "حزم نود اتنصبت في $NPM"
    else
      bad "تنصيب حزم نود"
    fi
  fi
  for b in ast-grep chrome-devtools-mcp mcp-server-filesystem; do
    [ -e "$NPM/bin/$b" ] || [ -e "$NPM/node_modules/.bin/$b" ] && ok "bin: $b" || warn "bin مفقود: $b"
  done
else
  bad "npm مش موجود"
fi

# ---------------------------------------------------------------------------
# 6. OCR عربي + المهارات + المستودعات
# ---------------------------------------------------------------------------
log "6/7 OCR عربي (tesseract ara)"
if [ -f "$TESS/ara.traineddata" ]; then
  ok "ara.traineddata موجود"
elif [ "$OFFLINE" = "1" ]; then
  warn "مفيش شبكة — ara.traineddata مش هيتحمل"
else
  if curl -fsSL -o "$TESS/ara.traineddata" \
      https://raw.githubusercontent.com/tesseract-ocr/tessdata_fast/main/ara.traineddata; then
    ok "ara.traineddata ($(du -h "$TESS/ara.traineddata" | cut -f1))"
  else
    bad "تحميل ara.traineddata"
  fi
fi

log "7/7 المهارات والمستودعات"
clone_or_pull() {  # $1=repo  $2=target dir
  if [ -d "$2/.git" ]; then
    if [ "$OFFLINE" = "1" ]; then ok "$(basename "$2"): موجود"; return; fi
    git -C "$2" pull -q --ff-only >/dev/null 2>&1 && ok "$(basename "$2"): محدّث" || ok "$(basename "$2"): موجود (تعذّر التحديث)"
  elif [ "$OFFLINE" = "1" ]; then
    warn "$(basename "$2"): مش موجود و--offline مفعّل"
  else
    git clone -q --depth 1 "https://github.com/$1.git" "$2" >/dev/null 2>&1 \
      && ok "$(basename "$2") ← $1" || bad "clone $1"
  fi
}

clone_or_pull addyosmani/agent-skills "$SKILLS/agent-skills"
n=$(find "$SKILLS/agent-skills" -name SKILL.md 2>/dev/null | wc -l)
[ "$n" -ge 20 ] && ok "مهارات جاهزة: $n" || warn "عدد المهارات: $n"

if [ -n "$VENDOR_ARCHIVES" ] && [ -d "$VENDOR_ARCHIVES" ]; then
  log "المستودعات من أرشيف محلي ($VENDOR_ARCHIVES) بدل الشبكة"
  if ! have unzip; then warn "unzip مش موجود — مش هنقدر نفك الأرشيف"
  else
    n=0
    for z in "$VENDOR_ARCHIVES"/*.zip; do
      [ -e "$z" ] || continue
      name="$(basename "$z" .zip)"
      if [ -d "$VENDOR/$name" ]; then ok "$name: موجود"; continue; fi
      if unzip -q -o "$z" -d "$VENDOR"; then ok "$name ← $(basename "$z")"; n=$((n+1)); else bad "فك $name"; fi
    done
    [ "$n" -gt 0 ] && ok "اتفك $n أرشيف في $VENDOR"
  fi
elif [ -f "$REPO_ROOT/Tools/clone-all.sh" ]; then
  if [ "$OFFLINE" = "1" ]; then warn "من غير شبكة — المستودعات مش هتتنزل"
  else
    bash "$REPO_ROOT/Tools/clone-all.sh" "$VENDOR" >/dev/null 2>&1 \
      && ok "المستودعات التسعة ← $VENDOR" || warn "clone-all.sh رجع خطأ (شوف $VENDOR)"
  fi
fi

# ---------------------------------------------------------------------------
# 8. الأدوات التقيلة (اختياري)
# ---------------------------------------------------------------------------
if [ "$WITH_HEAVY" = "1" ]; then
  log "إضافي: أدوات الميديا التقيلة (torch — بتاخد وقت وذاكرة)"
  if [ -f "$REPO_ROOT/Workflows/00_setup.sh" ]; then
    bash "$REPO_ROOT/Workflows/00_setup.sh" && ok "Workflows/00_setup.sh خلص" || bad "Workflows/00_setup.sh"
  else
    warn "Workflows/00_setup.sh مش موجود"
  fi
fi

# ---------------------------------------------------------------------------
# 9. ملف البيئة
# ---------------------------------------------------------------------------
cat > "$PREFIX/env.sh" <<EOF
# استخدمه بـ:  source $PREFIX/env.sh
export AGENT_TOOLKIT_PREFIX="$PREFIX"
export PATH="$VENV/bin:$NPM/bin:$BIN:\$PATH"
export TESSDATA_PREFIX="$TESS"
EOF
ok "ملف البيئة: $PREFIX/env.sh"

for f in mcp-probe.py verify-toolkit.sh; do
  if [ -f "$REPO_ROOT/Tools/$f" ]; then
    cp "$REPO_ROOT/Tools/$f" "$BIN/$( [ "$f" = verify-toolkit.sh ] && echo verify.sh || echo "$f" )"
  fi
done
chmod +x "$BIN/verify.sh" 2>/dev/null
ok "أدوات الفحص: $BIN/mcp-probe.py · $BIN/verify.sh"

# ---------------------------------------------------------------------------
# 10. الفحص
# ---------------------------------------------------------------------------
if [ "$DO_VERIFY" = "1" ]; then
  log "الفحص الفعلي (--verify)"
  AGENT_TOOLKIT_PREFIX="$PREFIX" bash "$BIN/verify.sh" || true
fi

log "الخلاصة"
if [ ${#FAILED[@]} -eq 0 ]; then
  printf "  \033[32mكل حاجة تمام.\033[0m\n"
else
  printf "  \033[33mفشل %d عنصر:\033[0m\n" "${#FAILED[@]}"
  for f in "${FAILED[@]}"; do printf "   - %s\n" "$f"; done
  exit 1
fi
cat <<EOF

  التسليح خلص. فعّل البيئة في أي وكيل:
      source $PREFIX/env.sh
  أو ضيف السطر ده لملف الـshell:
      . $PREFIX/env.sh

  المهارات:      $SKILLS/agent-skills
  المستودعات:    $VENDOR
  سيرفرات MCP:   $NPM/bin (chrome-devtools-mcp · playwright-mcp · context7-mcp · mcp-server-filesystem)

  لفحص إن كل حاجة شغالة:   bash $BIN/verify.sh
EOF
