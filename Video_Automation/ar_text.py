"""Arabic-safe text clip for MoviePy.

MoviePy 2.2.1's TextClip sizes its canvas from PIL's font.getbbox(), which
under-reports the width of shaped Arabic (RTL) runs, so the left edge of every
line gets cut off. Rendering the text with PIL/HarfBuzz ourselves and cropping
to the real alpha bounding box avoids that path entirely.
"""
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from moviepy import ImageClip

FONT = "/usr/share/fonts/truetype/noto/NotoSansArabic-Bold.ttf"


def ar_text_clip(text, font_size=72, color="white", font_path=FONT):
    font = ImageFont.truetype(font_path, font_size, layout_engine=ImageFont.Layout.RAQM)
    kw = dict(direction="rtl", language="ar")
    bbox = font.getbbox(text, **kw)
    pad = font_size  # generous pad; we crop to alpha afterwards
    w = bbox[2] - bbox[0] + 2 * pad
    h = bbox[3] - bbox[1] + 2 * pad
    img = Image.new("RGBA", (int(w), int(h)), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.text((pad - bbox[0], pad - bbox[1]), text, font=font, fill=color, **kw)
    alpha_bbox = img.split()[3].getbbox()
    img = img.crop(alpha_bbox)
    return ImageClip(np.array(img)), img.size


if __name__ == "__main__":
    W, H = 720, 1280
    top = np.array([12, 28, 52]); bot = np.array([4, 10, 22])
    g = np.linspace(0, 1, H)[:, None, None]
    bg = np.repeat((top * (1 - g) + bot * g).astype(np.uint8), W, axis=1)
    bgclip = ImageClip(bg).with_duration(6.0)

    from moviepy import CompositeVideoClip, AudioFileClip, vfx
    specs = [("أول خطوة", 72, "white", 300, 0.6),
             ("في المونتاج", 72, "white", 400, 0.6),
             ("تنظيف الصوت", 44, "#8ecbff", 560, 1.0),
             ("وكابشن متزامن", 44, "#8ecbff", 625, 1.0)]
    clips = [bgclip]
    for text, size, col, y, fade in specs:
        c, sz = ar_text_clip(text, size, col)
        print(f"  {text!r} rendered {sz}")
        clips.append(c.with_position(("center", y)).with_effects([vfx.FadeIn(fade)]))

    audio = AudioFileClip("samples/spk_a1.mp3")
    d = min(6.0, audio.duration)
    comp = CompositeVideoClip(clips, size=(W, H)).with_duration(d).with_audio(audio.subclipped(0, d))
    comp.write_videofile("work/moviepy_test5.mp4", fps=30, codec="libx264",
                         audio_codec="aac", preset="ultrafast", logger=None)
    print("OK")
