#!/usr/bin/env python3
"""Single source of truth for the tool inventory.

Emits:
  Tools/README.md       the in-repo table
  /tmp/inventory.html   the printable version (wkhtmltopdf -> PDF)
"""
import html
import os

# section -> (name, repo, license, size_kb, status, what it does)
# status: ok = working here, opt = works with a caveat, no = excluded or unusable
DATA = [
    ("السكريبت والأفكار", "Scripts", [
        ("Ollama", "ollama/ollama", "MIT", 101197, "ok",
         "تشغيل موديل ذكاء اصطناعي على جهازك مجانًا، لتوليد الأفكار وكتابة السكريبت بدون API key"),
        ("openai/whisper", "openai/whisper", "MIT", 12797, "ok",
         "تفريغ أي صوت أو فيديو لنص"),
        ("last30days-skill", "mvanhorn/last30days-skill", "MIT", 60811, "ok",
         "بحث اجتماعي للوكلاء: بيدور على اللي trending آخر ٣٠ يوم بأرقام حقيقية، عشان تجيب أفكار محتوى"),
    ]),

    ("الصوت", "Audio", [
        ("edge-tts", "rany2/edge-tts", "LGPL-3.0", 2667, "ok",
         "نص ← كلام بأصوات طبيعية، فيه صوت مصري (سلمى وشاكر)، بدون API key"),
        ("WhisperX", "m-bain/whisperX", "BSD-2-Clause", 42007, "ok",
         "تفريغ الكلام مع توقيت كل كلمة — ده اللي بيعمل الكابشن المتزامن"),
        ("DeepFilterNet", "Rikorose/DeepFilterNet", "Apache-2.0 / MIT", 179186, "ok",
         "إزالة الدوشة وضوضاء الخلفية بالذكاء الاصطناعي"),
        ("Demucs", "facebookresearch/demucs", "MIT", 78580, "ok",
         "فصل الصوت البشري عن الموسيقى والمؤثرات"),
        ("ffmpeg-normalize", "slhck/ffmpeg-normalize", "MIT", 4263, "ok",
         "توحيد مستوى الصوت كله على -16 LUFS"),
        ("sherpa-onnx", "k2-fsa/sherpa-onnx", "Apache-2.0", 20840, "ok",
         "تمييز المتحدثين — مين بيتكلم وإمتى، بدون أي token"),
        ("Piper", "rhasspy/piper", "MIT", 218456, "opt",
         "تحويل نص لكلام على الجهاز بدون إنترنت (المشروع متوقف عن التطوير بس شغال)"),
        ("pyannote", "pyannote/pyannote-audio", "MIT", 277172, "opt",
         "تمييز متحدثين — الكود MIT بس الموديلات محجوبة على Hugging Face ومحتاجة token"),
    ]),

    ("الصورة", "Visuals", [
        ("rembg", "danielgatis/rembg", "MIT", 90036, "ok",
         "إزالة خلفية أي صورة وإخراج PNG مفرغة"),
        ("Real-ESRGAN", "xinntao/Real-ESRGAN", "BSD-3-Clause", 5514, "ok",
         "تكبير الصور الضعيفة ٤ أضعاف بجودة حقيقية"),
        ("GFPGAN", "TencentARC/GFPGAN", "Apache-2.0", 5467, "ok",
         "ترميم وتحسين الوشوش في الصور القديمة أو المشوشة"),
        ("ComfyUI", "comfyanonymous/ComfyUI", "GPL-3.0", 110631, "opt",
         "توليد صور بالذكاء الاصطناعي على جهازك — محتاج كارت شاشة قوي"),
    ]),

    ("الفيديو والمونتاج", "Video_Automation", [
        ("FFmpeg", "FFmpeg/FFmpeg", "LGPL-2.1+", 524820, "ok",
         "المحرك الأساسي لأي عملية فيديو: قص، دمج، تحويل، ضغط"),
        ("MoviePy", "Zulko/moviepy", "MIT", 169976, "ok",
         "مونتاج كامل بالكود: نصوص، كابشن، انتقالات، تركيب صوت"),
        ("auto-editor", "WyattBlue/auto-editor", "Unlicense", 122141, "ok",
         "حذف لحظات السكوت والوقفات الميتة أوتوماتيك"),
        ("Motion Canvas", "motion-canvas/motion-canvas", "MIT", 11047, "opt",
         "فيديوهات شرح وموشن جرافيك 2D بالكود (محتاج متصفح headless للرندر)"),
        ("Practical-RIFE", "hzwer/Practical-RIFE", "MIT", 3098, "opt",
         "رفع عدد الفريمات من ٣٠ لـ ٦٠ لحركة أنعم أو سلو موشن"),
        ("yt-dlp", "yt-dlp/yt-dlp", "Unlicense", 65801, "ok",
         "تنزيل الفيديوهات والصوتيات والترجمات من يوتيوب ومنصات كتير"),
        ("ffmpeg-skill", "kajisho5/ffmpeg-skill", "MIT", 135168, "ok",
         "٤١ أداة FFmpeg جاهزة لوكلاء البرمجة عن طريق MCP — الوكيل يعدّل الفيديو ويتأكد من الناتج"),
    ]),

    ("التصميم", "Design", [
        ("awesome-design-md", "VoltAgent/awesome-design-md", "MIT", 6554, "ok",
         "ملفات DESIGN.md جاهزة من مواقع حقيقية، تحطها في المشروع والوكيل يبني UI بنفس الهوية"),
        ("blender-skills", "arjun988/blender-skills", "MIT", 6042, "ok",
         "٩٥ مهارة Blender للوكلاء — موديلينج وإضاءة وريندر بأوامر"),
    ]),

    ("الوكلاء", "Agents", [
        ("superpowers", "obra/superpowers", "MIT", 3584, "ok",
         "إطار مهارات ومنهجية تطوير كاملة للوكلاء"),
        ("Plannotator", "backnotprop/Plannotator", "Apache-2.0 OR MIT", 501760, "ok",
         "تعليق ومراجعة الخطط والمواصفات والـ diffs مع الوكيل قبل التنفيذ"),
        ("CLI-Anything", "HKUDS/CLI-Anything", "Apache-2.0", 99328, "ok",
         "تخلي أي برنامج قابل للاستخدام من الوكلاء عن طريق توليد CLI ليه"),
        ("Orca", "stablyai/Orca", "MIT", 555008, "ok",
         "تشغيل بوتات على Claude Code أو Codex بتاعك من Slack أو الموبايل"),
        ("t3code", "pingdotgg/t3code", "MIT", 669696, "ok",
         "لوحة تحكم مفتوحة المصدر لوكلاء البرمجة"),
    ]),

    ("أدوات مستبعدة أو مش قابلة للتشغيل", "Tools", [
        ("context-mode", "mksglu/context-mode", "Elastic-2.0", 70259, "no",
         "مستبعد: ترخيصه Elastic License 2.0 مش مفتوح المصدر، وبيمنع تقديمه كخدمة"),
        ("Wav2Lip", "Rudrabha/Wav2Lip", "NONE", 550, "no",
         "مستبعد: مفيش ترخيص مفتوح خالص، والـ README بيقول بحثي/أكاديمي بس وممنوع تجاريًا"),
        ("Inochi2D", "Inochi2D/inochi-creator", "BSD-2-Clause", 31033, "no",
         "مش بيشتغل: تطبيق سطح مكتب بـ OpenGL، بيكراش بدون شاشة، مفيش وضع headless"),
        ("AnimatedDrawings", "facebookresearch/AnimatedDrawings", "MIT", 112956, "no",
         "المشروع متوقف (archived) ولسه مااتجربش — مش مثبت"),
    ]),
]

