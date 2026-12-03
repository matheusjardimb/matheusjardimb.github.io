# /// script
# requires-python = ">=3.10"
# dependencies = ["pillow", "playwright"]
# ///
"""Record the README demo GIF: a cursor circling the avatar, which follows it.

Usage: uv run scripts/avatar_gif.py [out.gif]   (default: .github/avatar.gif)

Serves site/ on a free local port, drives the real page in headless Chromium,
draws a fake cursor (headless screenshots have none) and stitches the
screenshots into a looping GIF. First run: `uvx playwright install chromium`.
"""

import functools
import http.server
import io
import math
import sys
import threading
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / ".github" / "avatar.gif"

VIEW = 560  # square viewport: under 900px, so the one-column (centered avatar) layout
FPS = 12
R = 175  # radius of the cursor's laps around the face
OUT_PX = 400  # the GIF is a square crop around the face, scaled to this size

# A plain arrow cursor that follows the real (invisible) mouse
CURSOR_JS = """
const c = document.createElement("div");
c.innerHTML = `<svg width="22" height="22" viewBox="0 0 24 24"><path
  d="M4 2l16 11-7 1.2L9 21z" fill="#1c1e1b" stroke="#fff" stroke-width="1.5"
  stroke-linejoin="round"/></svg>`;
Object.assign(c.style, {position: "fixed", left: "-50px", top: "-50px",
  zIndex: 99, pointerEvents: "none", transform: "translate(-4px, -2px)"});
document.body.append(c);
addEventListener("pointermove", (e) => {
  c.style.left = e.clientX + "px";
  c.style.top = e.clientY + "px";
});
"""
# Room above the face, so the cursor can go there; hide what is below the avatar
DEMO_CSS = ".side { padding-top: 110px; } .side > :not(#avatar) { visibility: hidden; }"


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def serve():
    handler = functools.partial(QuietHandler, directory=str(ROOT / "site"))
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server


def path(face_x, face_y):
    """Cursor positions: in from the side, two laps around the face, a rest on it."""
    r = R
    start = face_x + r + 30  # just inside the crop's right edge
    pts = [(start - 30 * t / 4, face_y) for t in range(5)]
    for i in range(int(FPS * 4.5)):  # two laps
        a = 2 * math.pi * 2 * i / (FPS * 4.5)
        pts.append((face_x + r * math.cos(a), face_y - r * math.sin(a)))
    to_face = [(face_x + r * (1 - t / 6), face_y) for t in range(7)]
    return pts + to_face + to_face[-1:] * int(FPS * 1.2)  # glide in, then smile


def main():
    server = serve()
    url = f"http://127.0.0.1:{server.server_port}/"
    frames = []
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": VIEW, "height": VIEW})
        page.goto(url)
        page.add_style_tag(content=DEMO_CSS)
        page.evaluate(CURSOR_JS)
        page.mouse.move(VIEW - 10, VIEW / 2)  # the first move loads every frame
        page.wait_for_load_state("networkidle")
        box = page.locator("#avatar").bounding_box()
        face_x, face_y = box["x"] + box["width"] * 0.5, box["y"] + box["height"] * 0.37
        half = R + 35
        clip = {"x": face_x - half, "y": face_y - half, "width": 2 * half, "height": 2 * half}
        for x, y in path(face_x, face_y):
            page.mouse.move(x, y)
            page.wait_for_timeout(1000 / FPS)
            shot = Image.open(io.BytesIO(page.screenshot(clip=clip)))
            frames.append(shot.convert("RGB").resize((OUT_PX, OUT_PX), Image.LANCZOS))
        browser.close()
    server.shutdown()

    # One shared palette for every frame: smaller file, no colour flicker
    palette = frames[len(frames) // 3].quantize(colors=128)
    gif = [f.quantize(palette=palette, dither=Image.Dither.NONE) for f in frames]
    OUT.parent.mkdir(parents=True, exist_ok=True)
    gif[0].save(
        OUT, save_all=True, append_images=gif[1:], duration=1000 // FPS, loop=0, optimize=True
    )
    print(f"{OUT.relative_to(ROOT)}: {len(gif)} frames, {OUT.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
