#!/usr/bin/env python3
"""Build a vertical Reel/Short with word-synced Arabic captions, end to end.

Pipeline (every step is a free, open-source tool):
    edge-tts          text -> Egyptian Arabic speech
    ffmpeg-normalize  loudness to -16 LUFS
    whisperx          small --no_align  -> accurate text   (pass 1)
    wx_align_pass2.py -> per-word timings                  (pass 2, own process)
    MoviePy+ar_text   compositing and synced captions

Pass 1 and pass 2 run as separate processes on purpose: whisperx `small` plus
alignment in one process needs more RAM than a small machine has, and gets
OOM-killed. Split, each fits.

Usage:
    python make_reel.py --script script.txt --out reel.mp4
    python make_reel.py --script script.txt --out reel.mp4 --voice ar-EG-ShakirNeural
    python make_reel.py --script script.txt --out reel.mp4 --title "ريل تعليمي" --size 1080x1920
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from moviepy import (AudioFileClip, CompositeVideoClip, ImageClip, concatenate_audioclips, vfx)

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.environ.get("CCI_ARABIC_FONT",
                      "/usr/share/fonts/truetype/noto/NotoSansArabic-Bold.ttf")


def run(cmd, quiet=True):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        sys.stderr.write((r.stdout or "")[-1500:] + "\n" + (r.stderr or "")[-2500:] + "\n")
        sys.exit(f"step failed: {' '.join(cmd[:3])} ...")
    return r.stdout


def ar_text_clip(text, font_size, color="white", font_path=FONT):
    """Render one Arabic line with PIL/HarfBuzz, cropped to its real alpha bbox.

    MoviePy's TextClip under-reports the width of shaped Arabic and slices the
    left edge off every line, so we bypass it.
    """
    font = ImageFont.truetype(font_path, font_size, layout_engine=ImageFont.Layout.RAQM)
    kw = dict(direction="rtl", language="ar")
    bbox = font.getbbox(text, **kw)
    pad = font_size
    img = Image.new("RGBA", (int(bbox[2] - bbox[0] + 2 * pad),
                             int(bbox[3] - bbox[1] + 2 * pad)), (0, 0, 0, 0))
    ImageDraw.Draw(img).text((pad - bbox[0], pad - bbox[1]), text, font=font, fill=color, **kw)
    img = img.crop(img.split()[3].getbbox())
    return ImageClip(np.array(img))


def main():
    p = argparse.ArgumentParser(description="script -> vertical reel with synced Arabic captions")
    p.add_argument("--script", required=True, help="UTF-8 text file, one sentence per line")
    p.add_argument("--out", required=True)
    p.add_argument("--voice", default="ar-EG-SalmaNeural")
    p.add_argument("--title", default="", help="static title shown at the top")
    p.add_argument("--size", default="720x1280", help="WxH, e.g. 1080x1920")
    p.add_argument("--fps", type=int, default=30)
    p.add_argument("--words-per-card", type=int, default=2)
    p.add_argument("--whisperx", default="whisperx", help="whisperx executable")
    p.add_argument("--whisperx-python", default=None,
                   help="python of the whisperx venv (default: derived from --whisperx)")
    p.add_argument("--edge-tts", default="edge-tts")
    p.add_argument("--ffmpeg-normalize", default="ffmpeg-normalize")
    a = p.parse_args()

    W, H = (int(x) for x in a.size.lower().split("x"))
    work = tempfile.mkdtemp(prefix="cci-reel-")
    print(f"working in {work}")

    lines = [l.strip() for l in open(a.script, encoding="utf-8") if l.strip()]
    if not lines:
        sys.exit("script is empty")

    # 1. text -> speech
    parts = []
    for i, line in enumerate(lines):
        f = os.path.join(work, f"line{i}.mp3")
        run([a.edge_tts, "--voice", a.voice, "--text", line, "--write-media", f])
        parts.append(AudioFileClip(f))
    joined = concatenate_audioclips(parts)
    raw = os.path.join(work, "voice_raw.wav")
    joined.write_audiofile(raw, fps=48000, nbytes=2, codec="pcm_s16le", logger=None)

    # 2. loudness to -16 LUFS
    run([a.ffmpeg_normalize, raw, "-nt", "ebu", "-t", "-16",
         "-c:a", "pcm_s16le", "-f", "-o", os.path.join(work, "voice_norm.wav")])
    voice = os.path.join(work, "voice_norm.wav")

    # 3. pass 1 - accurate text
    tx = os.path.join(work, "tx")
    run([a.whisperx, voice, "--model", "small", "--language", "ar", "--no_align",
         "--compute_type", "int8", "--device", "cpu", "--vad_method", "silero",
         "--output_dir", tx, "--output_format", "json"])

    # 4. pass 2 - word timings
    #    Must run under the whisperx interpreter: the alignment pass imports
    #    whisperx, which only exists in that environment.
    wx_py = a.whisperx_python
    if not wx_py:
        cand = os.path.join(os.path.dirname(os.path.abspath(a.whisperx)), "python")
        wx_py = cand if os.path.exists(cand) else sys.executable
    aligned_path = os.path.join(work, "aligned.json")
    run([wx_py, os.path.join(HERE, "wx_align_pass2.py"),
         voice, os.path.join(tx, "voice_norm.json"), aligned_path])

    words = [w for s in json.load(open(aligned_path))["segments"]
             for w in s.get("words", []) if "start" in w and "end" in w]
    print(f"{len(words)} words timed")

    # 5. background + captions
    top, bot = np.array([10, 24, 46]), np.array([3, 8, 18])
    g = np.linspace(0, 1, H)[:, None, None]
    bg = np.repeat((top * (1 - g) + bot * g).astype(np.uint8), W, axis=1)

    audio = AudioFileClip(voice)
    dur = audio.duration
    clips = [ImageClip(bg).with_duration(dur)]

    if a.title:
        clips.append(ar_text_clip(a.title, max(32, H // 24), "#5fb3ff")
                     .with_position(("center", int(H * 0.07)))
                     .with_effects([vfx.FadeIn(0.5)]))

    n = a.words_per_card
    for i in range(0, len(words), n):
        grp = words[i:i + n]
        start = grp[0]["start"]
        end = words[i + n]["start"] if i + n < len(words) else grp[-1]["end"]
        text = " ".join(w["word"].strip() for w in grp)
        clips.append(ar_text_clip(text, max(32, H // 20))
                     .with_position(("center", int(H * 0.5)))
                     .with_start(start).with_duration(max(0.25, end - start)))

    comp = CompositeVideoClip(clips, size=(W, H)).with_duration(dur).with_audio(audio)
    comp.write_videofile(a.out, fps=a.fps, codec="libx264", audio_codec="aac",
                         preset="ultrafast", ffmpeg_params=["-pix_fmt", "yuv420p"],
                         logger=None)

    size = os.path.getsize(a.out)
    print(f"wrote {a.out}  {dur:.2f}s  {W}x{H}  {size/1024:.0f} KB")
    shutil.rmtree(work, ignore_errors=True)


if __name__ == "__main__":
    main()