STATUS_AR = {"ok": "شغال", "opt": "شغال بتحفظ", "no": "مستبعد / مش شغال"}
NL = chr(10)


def human(kb):
    if kb >= 1024 * 1024:
        return f"{kb / 1024 / 1024:.1f} GB"
    if kb >= 1024:
        return f"{kb / 1024:.0f} MB"
    return f"{kb} KB"


def totals():
    allitems = [i for _, _, items in DATA for i in items]
    ok = [i for i in allitems if i[4] != "no"]
    return len(allitems), len(ok), sum(i[3] for i in allitems)


def write_markdown(path):
    n, ok, kb = totals()
    L = ["# الأدوات — كل اللي نزلناه من GitHub", ""]
    L += [f"الإجمالي: **{n}** أداة، منها **{ok}** شغالة أو شغالة بتحفظ. "
          f"الحجم الكلي للمصادر: **{human(kb)}**.", ""]
    L += ["| # | الأداة | المستودع | الترخيص | الحجم | الحالة | بتعمل إيه |",
          "|---|---|---|---|---|---|---|"]
    i = 0
    for title, folder, items in DATA:
        L.append(f"| | **{title}** | | | | | |")
        for name, repo, lic, size, status, what in items:
            i += 1
            L.append(f"| {i} | {name} | [{repo}](https://github.com/{repo}) | {lic} | "
                     f"{human(size)} | {STATUS_AR[status]} | {what} |")
    L += ["", "## ملاحظات", "",
          "- التراخيص متأكدة من ملف LICENSE جوه كل مستودع، مش من وصف.",
          "- **context-mode** و **Wav2Lip** مستبعدين: الأول Elastic-2.0 والتاني مفيش ترخيص مفتوح.",
          "- **Inochi2D** مش بيشتغل على سيرفر بدون شاشة، و**AnimatedDrawings** متوقف ولسه مااتجربش.",
          "- الأعمدة بالحجم الكلي للمستودع على GitHub، مش حجم التثبيت.",
          ""]
    open(path, "w", encoding="utf-8").write(NL.join(L))
    print("wrote", path)


