# الفيديو

المونتاج بالكود، الكابشن المتزامن، وحذف السكوت.

## الأدوات

| الأداة | الترخيص | بتعمل إيه |
|---|---|---|
| FFmpeg | LGPL-2.1+ | المحرك الأساسي لكل عمليات الفيديو |
| MoviePy | MIT | مونتاج بالكود: نصوص، كابشن، انتقالات |
| auto-editor | Unlicense | حذف لحظات السكوت |
| Motion Canvas | MIT | موشن جرافيك 2D بالكود |
| Practical-RIFE | MIT | رفع عدد الفريمات |
| yt-dlp | Unlicense | تنزيل الفيديوهات |

---

## أهم حاجة في المجلد ده: النص العربي

`MoviePy` عنده مشكلة معروفة في رسم العربي. `TextClip` بيحسب عرض النص من `font.getbbox()` وده بيقلل عرض العربي المتشكّل، والنتيجة إن **شمال كل سطر بيتقص**. وكمان لو النص أكتر من سطر، بيقص كل السطور بعرض السطر الأول.

الحل في `ar_text.py`:

```python
from ar_text import ar_text_clip

card = ar_text_clip("أول خطوة", 72, "white")
card.with_position(("center", 640)).with_start(0.5).with_duration(2.0)
```

الطريقة: بنرسم النص بـ PIL/HarfBuzz مباشرة بـ `direction="rtl", language="ar"`، وبعدين بنقص على `alpha.getbbox()` الحقيقي. ده بيلغي مسار MoviePy المكسور خالص.

**قاعدتين مهمتين:**

1. **متستخدمش** `arabic_reshaper` + `python-bidi` مع MoviePy هنا. الـ PIL في البيئة دي فيه HarfBuzz مدمج وبيشكّل العربي بنفسه، فالمعالجة المسبقة بتقلب النص ويطلع معكوس.
2. **سطر واحد لكل `TextClip`**. متحطّش `\n` في نفس الـ clip.

الخط المستخدم: `NotoSansArabic-Bold.ttf`. لو مش موجود عندك، نزّل أي خط عربي ومرّر مساره.

---

## المونتاج

```python
from moviepy import ImageClip, CompositeVideoClip, AudioFileClip, vfx
from ar_text import ar_text_clip

comp = CompositeVideoClip([bg, caption], size=(720, 1280))
comp.with_duration(d).with_audio(audio).write_videofile(
    "out.mp4", fps=30, codec="libx264", audio_codec="aac",
    preset="ultrafast", ffmpeg_params=["-pix_fmt", "yuv420p"], logger=None)
```

`-pix_fmt yuv420p` مهم — من غيره الفيديو مش هيفتح على الموبايل.

## حذف السكوت

```bash
auto-editor input.mp4 --output out.mp4 --quiet
```

> **تحذير:** نسخ auto-editor الجديدة (29.x) بتتوزّع كـ binary محتاج glibc 2.38. على Ubuntu 22.04 (glibc 2.35) مش هتشتغل. استخدم آخر نسخة Python:
> ```bash
> pip install --no-deps "git+https://github.com/WyattBlue/auto-editor@24w03a"
> pip install av
> ```

## رفع عدد الفريمات

```bash
# الطريقة المؤكدة — FFmpeg
ffmpeg -y -i in.mp4 -filter:v "minterpolate=fps=60:mi_mode=mci:mc_mode=aobmc:vsbmc=1" \
  -c:v libx264 -preset ultrafast -c:a copy out60.mp4
```

بطيء (حوالي 11× أبطأ من الوقت الحقيقي) بس شغال ومضبوط.

Practical-RIFE أسرع بكتير لو قدرت تشغّله — الأوزان موجودة على Google Drive في الريبو الرسمي.

## تنزيل فيديو

```bash
yt-dlp -f "bestvideo[height<=1080]+bestaudio/best" \
  --merge-output-format mp4 -o "%(title)s.%(ext)s" "URL"
```

> **ملحوظة:** يوتيوب بيحجب بعض السيرفرات برسالة `Sign in to confirm you're not a bot`. الحل: صدّر الكوكيز من متصفحك واستخدم `--cookies cookies.txt`. المواقع التانية شغالة عادي.

## الملفات

| الملف | بيعمل إيه |
|---|---|
| `ar_text.py` | رسم النص العربي الصح لـ MoviePy |
| `wx_align_pass2.py` | توقيت كل كلمة (المرحلة التانية من الكابشن) |
| `make_reel.py` | الـ workflow كامل: نص ← فيديو بكابشن متزامن |
