#!/usr/bin/env python3
"""Render the tool inventory to a clean Arabic PDF with reportlab.

Two problems this solves:

1. reportlab does not shape Arabic, so every string goes through arabic_reshaper
   (Arabic Presentation Forms-B) and python-bidi (visual order) before drawing.
2. Noto Sans Arabic contains no Latin glyphs at all, so mixed strings like
   "الأدوات — GitHub" render Latin characters as empty boxes. Every string is
   therefore split into Arabic and Latin runs and each run is drawn with a font
   that actually has those glyphs.
"""
import os
import sys

import arabic_reshaper
from bidi.algorithm import get_display
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

sys.path.insert(0, "/home/sandbox/Content-Creation-Infrastructure")
from scripts_build_inventory import DATA, STATUS_AR, human, totals  # noqa: E402

AR = "/usr/share/fonts/truetype/noto/NotoSansArabic-Regular.ttf"
ARB = "/usr/share/fonts/truetype/noto/NotoSansArabic-Bold.ttf"
LAT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
LATB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"

for path, name in [(AR, "Ar"), (ARB, "ArB"), (LAT, "Lat"), (LATB, "LatB"), (MONO, "Mono")]:
    if not os.path.exists(path):
        sys.exit(f"missing font: {path}")
    pdfmetrics.registerFont(TTFont(name, path))

W, H = A4
ML, MR, MT, MB = 34, 34, 34, 30
CW = W - ML - MR

NAVY = HexColor("#0f2b46")
BLUE = HexColor("#0f4c81")
GREY = HexColor("#5b6b7c")
LINE = HexColor("#d3dee8")
INK = HexColor("#17202a")
BG = HexColor("#fbfdff")
BGRED = HexColor("#fdf8f8")
GREEN = HexColor("#1e7a44")
AMBER = HexColor("#9a6206")
RED = HexColor("#a32020")


def is_ar(ch):
    o = ord(ch)
    return (0x0600 <= o <= 0x06FF or 0xFB50 <= o <= 0xFDFF or 0xFE70 <= o <= 0xFEFF)


def runs_of(visual):
    """Split a visual-order string into (text, is_arabic) runs."""
    out, cur, curtype = [], "", None
    for ch in visual:
        t = is_ar(ch)
        if ch == " " or curtype is None or t == curtype:
            cur += ch
            if curtype is None:
                curtype = t
        else:
            out.append((cur, curtype))
            cur, curtype = ch, t
    if cur:
        out.append((cur, curtype))
    return out


def visual(text):
    return get_display(arabic_reshaper.reshape(text))


def width(text, size, bold=False):
    w = 0.0
    for t, a in runs_of(visual(text)):
        f = ("ArB" if bold else "Ar") if a else ("LatB" if bold else "Lat")
        w += pdfmetrics.stringWidth(t, f, size)
    return w


def draw(c, x_right, y, text, size, color, bold=False):
    """Draw mixed Arabic/Latin text ending at x_right."""
    r = runs_of(visual(text))
    total = 0.0
    for t, a in r:
        f = ("ArB" if bold else "Ar") if a else ("LatB" if bold else "Lat")
        total += pdfmetrics.stringWidth(t, f, size)
    x = x_right - total
    c.setFillColor(color)
    for t, a in r:
        f = ("ArB" if bold else "Ar") if a else ("LatB" if bold else "Lat")
        c.setFont(f, size)
        c.drawString(x, y, t)
        x += pdfmetrics.stringWidth(t, f, size)


