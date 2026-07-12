"""Fetch NDOT traffic count stations (AADT) for the Las Vegas Valley.

Source: NDOT TRINA ArcGIS FeatureServer, layer 1 (TRINA_STATIONS).
Each station carries Annual Average Daily Traffic by year (AADT_2007..).
The newest non-null year per station is written out as `aadt` together
with the year it came from, so the analysis always uses the freshest count.

Output: data/raw/traffic_aadt.geojson (EPSG:4326)
"""

import json

import requests

from config import (
    AADT_YEARS_PREFERENCE,
    DATA_RAW,
    HTTP_HEADERS,
    NDOT_TRINA_STATIONS_URL,
    VALLEY_BBOX,
)

OUT_FILE = DATA_RAW / "traffic_aadt.geojson"
PAGE_SIZE = 1000


def fetch_page(offset: int) -> dict:
    min_lon, min_lat, max_lon, max_lat = VALLEY_BBOX
    aadt_fields = ",".join(f"AADT_{y}" for y in AADT_YEARS_PREFERENCE)
    params = {
        "where": "1=1",
        "geometry": f"{min_lon},{min_lat},{max_lon},{max_lat}",
        "geometryType": "esriGeometryEnvelope",
        "inSR": "4326",
        "spatialRel": "esriSpatialRelIntersects",
        "outFields": f"OBJECTID,Name,LOCATION_D,STREET_FRO,STREET_TO,"
                     f"ROUTE_NAME,StationType,{aadt_fields}",
        "returnGeometry": "true",
        "outSR": "4326",
        "f": "geojson",
        "resultOffset": str(offset),
        "resultRecordCount": str(PAGE_SIZE),
        "orderByFields": "OBJECTID",
    }
    r = requests.get(NDOT_TRINA_STATIONS_URL, params=params,
                     headers=HTTP_HEADERS, timeout=120)
    r.raise_for_status()
    return r.json()


def latest_aadt(props: dict):
    for year in AADT_YEARS_PREFERENCE:
        val = props.get(f"AADT_{year}")
        if val is not None and val > 0:
            return val, year
    return None, None


def main() -> None:
    features = []
    offset = 0
    while True:
        page = fetch_page(offset)
        got = page.get("features", [])
        features.extend(got)
        print(f"  fetched {len(got)} stations (total {len(features)})")
        if len(got) < PAGE_SIZE:
            break
        offset += PAGE_SIZE

    out = []
    for f in features:
        aadt, year = latest_aadt(f["properties"])
        if aadt is None:
            continue
        p = f["properties"]
        out.append({
            "type": "Feature",
            "geometry": f["geometry"],
            "properties": {
                "station": p.get("Name"),
                "location": p.get("LOCATION_D"),
                "route": p.get("ROUTE_NAME"),
                "from_st": p.get("STREET_FRO"),
                "to_st": p.get("STREET_TO"),
                "aadt": aadt,
                "aadt_year": year,
            },
        })

    fc = {"type": "FeatureCollection", "features": out}
    OUT_FILE.write_text(json.dumps(fc))
    vals = [f["properties"]["aadt"] for f in out]
    print(f"Wrote {len(out)} stations with AADT -> {OUT_FILE}")
    if vals:
        print(f"  AADT min {min(vals):,.0f} / max {max(vals):,.0f}")


if __name__ == "__main__":
    main()
