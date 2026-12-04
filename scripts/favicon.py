"""Build every favicon raster from the master SVG.

Usage: python3 scripts/favicon.py [site/assets/images/favicon.svg]   (needs cairosvg + Pillow)

The master SVG is a 512x512 viewBox with one <rect> (the tile) and one <path> (the "M",
Fraunces opsz 9 / wght 700 converted to outlines, so it renders without the web font).

Outputs (the set recommended by https://evilmartians.com/chronicles/how-to-favicon-in-2021-six-files-that-fit-most-needs):
  favicon.ico                      16/32/48, at the site root: legacy browsers and tools that request /favicon.ico blindly
  assets/images/apple-touch-icon.png  180x180, opaque and full-bleed (iOS adds its own rounded corners)
  assets/images/icon-192.png       manifest icon (Android home screen)
  assets/images/icon-512.png       manifest icon (splash screen, install prompts)
  assets/images/icon-maskable-512.png  manifest maskable icon: full-bleed, letter inside the 80% safe zone
"""

import io
import re
import sys
from pathlib import Path

import cairosvg
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
IMG = SITE / "assets/images"

src = Path(sys.argv[1] if len(sys.argv) > 1 else IMG / "favicon.svg").read_text()
tile = re.search(r'<rect[^>]*fill="([^"]+)"', src).group(1)
glyph_fill, glyph_d = re.search(r'<path fill="([^"]+)" d="([^"]+)"', src).groups()


def variant(radius: int, scale: float) -> str:
    """The master art with a given corner radius and the letter scaled about the centre."""
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512">'
        f'<rect width="512" height="512" rx="{radius}" fill="{tile}"/>'
        f'<g transform="translate(256 256) scale({scale}) translate(-256 -256)">'
        f'<path fill="{glyph_fill}" d="{glyph_d}"/></g></svg>'
    )


def render(svg: str, size: int) -> Image.Image:
    png = cairosvg.svg2png(bytestring=svg.encode(), output_width=size, output_height=size)
    return Image.open(io.BytesIO(png)).convert("RGBA")


def save(img: Image.Image, path: Path, **kw) -> None:
    img.save(path, optimize=True, **kw)
    print(f"  {path.relative_to(ROOT)}  {path.stat().st_size} B")


rounded = variant(radius=112, scale=1)
full_bleed = variant(radius=0, scale=0.9)
maskable = variant(radius=0, scale=0.72)  # letter fits inside the 80% safe circle

print("favicons:")
ico_sizes = [16, 32, 48]
ico_frames = [render(rounded, s) for s in ico_sizes]
ico_frames[-1].save(
    SITE / "favicon.ico", sizes=[(s, s) for s in ico_sizes], append_images=ico_frames[:-1]
)
print(f"  favicon.ico  {(SITE / 'favicon.ico').stat().st_size} B")
save(render(full_bleed, 180).convert("RGB"), IMG / "apple-touch-icon.png")
save(render(rounded, 192), IMG / "icon-192.png")
save(render(rounded, 512), IMG / "icon-512.png")
save(render(maskable, 512).convert("RGB"), IMG / "icon-maskable-512.png")