def wrap(text, size, max_w):
    """Wrap logical text to max_w, returning logical lines."""
    words, lines, cur = text.split(" "), [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if width(trial, size) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def build(out_path):
    c = canvas.Canvas(out_path, pagesize=A4)
    c.setTitle("Tool inventory")
    n, ok, kb = totals()
    y = H - MT

    draw(c, W - MR, y - 8, "الأدوات — كل اللي نزلناه من GitHub", 16, NAVY, bold=True)
    y -= 26
    draw(c, W - MR, y, "عبدالله سعيد", 9, GREY)
    y -= 16

    box_h = 32
    c.setFillColor(HexColor("#eef4fa"))
    c.setStrokeColor(HexColor("#c8dcee"))
    c.setLineWidth(0.5)
    c.rect(ML, y - box_h, CW, box_h, fill=1, stroke=1)
    draw(c, W - MR - 10, y - 13,
         f"{n} أداة إجمالًا، منها {ok} شغالة أو شغالة بتحفظ. الباقي مستبعد لسبب مكتوب.",
         8.4, INK)
    draw(c, W - MR - 10, y - 25,
         f"الحجم الكلي للمصادر {human(kb)}. كل التراخيص متأكدة من ملف LICENSE جوه كل مستودع.",
         7.8, GREY)
    y -= box_h + 18

    idx = 0
    for title, folder, items in DATA:
        if y - 34 < MB:
            c.showPage()
            y = H - MT
        c.setFillColor(BLUE)
        c.rect(W - MR - 4, y - 11, 3, 13, fill=1, stroke=0)
        draw(c, W - MR - 12, y - 10, title, 12, BLUE, bold=True)
        c.setFont("Mono", 7.5)
        c.setFillColor(HexColor("#8494a6"))
        c.drawString(ML, y - 10, f"({folder}/)")
        y -= 20

        for name, repo, lic, size, status, what in items:
            idx += 1
            lines = wrap(what, 8.3, CW - 22)
            card_h = 13 + 12 + 13 + (len(lines) - 1) * 10.2 + 7

            if y - card_h < MB + 8:
                c.showPage()
                y = H - MT

            c.setFillColor(BGRED if status == "no" else BG)
            c.setStrokeColor(LINE)
            c.setLineWidth(0.5)
            c.rect(ML, y - card_h, CW, card_h, fill=1, stroke=1)
            c.setFillColor({"ok": HexColor("#9dbcd8"), "opt": HexColor("#d9b268"),
                            "no": HexColor("#c98080")}[status])
            c.rect(W - MR - 3, y - card_h, 3, card_h, fill=1, stroke=0)

            ty = y - 13
            draw(c, W - MR - 9, ty, f"{idx}. {name}", 9.8, NAVY, bold=True)
            nw = width(f"{idx}. {name}", 9.8, bold=True)
            c.setFont("Mono", 6.9)
            c.setFillColor(HexColor("#2f5d8a"))
            c.drawRightString(W - MR - 15 - nw, ty, repo)

            ty -= 12
            x = W - MR - 9
            c.setFont("Mono", 7.2)
            c.setFillColor(HexColor("#55677a"))
            c.drawRightString(x, ty, lic)
            x -= pdfmetrics.stringWidth(lic, "Mono", 7.2) + 11
            c.drawRightString(x, ty, human(size))
            x -= pdfmetrics.stringWidth(human(size), "Mono", 7.2) + 11
            draw(c, x, ty, STATUS_AR[status], 7.6,
                 {"ok": GREEN, "opt": AMBER, "no": RED}[status], bold=True)

            ty -= 13
            for ln in lines:
                draw(c, W - MR - 9, ty, ln, 8.3, INK)
                ty -= 10.2

            y -= card_h + 3

    if y - 46 < MB:
        c.showPage()
        y = H - MT
    y -= 4
    c.setStrokeColor(LINE)
    c.setLineWidth(0.4)
    c.line(ML, y, W - MR, y)
    y -= 11
    for note in [
        "الأحجام هي حجم المستودع على GitHub مش حجم التثبيت.",
        "context-mode مستبعد (Elastic-2.0) وWav2Lip مستبعد (بدون ترخيص مفتوح).",
        "Inochi2D محتاج شاشة، وAnimatedDrawings متوقف ولسه مااتجربش.",
    ]:
        draw(c, W - MR, y, note, 7.3, GREY)
        y -= 9.5

    c.save()
    print("wrote", out_path)


if __name__ == "__main__":
    build(sys.argv[1] if len(sys.argv) > 1 else "/tmp/inventory.pdf")
