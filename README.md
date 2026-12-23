# How many teachers does it take to buy a home?

A static page showing how many newly hired public school teachers would have to pool their pay to buy a
typical house or condo in each of San Mateo County's 20 cities and towns, and how the county ranks against
the rest of California. A project of [Peninsula for Everyone](https://www.peninsulaforeveryone.org).

## Method

```
monthly cost = 30-year mortgage + property tax (1.1%) + insurance ($2,000/yr)
income       = monthly cost × 12 ÷ 30%
teachers     = income ÷ starting teacher pay
```

The formula lives in `docs/model.js`. Down payment (20%), the 30% share, and the mortgage rate can be changed
on the page; defaults are in `pipeline/config.py`.

| Input | Source |
|---|---|
| Home values | Zillow Home Value Index, middle tier, single-family and condo, by city and county. A typical value, not a median sale price. |
| Starting pay | California Department of Education Form J-90, 2024–25: each district's lowest scheduled salary, averaged by county and weighted by certificated staff. County offices of education are excluded, except in Del Norte, where the county office is the only one reporting. |
| Mortgage rate | Freddie Mac PMMS, 30-year fixed, latest week |
| Boundaries | Census cartographic boundary files, 2024 |

City pay averages the districts serving each city, weighted by district staff times the share of the district's
residents who live in the city (2020 census blocks; `pipeline/city_districts.py` writes `data/city_districts.json`).
Five districts missing from the 2024–25 J-90 (Burlingame, Pacifica, Las Lomitas, Redwood City, Woodside) are filled
from district documents and earlier filings; see `FILLED` in `pipeline/config.py`. They count toward city figures
only. The county ranking uses state filings alone, so every county is measured the same way.

Zillow has no condo value for Atherton, Colma, Hillsborough, Portola Valley and Woodside. Each has under 100
owner-occupied attached or multi-unit homes (Census ACS 2024 5-year, table B25032).

Limits: J-90 reporting is voluntary (18 of 23 San Mateo County districts reported), pay is older than prices,
some districts' lowest salary is for interns or uncredentialed teachers, and condo dues are left out.

## Run it

```sh
make data        # download sources (about 130 MB, cached in data/raw/) and build docs/data/*.json
make test
make card        # docs/img.png link preview; needs Pillow
make serve       # http://localhost:8000
```

`make data ARGS=--force` downloads everything again. Python 3.10+ and Node 20+, no packages for the data or the page.

## Publish

In the GitHub repository's **Settings > Pages**, serve the `docs/` folder on `main`. The links and preview image
assume the repository is `PeninsulaForEveryone/how-many-teachers-to-buy-housing`. A monthly workflow refreshes
prices and the mortgage rate.

Starting pay needs a yearly update by hand, including `FILLED`. For 2025–26 the state replaced Form J-90 with Form C-90, so expect to
adjust `j90_rows()` in `pipeline/build.py` along with the URL in `pipeline/config.py`.
