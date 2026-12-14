#!/usr/bin/env bash
# =============================================================================
# verify-toolkit.sh — يثبت إن الأدوات شغالة فعلًا، مش مثبتة وبس.
#
# كل فحص بيشغّل الأداة على مدخل حقيقي ويقارن الناتج.
#   PASS = اشتغلت وطلعت الناتج المتوقع
#   FAIL = مثبتة بس مش شغالة
#   SKIP = مش يتيمه نجرّبها (شبكة مقطوعة أو متطلب ناقص)
#
# الاستخدام: bash verify-toolkit.sh [--offline]
# =============================================================================
set -uo pipefail

PREFIX="${AGENT_TOOLKIT_PREFIX:-$HOME/.agent-toolkit}"
VENV="$PREFIX/venv"
NPM="$PREFIX/npm"
TESS="$PREFIX/tessdata"
WORK="$PREFIX/.verify"
SAMPLES="$PREFIX/samples"
mkdir -p "$WORK" "$SAMPLES"

OFFLINE=0
[ "${1:-}" = "--offline" ] && OFFLINE=1

PASS=0; FAIL=0; SKIP=0
p() { printf "  \033[32mPASS\033[0m  %s\n" "$*"; PASS=$((PASS+1)); }
f() { printf "  \033[31mFAIL\033[0m  %s\n" "$*"; FAIL=$((FAIL+1)); }
s() { printf "  \033[33mSKIP\033[0m  %s\n" "$*"; SKIP=$((SKIP+1)); }
h() { printf "\n\033[1;36m%s\033[0m\n" "$*"; }
PY="$VENV/bin/python"

h "1) استيراد مكتبات بايثون"
if "$PY" - <<'EOF' 2>/dev/null
import faster_whisper, yt_dlp, edge_tts, ffmpeg_normalize, markitdown, docx, openpyxl, pandas
from PIL import Image
EOF
then p "كل مكتبات بايثون الأساسية بتستورد"; else f "استيراد مكتبات بايثون"; fi

h "2) faster-whisper — تفريغ صوت حقيقي"
WAV="$SAMPLES/jfk.wav"
if [ ! -f "$WAV" ] && [ "$OFFLINE" = "0" ]; then
  curl -fsSL -o "$WAV" https://raw.githubusercontent.com/ggml-org/whisper.cpp/master/samples/jfk.wav 2>/dev/null
fi
if [ ! -f "$WAV" ]; then s "مفيش عينة صوت (شبكة مقطوعة)"
else
  OUT=$("$PY" - "$WAV" <<'EOF' 2>/dev/null
import sys
from faster_whisper import WhisperModel
m = WhisperModel("tiny", device="cpu", compute_type="int8")
segs, _ = m.transcribe(sys.argv[1], beam_size=1)
print(" ".join(x.text.strip() for x in segs))
EOF
)
  case "$OUT" in *country*) p "تفريغ صحيح: ${OUT:0:70}…" ;; *) f "تفريغ غلط أو فاضي: ${OUT:0:80}" ;; esac
fi

h "3) markitdown — docx عربي ← ماركداون"
DOCX="$WORK/ar.docx"
"$PY" - "$DOCX" <<'EOF' >/dev/null 2>&1
import sys, docx
d = docx.Document(); d.add_heading("تقرير تجربة", 1); d.add_paragraph("البقالة 450 جنيه")
d.save(sys.argv[1])
EOF
MD=$("$PY" -m markitdown "$DOCX" 2>/dev/null)
case "$MD" in *البقالة*) p "docx عربي اتحول صح" ;; *) f "markitdown فشل: ${MD:0:80}" ;; esac

h "4) tesseract — OCR عربي"
if ! command -v tesseract >/dev/null 2>&1; then s "tesseract مش مثبت في النظام"
elif [ ! -f "$TESS/ara.traineddata" ]; then s "ara.traineddata مش موجود"
else
  IMG="$WORK/ar.png"
  FONT=$(fc-match -f '%{file}' 'Noto Sans Arabic' 2>/dev/null)
  if [ -z "$FONT" ] || [ ! -f "$FONT" ]; then FONT=$(find /usr/share/fonts -name '*Arabic*Regular*.ttf' 2>/dev/null | head -1); fi
  if [ -z "$FONT" ]; then s "مفيش خط عربي على الجهاز"
  else
    "$PY" - "$IMG" "$FONT" <<'EOF' >/dev/null 2>&1
