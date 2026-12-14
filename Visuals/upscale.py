#!/usr/bin/env python3
"""Upscale and restore images with Real-ESRGAN (BSD-3) and GFPGAN (Apache-2.0).

    python upscale.py esrgan small.png big.png
    python upscale.py gfpgan old_photo.jpg restored.png

Weights are looked up in $CCI_MODELS (default ~/.cci/models). Download them once:
    RealESRGAN_x4plus.pth  https://github.com/xinntao/Real-ESRGAN/releases/download/v0.1.0/RealESRGAN_x4plus.pth
    GFPGANv1.4.pth         https://github.com/TencentARC/GFPGAN/releases/download/v1.3.0/GFPGANv1.4.pth
"""
import argparse
import os
import sys

MODELS = os.environ.get("CCI_MODELS", os.path.expanduser("~/.cci/models"))


def main():
    p = argparse.ArgumentParser(description="Real-ESRGAN upscaling / GFPGAN face restoration")
    p.add_argument("mode", choices=["esrgan", "gfpgan"])
    p.add_argument("src")
    p.add_argument("out")
    p.add_argument("--models", default=MODELS, help=f"weights directory (default {MODELS})")
    a = p.parse_args()

    try:
        import cv2
    except ImportError:
        sys.exit("missing opencv. Run: pip install opencv-python-headless")

    img = cv2.imread(a.src, cv2.IMREAD_COLOR)
    if img is None:
        sys.exit(f"could not read {a.src}")
    print(f"input {a.src} {img.shape[1]}x{img.shape[0]}")

    if a.mode == "esrgan":
        from basicsr.archs.rrdbnet_arch import RRDBNet
        from realesrgan import RealESRGANer
        w = os.path.join(a.models, "RealESRGAN_x4plus.pth")
        if not os.path.exists(w):
            sys.exit(f"weights not found: {w}")
        model = RRDBNet(num_in_ch=3, num_out_ch=3, num_feat=64,
                        num_block=23, num_grow_ch=32, scale=4)
        up = RealESRGANer(scale=4, model_path=w, model=model,
                          tile=256, tile_pad=10, pre_pad=0, half=False, gpu_id=None)
        res, _ = up.enhance(img, outscale=4)

    else:
        from gfpgan import GFPGANer
        w = os.path.join(a.models, "GFPGANv1.4.pth")
        if not os.path.exists(w):
            sys.exit(f"weights not found: {w}")
        restorer = GFPGANer(model_path=w, upscale=2, arch="clean", channel_multiplier=2)
        _, _, res = restorer.enhance(img, has_aligned=False,
                                     only_center_face=False, paste_back=True)
        if res is None:
            sys.exit("NO FACE DETECTED — nothing to restore")

    cv2.imwrite(a.out, res)
    print(f"wrote {a.out}  {img.shape[1]}x{img.shape[0]} -> {res.shape[1]}x{res.shape[0]}")


if __name__ == "__main__":
    main()
