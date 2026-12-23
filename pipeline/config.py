"""Sources and constants. Change methodology here; the page reads these from viz_data.json."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
OUT = ROOT / "docs" / "data"

_ZHVI = "https://files.zillowstatic.com/research/public_csvs/zhvi/{geo}_zhvi_uc_{kind}_tier_0.33_0.67_sm_sa_month.csv"
_CENSUS = "https://www2.census.gov/geo/tiger/GENZ2024/shp/"

SALARY_YEAR = "2024–25"
SOURCES = {
    "city_house.csv": _ZHVI.format(geo="City", kind="sfr"),
    "city_condo.csv": _ZHVI.format(geo="City", kind="condo"),
    "county_house.csv": _ZHVI.format(geo="County", kind="sfr"),
    "county_condo.csv": _ZHVI.format(geo="County", kind="condo"),
    "pmms.csv": "https://www.freddiemac.com/pmms/docs/PMMS_history.csv",
    "j90.docx": "https://www.cde.ca.gov/ds/fd/cs/documents/j90summary2425.docx",
    "places.zip": _CENSUS + "cb_2024_06_place_500k.zip",
    "counties_20m.zip": _CENSUS + "cb_2024_us_county_20m.zip",
    "counties_500k.zip": _CENSUS + "cb_2024_us_county_500k.zip",
}

HOME_COUNTY = "San Mateo"
CITIES = [
    "Atherton", "Belmont", "Brisbane", "Burlingame", "Colma", "Daly City", "East Palo Alto",
    "Foster City", "Half Moon Bay", "Hillsborough", "Menlo Park", "Millbrae", "Pacifica",
    "Portola Valley", "Redwood City", "San Bruno", "San Carlos", "San Mateo",
    "South San Francisco", "Woodside",
]

# San Mateo County districts missing from the 2024–25 J-90, filled for the city figures only.
# "pay" is the lowest scheduled teacher salary at the start of 2024–25. "fte" is the
# certificated staff count in the district's most recent J-90.
_BSD = "https://4.files.edl.io/0480/08/05/25/134216-43250557-d80c-41bc-9b26-355356c9fcf7.pdf"
_J90_2324 = "https://www.cde.ca.gov/ds/fd/cs/documents/j90summary2324.docx"
FILLED = {
    # $60,921 in the 2023–24 J-90, plus the contract's 1.5% raise on July 1, 2024 (section 17.12).
    "Burlingame": {"pay": 61835, "fte": 163.47, "url": _BSD, "how": "2023–24 state filing plus the contract's 1.5% raise"},
    # Bottom of the range in a 2025–26 posting. Its top, $97,454, equals the 2023–24 J-90
    # maximum, so the schedule did not change in between. The J-90's $51,606 is uncredentialed pay.
    "Pacifica": {"pay": 55801, "fte": 137.94, "url": "https://www.edjoin.org/Home/JobPosting/2174588",
                 "how": "district job posting; schedule unchanged since 2023–24"},
    "Las Lomitas": {"pay": 79671, "fte": 90.0, "url": "https://drive.google.com/file/d/1OWyxE07DFrVcPVcMaag31NgwMtiQsOEb/view",
                    "how": "district salary schedule, July–December 2024"},
    # Lowest pay with a credential; interns start at $54,157.
    "Redwood City": {"pay": 62891, "fte": 372.68, "how": "district salary schedule",
                     "url": "https://rcsdk8.org/sites/main/files/file-attachments/24-25_certificated_salary_schedule_0.pdf"},
    # $75,157 in the 2023–24 J-90 plus the contract's 6% raise. The 2025–26 schedule
    # ($85,243) less that year's 7% raise gives the same figure.
    "Woodside": {"pay": 79666, "fte": 40.5, "url": _J90_2324, "how": "2023–24 state filing plus the contract's 6% raise"},
}

# Defaults a reader can change on the page. Down payment, tax and insurance match the
# housing-transportation-costs project.
ASSUMPTIONS = {
    "down": 0.20,          # share of price
    "share": 0.30,         # housing cost as a share of gross income (HUD's cost-burden line)
    "term_years": 30,
    "property_tax": 0.011,  # Prop 13 base 1% plus about 0.1% voter-approved levies
    "insurance": 2000,      # $/yr, a placeholder rather than a sourced premium
}
