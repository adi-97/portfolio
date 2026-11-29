import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
SRC = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.home() / "Downloads"
OUT = ROOT / "assets" / "img" / "avatar"
CHECK = Path(tempfile.gettempdir()) / "avatar_check.png"
BOX = (130, 60, 860, 1024)
WATERMARK = (slice(860, 960), slice(860, 960))
WIDTH = 720
MOLE = {"rest": (130, 830), "blink": (130, 830), "up": (42, 678), "left": (42, 678), "right": (42, 678)}
MOLE_R = 3.2
FRAMES = {"rest": "rest", "wave_up": "up", "wave_left": "left", "wave_right": "right", "blink": "blink"}


def cutout(path):
    im = Image.open(path).convert("RGB")
    a = np.asarray(im).astype(int)
    band = (np.abs(a - 14).max(axis=2) <= 8).astype(np.uint8) * 255
    m = Image.fromarray(band, "L").copy()
    w, h = m.size
    border = [(x, 0) for x in range(0, w, 4)] + [(x, h - 1) for x in range(0, w, 4)] + \
             [(0, y) for y in range(0, h, 4)] + [(w - 1, y) for y in range(0, h, 4)]
    for seed in border:
        if m.getpixel(seed) == 255:
            ImageDraw.floodfill(m, seed, 128)
    bg = Image.fromarray((np.asarray(m) == 128).astype(np.uint8) * 255, "L")
    bg = bg.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.MinFilter(5))
    bg = np.asarray(bg).copy()
    bg[WATERMARK] = 255
    alpha = 255 - np.asarray(Image.fromarray(bg, "L").filter(ImageFilter.GaussianBlur(1.2)))
    rgba = im.copy()
    rgba.putalpha(Image.fromarray(alpha.astype(np.uint8), "L"))
    return rgba.crop(BOX)


def mole(im, key):
    x, y = MOLE[key]
    r = MOLE_R
    k = 4
    dot = Image.new("L", (im.width * k, im.height * k), 0)
    ImageDraw.Draw(dot).ellipse(((x - r) * k, (y - r * 0.85) * k, (x + r) * k, (y + r * 0.85) * k), fill=215)
    dot = dot.resize(im.size, Image.LANCZOS).filter(ImageFilter.GaussianBlur(0.6))
    ink = Image.new("RGBA", im.size, (62, 34, 22, 0))
    ink.putalpha(dot)
    out = im.copy()
    out.alpha_composite(ink)
    out.putalpha(im.getchannel("A"))
    return out


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    previews, total = [], 0
    for src, key in FRAMES.items():
        im = cutout(SRC / f"{src}.png")
        im = im.resize((WIDTH, round(im.height * WIDTH / im.width)), Image.LANCZOS)
        im = im.filter(ImageFilter.UnsharpMask(radius=1.2, percent=60, threshold=2))
        im = mole(im, key)
        dst = OUT / f"{key}.webp"
        im.save(dst, "WEBP", quality=86, alpha_quality=90, method=6)
        total += dst.stat().st_size
        print(f"{key:6} {im.size} {dst.stat().st_size // 1024}KB")
        over = Image.new("RGBA", im.size, (230, 120, 30, 255))
        over.alpha_composite(im)
        previews.append(over.convert("RGB").resize((WIDTH // 2, im.height // 2)))
    sheet = Image.new("RGB", (previews[0].width * len(previews), previews[0].height))
    for i, p in enumerate(previews):
        sheet.paste(p, (i * p.width, 0))
    sheet.save(CHECK)
    print(f"total {total // 1024}KB -> {OUT}, preview {CHECK}")


if __name__ == "__main__":
    main()
