#!/usr/bin/env bash
# =============================================================================
# restore-vendor-archives.sh — يجمّع أرشيفات المستودعات ويفكها في مكانها
#
# ليه الأجزاء؟ درايف بيرفض أي ملف أكبر من 25 ميجا في الرفع البرمجي،
# فالأرشيفات الكبيرة مقسومة أجزاء 20 ميجا. السكربت ده بيجمّعها تاني.
#
# الاستخدام:
#   bash Tools/restore-vendor-archives.sh <مجلد-الأرشيفات> [مجلد-الوجهة]
#
# مثال بعد ما تنزّل فولدر «أدوات الوكلاء» من درايف:
#   bash Tools/restore-vendor-archives.sh ~/Downloads/أدوات-الوكلاء
#   bash Tools/install-agent-toolkit.sh --vendor-archives ~/.agent-toolkit/vendor-archives --verify
# =============================================================================
set -uo pipefail

SRC="${1:-.}"
DEST="${2:-${AGENT_TOOLKIT_PREFIX:-$HOME/.agent-toolkit}/vendor}"
TMP="${TMPDIR:-/tmp}/restore-vendor.$$"
mkdir -p "$DEST" "$TMP"

command -v unzip >/dev/null 2>&1 || { echo "محتاج unzip" >&2; exit 1; }
[ -d "$SRC" ] || { echo "مجلد مش موجود: $SRC" >&2; exit 1; }

cd "$SRC" || exit 1
ok=0; fail=0

# ١. أي أرشيف مقسوم أجزاء
for base in $(ls *.zip.part-* 2>/dev/null | sed 's/\.part-[0-9]*$//' | sort -u); do
  echo "== بتجميع $base"
  if cat "$base".part-* > "$TMP/$base" 2>/dev/null; then
    if unzip -q -o "$TMP/$base" -d "$DEST"; then echo "   ✓ اتفك في $DEST"; ok=$((ok+1));
    else echo "   ✗ فشل فك $base"; fail=$((fail+1)); fi
  else
    echo "   ✗ فشل تجميع $base"; fail=$((fail+1))
  fi
done

# ٢. الأرشيفات الكاملة (اللي أقل من 25 ميجا)
for z in *.zip; do
  [ -e "$z" ] || continue
  base="$(basename "$z" .zip)"
  if [ -d "$DEST/$base" ]; then echo "= $base موجود"; continue; fi
  if unzip -q -o "$z" -d "$DEST"; then echo "✓ $base"; ok=$((ok+1));
  else echo "✗ $z"; fail=$((fail+1)); fi
done

rm -rf "$TMP"
echo
echo "خلص: $ok نجح · $fail فشل — المستودعات في $DEST"
[ "$fail" -eq 0 ] || exit 1
