"""Render docs/img.png, the 1200x630 link preview. Needs Pillow."""
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
S = 2  # supersampling
W, H, SPLIT = 1200, 630, 670
DARK, WHITE, MINT = "#144d3a", "#ffffff", "#a9dcc6"
INK, HOUSE, OTHER = "#111b17", "#b4532a", "#2b8a68"    # house color as on the page


def font(weight, size):
    f = ImageFont.truetype(str(ROOT / "tools/fonts/PlusJakartaSans.ttf"), size * S)
    f.set_variation_by_axes([weight])
    return f


def main():
    houses_only = round(json.loads((ROOT / "docs/data/zoning.json").read_text())["all_cities"] * 100)
    img = Image.new("RGB", (W * S, H * S), WHITE)
    d = ImageDraw.Draw(img)

    d.rectangle((0, 0, SPLIT * S, H * S), fill=DARK)
    d.text((56 * S, 54 * S), "Peninsula for Everyone", font=font(700, 24), fill=MINT)
    d.multiline_text((52 * S, 170 * S), "Our cities\nbanned\ncheaper\nhomes.", font=font(800, 98), fill=WHITE, spacing=2 * S)

    x0 = (SPLIT + 60) * S
    d.text((x0 - 4 * S, 40 * S), f"{houses_only}%", font=font(800, 104), fill=HOUSE)
    d.text((x0, 170 * S), "houses-only land, 2020", font=font(700, 32), fill=INK)
    size, step = 32 * S, 39 * S
    for i in range(100):
        x, y = x0 + i % 10 * step, 226 * S + i // 10 * step
        d.rounded_rectangle((x, y, x + size, y + size), 5 * S, fill=HOUSE if i < houses_only else OTHER)
    img.resize((W, H), Image.LANCZOS).save(ROOT / "docs/img.png", optimize=True)


if __name__ == "__main__":
    main()
