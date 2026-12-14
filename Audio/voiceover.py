#!/usr/bin/env python3
"""Turn text into spoken audio with edge-tts.

Free, open source (LGPL-3.0), no API key. Egyptian Arabic voices included.

    python voiceover.py --text "أهلاً بيك" --out voice.mp3
    python voiceover.py --file script.txt --out voice.mp3 --voice ar-EG-ShakirNeural
    python voiceover.py --list-voices
"""
import argparse
import asyncio
import subprocess
import sys

try:
    import edge_tts
except ImportError:
    sys.exit("edge-tts is not installed. Run: pip install edge-tts")

EGYPTIAN = {"female": "ar-EG-SalmaNeural", "male": "ar-EG-ShakirNeural"}


def list_voices(pattern="ar"):
    voices = asyncio.run(edge_tts.list_voices())
    for v in voices:
        if pattern.lower() in v["ShortName"].lower():
            print(f'{v["ShortName"]:28s} {v["Gender"]:8s} {v["Locale"]}')


async def speak(text, out, voice, rate, volume):
    comm = edge_tts.Communicate(text, voice, rate=rate, volume=volume)
    await comm.save(out)


def main():
    p = argparse.ArgumentParser(description="Text to speech with edge-tts")
    src = p.add_mutually_exclusive_group(required=False)
    src.add_argument("--text", help="text to speak")
    src.add_argument("--file", help="read text from a file")
    p.add_argument("--out", default="voice.mp3", help="output file (default voice.mp3)")
    p.add_argument("--voice", default=EGYPTIAN["female"],
                   help=f"voice name, e.g. {EGYPTIAN['female']} or {EGYPTIAN['male']}")
    p.add_argument("--rate", default="+0%", help="speed, e.g. +10%% or -5%%")
    p.add_argument("--volume", default="+0%", help="volume, e.g. +10%%")
    p.add_argument("--list-voices", action="store_true", help="list Arabic voices and exit")
    a = p.parse_args()

    if a.list_voices:
        list_voices()
        return
    if not a.text and not a.file:
        p.error("give --text or --file (or --list-voices)")

    text = a.text if a.text else open(a.file, encoding="utf-8").read().strip()
    if not text:
        sys.exit("text is empty")

    asyncio.run(speak(text, a.out, a.voice, a.rate, a.volume))

    # report what we actually produced
    try:
        d = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                            "-of", "csv=p=0", a.out],
                           capture_output=True, text=True).stdout.strip()
        print(f"wrote {a.out}  ({float(d):.2f}s, voice={a.voice})")
    except Exception:
        print(f"wrote {a.out} (voice={a.voice})")


if __name__ == "__main__":
    main()