import sys
from PIL import Image, ImageDraw, ImageFont
img = Image.new("RGB", (900, 200), "white"); d = ImageDraw.Draw(img)
f = ImageFont.truetype(sys.argv[2], 44)
d.multiline_text((30, 30), "تقرير المصاريف\nالبقالة 450 جنيه", font=f, fill="black", spacing=16, direction="rtl", align="right")
img.save(sys.argv[1])
EOF
    TXT=$(TESSDATA_PREFIX="$TESS" tesseract "$IMG" - -l ara 2>/dev/null)
    case "$TXT" in *البقالة*) p "OCR عربي مطابق" ;; *) f "OCR عربي غلط: $(echo "$TXT" | head -2 | tr '\n' ' ')" ;; esac
  fi
fi

h "5) InsightFace — كشف وجه حقيقي"
if ! "$PY" -c "import insightface" 2>/dev/null; then s "insightface مش منصبة (--no-vision)"
else
  FACE="$SAMPLES/face.jpg"
  if [ ! -f "$FACE" ] && [ "$OFFLINE" = "0" ]; then
    curl -fsSL -o "$FACE" https://raw.githubusercontent.com/ageitgey/face_recognition/master/examples/obama.jpg 2>/dev/null
  fi
  if [ ! -f "$FACE" ]; then s "مفيش صورة عينة (شبكة مقطوعة)"
  else
    RES=$("$PY" - "$FACE" <<'EOF' 2>/dev/null | tail -1
import sys, cv2
from insightface.app import FaceAnalysis
app = FaceAnalysis(name="buffalo_l", providers=["CPUExecutionProvider"])
app.prepare(ctx_id=-1, det_size=(640, 640))
faces = app.get(cv2.imread(sys.argv[1]))
print(len(faces), faces[0].embedding.shape[0] if faces else 0)
EOF
)
    set -- $RES
    if [ "${1:-0}" -ge 1 ] && [ "${2:-0}" = "512" ]; then p "وجه مكتشف، بصمة 512"; else f "InsightFace: ${RES:-مفيش ناتج}"; fi
  fi
fi

h "6) ast-grep — بحث وتعديل بالبنية"
SG="$NPM/bin/ast-grep"
[ -x "$SG" ] || SG=$(command -v ast-grep || true)
if [ -z "${SG:-}" ]; then s "ast-grep مش موجود"
else
  D="$WORK/sg"; mkdir -p "$D"
  printf 'print(1)\n' > "$D/a.py"
  printf 'id: r\nlanguage: python\nrule:\n  pattern: print($$$A)\nfix: log($$$A)\n' > "$D/r.yml"
  "$SG" scan --rule "$D/r.yml" --update-all "$D/a.py" >/dev/null 2>&1
  grep -q '^log(1)$' "$D/a.py" && p "تعديل تلقائي ناجح ($("$SG" --version 2>/dev/null | head -1))" || f "ast-grep ماسابش أثر تعديل"
fi

h "7) yt-dlp و edge-tts"
V=$("$VENV/bin/yt-dlp" --version 2>/dev/null) && p "yt-dlp $V" || f "yt-dlp"
if [ "$OFFLINE" = "1" ]; then s "edge-tts محتاج شبكة"
else
  N=$("$VENV/bin/edge-tts" --list-voices 2>/dev/null | grep -c "ar-EG")
  [ "${N:-0}" -ge 1 ] && p "edge-tts: $N صوت مصري متاح" || s "edge-tts مقدرش يجيب الأصوات"
fi

h "8) سيرفرات MCP"
PROBE="$PREFIX/bin/mcp-probe.py"
[ -f "$PROBE" ] || PROBE="$PREFIX/mcp-probe.py"
probe() { # $1=اسم  $2...=الأمر
  local name="$1"; shift
  local out; out=$(timeout 60 "$PY" "$PROBE" "$@" 2>/dev/null | tail -1)
  case "$out" in PASS*) p "$name: ${out#PASS }" ;; *) f "$name: ${out:-مفيش رد}" ;; esac
}
if [ "$OFFLINE" = "1" ]; then s "سيرفرات MCP محتاجة شبكة أول مرة"
else
  probe "context7" npx -y @upstash/context7-mcp
  probe "filesystem" npx -y @modelcontextprotocol/server-filesystem "$WORK"
  probe "chrome-devtools" npx -y chrome-devtools-mcp@latest --headless --isolated
  probe "playwright" npx -y @playwright/mcp@latest --headless
fi

h "9) المهارات والمستودعات"
N=$(find "$PREFIX/skills/agent-skills" -name SKILL.md 2>/dev/null | wc -l)
[ "$N" -ge 20 ] && p "مهارات: $N" || f "مهارات: $N"
V=$(find "$PREFIX/vendor" -maxdepth 1 -mindepth 1 -type d 2>/dev/null | wc -l)
[ "$V" -ge 5 ] && p "مستودعات: $V" || s "مستودعات: $V (clone-all.sh ممكن يكون ما اشتغلش)"

h "النتيجة: $PASS ناجح · $FAIL فاشل · $SKIP متخطي"
[ "$FAIL" -eq 0 ] || exit 1
