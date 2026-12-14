"""Two-pass captions: small model for accuracy, then alignment in a second process.

small + alignment together exceed 1.9 GB RAM and get OOM-killed, but each
pass fits on its own. Pass 1 = `whisperx --model small --no_align`.
This script is pass 2: load only the alignment model and align the saved text.
"""
import json
import sys
import whisperx

audio = sys.argv[1]
seg_json = sys.argv[2]
out = sys.argv[3]

data = json.load(open(seg_json))
segments = data["segments"]
print("input segments:", len(segments))

align_model, meta = whisperx.load_align_model(language_code="ar", device="cpu")
print("alignment model loaded:", meta.get("language"), meta.get("model_name"))

res = whisperx.align(segments, align_model, meta, audio, "cpu", return_char_alignments=False)
for s in res["segments"]:
    print(f"  {s['start']:.2f}-{s['end']:.2f}  {s['text'][:70]}")
    print(f"    words: {len(s.get('words', []))}")

json.dump({"segments": res["segments"], "language": "ar"}, open(out, "w"), ensure_ascii=False, indent=1)
print("WROTE", out)
