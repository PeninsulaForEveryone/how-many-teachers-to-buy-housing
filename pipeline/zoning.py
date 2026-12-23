"""Measure how much of each city's residential land allowed only single-family homes in 2020.

Run by hand: the source is a one-time survey. Writes docs/data/zoning.json.
Source: Othering & Belonging Institute, https://github.com/OtheringBelonging/BayAreaZoning
"""
import json
import math
from concurrent.futures import ThreadPoolExecutor

from pipeline import shapefile
from pipeline.config import CITIES, OUT, RAW
from pipeline.fetch import fetch

URL = "https://raw.githubusercontent.com/OtheringBelonging/BayAreaZoning/HEAD/data/shapefile/{}_zoning.zip"
FILES = {"Foster City": "Foster", "Redwood City": "Redwood"}  # the rest are the city name without spaces
SINGLE, MULTI = "1", "2"    # 0 or blank is non-residential; 3 is water or outside the city


def area(rings):
    """Planar area net of holes, which wind the opposite way."""
    total = 0.0
    for r in rings:
        x0, y0 = r[0]
        total += sum((ax - x0) * (by - y0) - (bx - x0) * (ay - y0) for (ax, ay), (bx, by) in zip(r, r[1:]))
    return abs(total) / 2


def to_km2(prj, rings):
    """Multiplier from the file's square units to square kilometers."""
    if prj.startswith("GEOGCS"):    # degrees
        return 111.32 ** 2 * math.cos(math.radians(rings[0][0][1]))
    return 0.3048 ** 2 / 1e6 if "foot" in prj.lower() else 1e-6


def measure(city):
    name = f"zoning_{city.replace(' ', '')}.zip"
    fetch(name, URL.format(FILES.get(city, city.replace(" ", ""))), False)
    prj = shapefile.projection(RAW / name)
    km2 = {SINGLE: 0.0, MULTI: 0.0}
    for row, rings in shapefile.read(RAW / name, digits=None):
        zone = next(v for k, v in row.items() if k.lower() == "zoning").split(".")[0]
        if zone in km2 and rings:
            km2[zone] += area(rings) * to_km2(prj, rings)
    return km2[SINGLE], km2[MULTI]


if __name__ == "__main__":
    RAW.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(4) as pool:
        km2 = dict(zip(CITIES, pool.map(measure, CITIES)))
    single, multi = (sum(v[i] for v in km2.values()) for i in (0, 1))
    (OUT / "zoning.json").write_text(json.dumps({
        "source": "Othering & Belonging Institute, San Francisco Bay Area Residential Zoning Data (2020)",
        "url": "https://belonging.berkeley.edu/single-family-zoning-san-francisco-bay-area",
        "measure": "share of residentially zoned land where only single-family homes were allowed",
        "all_cities": round(single / (single + multi), 3),
        "single_family_share": {c: round(s / (s + m), 3) for c, (s, m) in km2.items()},
        "km2": {c: {"single_family_only": round(s, 2), "multifamily": round(m, 2)} for c, (s, m) in km2.items()},
    }, indent=1) + "\n")
    print(f"{single / (single + multi):.1%} of residential land in {len(km2)} cities allowed only single-family homes")
