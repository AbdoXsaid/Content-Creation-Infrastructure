#!/usr/bin/env python3
"""Remove the background from an image with rembg (MIT).

    python remove_bg.py photo.jpg
    python remove_bg.py photo.jpg --out result.png
    python remove_bg.py photo.jpg --model isnet-general-use

Writes a PNG with a transparent background.
"""
import argparse
import sys


def main():
    p = argparse.ArgumentParser(description="Remove image background with rembg")
    p.add_argument("src", help="input image")
    p.add_argument("--out", help="output PNG (default: <name>_cutout.png)")
    p.add_argument("--model", default="u2net",
                   help="u2net (fast) or isnet-general-use (better edges, slower)")
    a = p.parse_args()

    try:
        import numpy as np
        from PIL import Image
        from rembg import new_session, remove
    except ImportError as e:
        sys.exit(f"missing dependency: {e}. Run: pip install rembg pillow numpy")

    out = a.out or a.src.rsplit(".", 1)[0] + "_cutout.png"

    # Build the session explicitly: remove() forwards unknown kwargs to
    # new_session(), so passing model_name there collides with its own argument.
    session = new_session(a.model)
    img = Image.open(a.src)
    res = remove(img, session=session)
    if res.mode != "RGBA":
        res = res.convert("RGBA")
    res.save(out)

    alpha = np.array(res)[:, :, 3]
    cleared = (alpha < 10).mean() * 100
    print(f"wrote {out}  {res.size[0]}x{res.size[1]}  "
          f"background cleared: {cleared:.1f}% of the frame")


if __name__ == "__main__":
    main()
