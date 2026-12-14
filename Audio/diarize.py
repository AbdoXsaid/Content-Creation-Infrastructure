#!/usr/bin/env python3
"""Speaker diarization (who spoke when) with sherpa-onnx — no Hugging Face token.

pyannote's diarization pipelines are gated behind a HF account and token.
sherpa-onnx runs pyannote's segmentation model exported to ONNX plus a speaker
embedding model, both downloaded from GitHub release assets, so nothing is gated.

    python diarize.py meeting.wav          # infers the speaker count
    python diarize.py meeting.wav 2        # or tell it

Models (download once into models/sherpa/):
    sherpa-onnx-pyannote-segmentation-3-0.tar.bz2
    https://github.com/k2-fsa/sherpa-onnx/releases/download/speaker-segmentation-models/sherpa-onnx-pyannote-segmentation-3-0.tar.bz2
    3dspeaker_speech_campplus_sv_zh_en_16k-common_advanced.onnx
    https://github.com/k2-fsa/sherpa-onnx/releases/download/speaker-recongition-models/3dspeaker_speech_campplus_sv_zh_en_16k-common_advanced.onnx
"""
import argparse
import os
import sys
import wave

import numpy as np
import sherpa_onnx

MODELS = os.environ.get("CCI_MODELS", os.path.expanduser("~/.cci/models"))
SEG = os.path.join(MODELS, "sherpa", "sherpa-onnx-pyannote-segmentation-3-0", "model.onnx")
EMB = os.path.join(MODELS, "sherpa", "campplus.onnx")


def main():
    p = argparse.ArgumentParser(description="Speaker diarization with sherpa-onnx")
    p.add_argument("wav", help="16 kHz mono wav")
    p.add_argument("speakers", nargs="?", type=int, default=-1,
                   help="number of speakers; omit to infer")
    p.add_argument("--threshold", type=float, default=0.5, help="clustering threshold")
    a = p.parse_args()

    for f in (SEG, EMB):
        if not os.path.exists(f):
            sys.exit(f"model not found: {f}\nSee the docstring for download URLs.")

    cfg = sherpa_onnx.OfflineSpeakerDiarizationConfig(
        segmentation=sherpa_onnx.OfflineSpeakerSegmentationModelConfig(
            pyannote=sherpa_onnx.OfflineSpeakerSegmentationPyannoteModelConfig(model=SEG)),
        embedding=sherpa_onnx.SpeakerEmbeddingExtractorConfig(model=EMB),
        clustering=sherpa_onnx.FastClusteringConfig(num_clusters=a.speakers,
                                                    threshold=a.threshold),
        min_duration_on=0.25, min_duration_off=0.35)

    w = wave.open(a.wav)
    if w.getframerate() != 16000:
        sys.exit(f"need 16 kHz audio, got {w.getframerate()}. "
                 f"Convert: ffmpeg -i in -ac 1 -ar 16000 out.wav")
    audio = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768

    result = sherpa_onnx.OfflineSpeakerDiarization(cfg).process(audio).sort_by_start_time()
    speakers = set()
    for seg in result:
        speakers.add(seg.speaker)
        print(f"  {seg.start:7.2f} - {seg.end:7.2f}   speaker {seg.speaker}")
    print(f"\n{len(speakers)} distinct speakers detected")


if __name__ == "__main__":
    main()
