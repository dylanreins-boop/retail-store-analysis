"""Fetch 2020 Census tract boundaries + population for Clark County, NV.

Source: Census TIGERweb ArcGIS REST service (no API key needed).
Layer 6 of tigerWMS_Census2020 = Census Tracts, which carries the official
2020 Census population count (POP100) and land area (AREALAND, m²) on every
tract polygon — everything needed to compute population density.

Output: data/raw/census_tracts_clark.geojson (EPSG:4326)
"""

import json

import requests

from config import (
    COUNTY_FIPS,
    DATA_RAW,
    HTTP_HEADERS,
    STATE_FIPS,
    TIGERWEB_TRACTS_URL,
)

OUT_FILE = DATA_RAW / "census_tracts_clark.geojson"
PAGE_SIZE = 200


def fetch_page(offset: int) -> dict:
    params = {
        "where": f"STATE='{STATE_FIPS}' AND COUNTY='{COUNTY_FIPS}'",
        "outFields": "GEOID,BASENAME,NAME,POP100,AREALAND,AREAWATER,"
                     "INTPTLAT,INTPTLON",
        "returnGeometry": "true",
        "outSR": "4326",
        "geometryPrecision": "5",
        "f": "geojson",
        "resultOffset": str(offset),
        "resultRecordCount": str(PAGE_SIZE),
        "orderByFields": "GEOID",
    }
    r = requests.get(TIGERWEB_TRACTS_URL, params=params,
                     headers=HTTP_HEADERS, timeout=120)
    r.raise_for_status()
    return r.json()


def main() -> None:
    features = []
    offset = 0
    while True:
        page = fetch_page(offset)
        got = page.get("features", [])
        features.extend(got)
        print(f"  fetched {len(got)} tracts (total {len(features)})")
        if len(got) < PAGE_SIZE:
            break
        offset += PAGE_SIZE

    fc = {"type": "FeatureCollection", "features": features}
    OUT_FILE.write_text(json.dumps(fc))
    total_pop = sum(f["properties"].get("POP100") or 0 for f in features)
    print(f"Wrote {len(features)} tracts, total population {total_pop:,} "
          f"-> {OUT_FILE}")


if __name__ == "__main__":
    main()
