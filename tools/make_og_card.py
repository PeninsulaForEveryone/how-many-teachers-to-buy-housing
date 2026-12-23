"""Render docs/img.png, the 1200x630 link preview. Needs Pillow."""
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
S = 2  # supersampling
W, H, SPLIT = 1200, 630, 690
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
    big = font(800, 62)
    d.multiline_text((54 * S, 122 * S), "Our city councils\nbanned the\ncheaper homes\nteachers need.", font=big, fill=WHITE, spacing=6 * S)
    d.multiline_text((54 * S, 462 * S), "Tell them to\nlift the ban.", font=font(800, 50), fill=MINT, spacing=6 * S)

    x0 = (SPLIT + 50) * S
    d.text((x0 - 4 * S, 36 * S), f"{houses_only}%", font=font(800, 92), fill=HOUSE)
    d.multiline_text((x0, 146 * S), "of residential land in San Mateo\nCounty cities allowed only\nhouses in 2020", font=font(700, 23), fill=INK, spacing=4 * S)
    size, step = 28 * S, 35 * S
    for i in range(100):
        x, y = x0 + i % 10 * step, 250 * S + i // 10 * step
        d.rounded_rectangle((x, y, x + size, y + size), 4 * S, fill=HOUSE if i < houses_only else OTHER)
    img.resize((W, H), Image.LANCZOS).save(ROOT / "docs/img.png", optimize=True)


if __name__ == "__main__":
    main()
