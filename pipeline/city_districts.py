"""Work out which school districts serve each city, from 2020 census block populations.

Writes data/city_districts.json (committed). Rerun only if the cities or districts change:
    python3 -m pipeline.city_districts        # downloads about 80 MB

{city: {district: {"of_city": share of the city's residents who live in the district,
                   "of_district": share of the district's residents who live in the city}}}
"""
import io
import json
import zipfile
from collections import defaultdict

from pipeline.config import CITIES, RAW, ROOT
from pipeline.fetch import fetch

URL = ("https://www2.census.gov/programs-surveys/decennial/2020/data/"
       "01-Redistricting_File--PL_94-171/California/ca2020.pl.zip")
MIN_SHARE = 0.01    # skip districts that reach under 1% of a city's residents

# Field positions in the PL 94-171 geographic header
LEVEL, GEOCODE, PLACE, NAME, POP = 2, 9, 29, 86, 90
DISTRICT = {"950": 80, "960": 81, "970": 82}    # elementary, high school, unified


def main():
    RAW.mkdir(parents=True, exist_ok=True)
    print(fetch("pl.zip", URL, False))
    names, pop, both = {}, {}, defaultdict(int)
    with zipfile.ZipFile(RAW / "pl.zip") as z:
        for line in io.TextIOWrapper(z.open("cageo2020.pl"), "latin-1"):
            f = line.split("|")
            level = f[LEVEL]
            if f[NAME] == "California":     # placeholder codes for "no district here"
                continue
            if level == "160":
                names["place", f[PLACE]] = f[NAME]
                pop["place", f[PLACE]] = int(f[POP])
            elif level in DISTRICT:
                code = f[DISTRICT[level]]
                names[level, code] = f[NAME].removesuffix(" School District")
                pop[level, code] = int(f[POP])
            elif level == "750" and f[GEOCODE].startswith("06081"):
                for lv, i in DISTRICT.items():
                    both[f[PLACE], lv, f[i]] += int(f[POP])

    out = {c: {} for c in CITIES}
    for (place, level, code), n in sorted(both.items()):
        city, total = names.get(("place", place)), pop.get(("place", place))
        if city in out and (level, code) in names and n / total >= MIN_SHARE:
            out[city][names[level, code]] = {"of_city": round(n / total, 4),
                                             "of_district": round(n / pop[level, code], 4)}
    (ROOT / "data" / "city_districts.json").write_text(json.dumps(out, indent=1) + "\n")
    for c, ds in out.items():
        print(f"{c}: " + ", ".join(f"{d} {v['of_city']:.0%}" for d, v in ds.items()))


if __name__ == "__main__":
    main()
