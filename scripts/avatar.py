# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "pillow"]
# ///
"""Build the cursor-following avatar frames from the raw photos.

Usage: uv run scripts/avatar.py <photos_dir> <out_dir>

Every photo is aligned on the base of the neck (found with a simple skin/hair
mask against the white wall), so the head stays put when frames swap. Left-facing
frames are not exported: the page mirrors the right-facing ones.
"""

import os
import sys

import numpy as np
from PIL import Image, ImageOps

# frame name -> photo timestamp (IMG_20260902_<stamp>.jpg)
FRAMES = {
    "center": "175945",
    "smile": "180018",
    "up": "180006",
    "up-mild": "180008",
    "up-right": "180011",
    "right": "180013",
    "down-right": "180016",
    "down": "175950",
}

AW, AH = 384, 512  # analysis resolution
CROP_W, CROP_H = 2600, 3150  # crop size in full-res pixels
ABOVE_NECK = 2750  # how much of the crop sits above the neck anchor
OUT_SIZE = (520, 630)


def neck_anchor(im):
    """Return (x, y) of the neck base in full-res pixel coordinates."""
    a = np.asarray(im.resize((AW, AH))).astype(float) / 255
    mx, mn = a.max(2), a.min(2)
    mask = ((mx - mn) / (mx + 1e-6) > 0.18) | (mx < 0.45)
    rows = np.where(mask.sum(1) > 6)[0]
    bottom = rows.max()
    xs = np.where(mask[bottom - 15 : bottom + 1].any(0))[0]
    k = im.width / AW
    return xs.mean() * k, bottom * k


def main(src, out):
    os.makedirs(out, exist_ok=True)
    for name, stamp in FRAMES.items():
        path = os.path.join(src, f"IMG_20260902_{stamp}.jpg")
        im = ImageOps.exif_transpose(Image.open(path)).convert("RGB")
        cx, ny = neck_anchor(im)
        box = (
            int(cx - CROP_W / 2),
            int(ny - ABOVE_NECK),
            int(cx + CROP_W / 2),
            int(ny - ABOVE_NECK + CROP_H),
        )
        im.crop(box).resize(OUT_SIZE, Image.LANCZOS).save(
            os.path.join(out, f"{name}.webp"), quality=82
        )
        print(f"{name:11} <- {os.path.basename(path)}  crop={box}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
