"""Join prices, starting pay and the mortgage rate into docs/data/*.json.

Stops with an error if a source changes shape. It never fills in a missing value.
"""
import csv
import json
import xml.etree.ElementTree as ET
import zipfile
from datetime import datetime

from pipeline import shapefile
from pipeline.config import ASSUMPTIONS, CITIES, FILLED, HOME_COUNTY, OUT, RAW, ROOT, SALARY_YEAR

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


def zhvi(filename, key):
    """{key(row): latest value} for California rows, plus the month."""
    with open(RAW / filename, newline="", encoding="utf-8") as f:
        reader = csv.reader(f)
        head = next(reader)
        state = head.index("State")
        values = {}
        for r in reader:
            if r[state] == "CA" and r[-1]:
                values[key(dict(zip(head[:9], r)))] = round(float(r[-1]))
    return values, head[-1]


def mortgage_rate():
    with open(RAW / "pmms.csv", newline="") as f:
        last = [r for r in csv.DictReader(f) if r["pmms30"].strip()][-1]
    return float(last["pmms30"]) / 100, datetime.strptime(last["date"], "%m/%d/%Y").date().isoformat()


def number(s):
    s = s.split("(")[0].replace(",", "").strip()
    return None if s in ("", "N/A") else float(s)


def j90_rows():
    """Table I of CDE's J-90 summary: one row per school district or county office."""
    root = ET.fromstring(zipfile.ZipFile(RAW / "j90.docx").read("word/document.xml"))
    rows = []
    for table in root.iter(W + "tbl"):
        cells = [["".join(t.text or "" for t in c.iter(W + "t")).strip() for c in r.findall(W + "tc")]
                 for r in table.findall(W + "tr")]
        if cells[0][:4] == ["Co", "LEA", "Total Salary Schedule FTE", "Lowest Salary Offered"]:
            rows += [c for c in cells[1:] if c[0].isdigit()]
    if len(rows) < 900:
        raise SystemExit(f"J-90 table has only {len(rows)} rows; the document layout changed")
    return [{"co": int(r[0]), "name": r[1].replace("(4)", "").strip(), "fte": number(r[2]),
             "pay": number(r[3]), "basis": r[4], "students": number(r[10])} for r in rows]


def starting_pay(rows):
    """Average lowest scheduled salary, weighted by each district's certificated staff (FTE)."""
    districts = [r for r in rows if "County Office" not in r["name"]]
    if not any(r["pay"] for r in districts):   # Del Norte: the county office is the reporting LEA
        districts = [r for r in rows if r["pay"]] or districts
    reporting = [r for r in districts if r["pay"] and r["fte"]]
    fte = sum(r["fte"] for r in reporting)
    pay = round(sum(r["pay"] * r["fte"] for r in reporting) / fte) if fte else None
    return {"pay": pay, "reporting": len(reporting), "districts": len(districts)}, districts


def short(name):
    return name.removesuffix(" Elementary")


def local_districts(rows):
    """San Mateo County districts, with the ones missing from the J-90 filled from config."""
    out = {}
    for r in rows:
        d = {"name": short(r["name"]), "pay": r["pay"], "fte": r["fte"]}
        if d["name"] in FILLED:
            if r["pay"]:
                raise SystemExit(f"{d['name']} now reports to the state; remove it from FILLED")
            d |= FILLED[d["name"]]
        out[d["name"]] = d
    return out


def city_pay(served_by, districts):
    """Average starting pay, weighted by each district's staff times the share of its residents in the city."""
    total = weight = 0
    for name, share in served_by.items():
        d = districts[short(name)]
        w = d["fte"] * share["of_district"]
        total, weight = total + d["pay"] * w, weight + w
    return round(total / weight)


def feature(name, rings):
    # The page fills with the even-odd rule, so holes need no special handling.
    return {"name": name, "rings": rings}


def main():
    (city_house, month), (city_condo, m2) = (
        zhvi(f"city_{k}.csv", lambda r: (r["CountyName"], r["RegionName"])) for k in ("house", "condo"))
    (co_house, m3), (co_condo, m4) = (
        zhvi(f"county_{k}.csv", lambda r: r["RegionName"].removesuffix(" County")) for k in ("house", "condo"))
    if len({month, m2, m3, m4}) != 1:
        raise SystemExit("Zillow files end in different months")
    names = sorted(co_house)
    if len(names) != 58:
        raise SystemExit(f"expected 58 counties, got {len(names)}")

    rows = j90_rows()
    counties, local = [], {}
    for code, name in enumerate(names, 1):     # CDE county codes are alphabetical
        pay, districts = starting_pay([r for r in rows if r["co"] == code])
        counties.append({"name": name, "house": co_house[name], "condo": co_condo.get(name), **pay})
        if name == HOME_COUNTY:
            local = local_districts(districts)

    served = json.loads((ROOT / "data" / "city_districts.json").read_text())
    cities = []
    for c in CITIES:
        key = (f"{HOME_COUNTY} County", c)
        if key not in city_house:
            raise SystemExit(f"no Zillow house value for {c}")
        cities.append({"name": c, "house": city_house[key], "condo": city_condo.get(key),
                       "pay": city_pay(served[c], local), "districts": [short(d) for d in served[c]]})

    rate, week = mortgage_rate()
    data = {"meta": {"price_month": month, "rate_week": week, "salary_year": SALARY_YEAR,
                     "home_county": HOME_COUNTY},
            "assumptions": {**ASSUMPTIONS, "rate": rate},
            "cities": cities, "counties": counties, "districts": list(local.values())}

    places = {a["NAME"]: g for a, g in shapefile.read(RAW / "places.zip") if a["NAME"] in CITIES}
    if set(places) != set(CITIES):
        raise SystemExit(f"no boundary for {set(CITIES) - set(places)}")
    state = [feature(a["NAME"], g) for a, g in shapefile.read(RAW / "counties_20m.zip") if a["STATEFP"] == "06"]
    if {f["name"] for f in state} != set(names):
        raise SystemExit("county boundaries do not match Zillow's county names")
    outline = next(g for a, g in shapefile.read(RAW / "counties_500k.zip")
                   if a["STATEFP"] == "06" and a["NAME"] == HOME_COUNTY)
    geo = {"cities": [feature(c, places[c]) for c in CITIES], "outline": outline, "counties": state}

    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "viz_data.json").write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n")
    (OUT / "boundaries.json").write_text(json.dumps(geo, separators=(",", ":")) + "\n")
    print(f"{len(cities)} cities, {len(counties)} counties, prices {month}, rate {rate:.2%} ({week})")


if __name__ == "__main__":
    main()
