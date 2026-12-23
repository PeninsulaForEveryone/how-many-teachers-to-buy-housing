"""Render docs/img.png, the 1200x630 link preview. Needs Pillow and Node (it uses docs/model.js)."""
import json
import math
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
S = 2  # supersampling
INK, INK2, BRAND, FAINT = "#111b17", "#4a6358", "#1d6b50", "#cfe0d8"
BINS = [(2, "#8ac2ab"), (3, "#62ad8f"), (4, "#3b9274"), (6, "#1f7559"), (10, "#125741"), (math.inf, "#052f22")]
FONTS = {"bold": ["/System/Library/Fonts/Supplemental/Arial Bold.ttf",
                  "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
                  "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"],
         "regular": ["/System/Library/Fonts/Supplemental/Arial.ttf",
                     "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
                     "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]}


def font(weight, size):
    return ImageFont.truetype(next(f for f in FONTS[weight] if Path(f).exists()), size * S)


def teachers():
    js = """import {afford} from './docs/model.js'; import {readFileSync} from 'node:fs';
    const D = JSON.parse(readFileSync('docs/data/viz_data.json')), H = D.counties.find(c => c.name === D.meta.home_county);
    const t = r => afford(r.house, r.pay, D.assumptions).teachers;
    console.log(JSON.stringify({county: t(H), cities: Object.fromEntries(D.cities.map(c => [c.name, t(c)]))}))"""
    return json.loads(subprocess.check_output(["node", "--input-type=module", "-e", js], cwd=ROOT))


def person(d, x, y, h, color):
    u = h / 40
    d.ellipse((x + 5 * u, y, x + 15 * u, y + 10 * u), fill=color)
    d.rounded_rectangle((x, y + 12 * u, x + 20 * u, y + 26 * u), 3 * u, fill=color)
    d.rectangle((x + 4 * u, y + 20 * u, x + 16 * u, y + 40 * u), fill=color)


def main():
    T, geo = teachers(), json.loads((ROOT / "docs/data/boundaries.json").read_text())
    img = Image.new("RGB", (1200 * S, 630 * S), "white")
    d = ImageDraw.Draw(img)

    pts = [p for f in geo["cities"] for r in f["rings"] for p in r]
    x0, x1 = min(p[0] for p in pts), max(p[0] for p in pts)
    y0, y1 = min(p[1] for p in pts), max(p[1] for p in pts)
    k = math.cos(math.radians((y0 + y1) / 2))
    s = min(480 * S / ((x1 - x0) * k), 550 * S / (y1 - y0))
    for f in geo["cities"]:
        color = next(c for m, c in BINS if T["cities"][f["name"]] < m)
        mask = Image.new("1", img.size)
        for ring in f["rings"]:     # XOR the rings so holes stay open
            layer = Image.new("1", img.size)
            xy = [(690 * S + (x - x0) * k * s, 40 * S + (y1 - y) * s) for x, y in ring]
            ImageDraw.Draw(layer).polygon(xy, fill=1)
            mask = Image.composite(Image.eval(layer.convert("L"), lambda v: 255 - v).convert("1"), layer, mask)
        img.paste(color, mask=mask)
        for ring in f["rings"]:
            d.line([(690 * S + (x - x0) * k * s, 40 * S + (y1 - y) * s) for x, y in ring], fill="white", width=2 * S)

    n = T["county"]
    d.text((60 * S, 70 * S), "PENINSULA FOR EVERYONE", font=font("bold", 20), fill=BRAND)
    d.multiline_text((58 * S, 118 * S), f"It takes {n:.1f} new\nteachers to buy\na house in San\nMateo County", font=font("bold", 66),
                     fill=INK, spacing=10 * S)
    h, step = 120 * S, 70 * S
    for i in range(math.ceil(n - 0.05)):
        x, y = 60 * S + i * step, 452 * S
        person(d, x, y, h, FAINT)
        full = Image.new("RGB", img.size, "white")
        person(ImageDraw.Draw(full), x, y, h, BRAND)
        box = (int(x), int(y), int(x + h / 2 * min(1, n - i)), int(y + h) + 1)
        img.paste(full.crop(box), box[:2])
    img.resize((1200, 630), Image.LANCZOS).save(ROOT / "docs/img.png", optimize=True)


if __name__ == "__main__":
    main()