CSS = """
@page { size: A4; margin: 13mm 11mm; }
body { font-family: 'Noto Sans Arabic','DejaVu Sans',sans-serif;
       direction: rtl; font-size: 9.5pt; color: #17202a; }
h1 { font-size: 18pt; margin: 0 0 1mm 0; color: #0f2b46; }
.sub { font-size: 8.5pt; color: #5b6b7c; margin-bottom: 4mm; }
.sum { background: #eef4fa; border: .5pt solid #c8dcee; padding: 2.5mm 3.5mm;
       margin: 0 0 5mm 0; font-size: 9pt; }
h2 { font-size: 12pt; color: #0f4c81; margin: 6mm 0 2mm 0;
     border-right: 4px solid #2f80c9; padding-right: 3mm; }
.card { border: .5pt solid #d3dee8; border-right: 3px solid #9dbcd8;
        padding: 2mm 3mm; margin-bottom: 2mm; background: #fbfdff; }
.card.no { border-right-color: #c98080; background: #fdf8f8; }
.card.opt { border-right-color: #d9b268; }
.line1 { margin-bottom: .8mm; }
.name { font-weight: bold; font-size: 10pt; color: #0f2b46; }
.repo { font-family: 'DejaVu Sans Mono',monospace; font-size: 7.3pt; color: #2f5d8a;
        direction: ltr; unicode-bidi: embed; }
.tags { font-size: 7.8pt; color: #55677a; margin-bottom: .8mm; }
.tag { background: #e8eff6; border-radius: 2px; padding: 0 1.2mm; margin-left: 1.5mm; }
.ok { color: #1e7a44; font-weight: bold; }
.opt2 { color: #9a6206; font-weight: bold; }
.no2 { color: #a32020; font-weight: bold; }
.what { font-size: 8.7pt; line-height: 1.45; }
.foot { margin-top: 5mm; font-size: 7.5pt; color: #7b8794;
        border-top: .4pt solid #dbe3ea; padding-top: 2mm; }
"""


def write_html(path):
    n, ok, kb = totals()
    cls = {"ok": "ok", "opt": "opt2", "no": "no2"}
    H = ['<!DOCTYPE html><html dir="rtl" lang="ar"><head><meta charset="utf-8">',
         f"<style>{CSS}</style></head><body>",
         "<h1>الأدوات — كل اللي نزلناه من GitHub</h1>",
         '<div class="sub">عبدالله سعيد</div>',
         f'<div class="sum"><b>{n}</b> أداة إجمالًا، منها <b>{ok}</b> شغالة أو شغالة بتحفظ. '
         f'الباقي مستبعد لسبب مكتوب. الحجم الكلي للمصادر <b>{human(kb)}</b>. '
         f'كل التراخيص متأكدة من ملف LICENSE جوه كل مستودع.</div>']
    i = 0
    for title, folder, items in DATA:
        H.append(f"<h2>{title} <span style='font-size:8pt;color:#8494a6'>({folder}/)</span></h2>")
        for name, repo, lic, size, status, what in items:
            i += 1
            c = "" if status == "ok" else ("no" if status == "no" else "opt")
            H.append(
                f'<div class="card {c}">'
                f'<div class="line1"><span class="name">{i}. {html.escape(name)}</span> '
                f'&nbsp;<span class="repo">{html.escape(repo)}</span></div>'
                f'<div class="tags">'
                f'<span class="tag">{html.escape(lic)}</span>'
                f'<span class="tag">{human(size)}</span>'
                f'<span class="{cls[status]}">{STATUS_AR[status]}</span>'
                f'</div>'
                f'<div class="what">{html.escape(what)}</div>'
                f'</div>')
    H.append("<div class='foot'>الأحجام هي حجم المستودع على GitHub مش حجم التثبيت. "
             "context-mode مستبعد (Elastic-2.0) وWav2Lip مستبعد (بدون ترخيص مفتوح). "
             "Inochi2D محتاج شاشة، وAnimatedDrawings متوقف ولسه مااتجربش.</div>")
    H.append("</body></html>")
    open(path, "w", encoding="utf-8").write(NL.join(H))
    print("wrote", path)


if __name__ == "__main__":
    root = "/home/sandbox/Content-Creation-Infrastructure"
    os.makedirs(os.path.join(root, "Tools"), exist_ok=True)
    write_markdown(os.path.join(root, "Tools", "README.md"))
    write_html("/tmp/inventory.html")
