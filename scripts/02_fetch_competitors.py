"""Fetch competitor retail locations in the Las Vegas Valley from OpenStreetMap.

Source: Overpass API (no key needed). Competitors are defined in
config.COMPETITOR_TAGS — supermarkets, department stores, wholesale clubs
and variety (dollar) stores. Ways/relations are returned as their center
point so everything lands as a point layer.

Output: data/raw/competitors.geojson (EPSG:4326)
"""

import json
import time

import requests

from config import COMPETITOR_TAGS, DATA_RAW, HTTP_HEADERS, OVERPASS_URL, VALLEY_BBOX

OUT_FILE = DATA_RAW / "competitors.geojson"


def build_query() -> str:
    min_lon, min_lat, max_lon, max_lat = VALLEY_BBOX
    bbox = f"({min_lat},{min_lon},{max_lat},{max_lon})"
    clauses = "".join(
        f'nwr["{k}"="{v}"]{bbox};' for k, v in COMPETITOR_TAGS
    )
    return f"[out:json][timeout:120];({clauses});out center tags;"


def fetch(query: str, retries: int = 4) -> dict:
    for attempt in range(retries):
        r = requests.get(OVERPASS_URL, params={"data": query},
                         headers=HTTP_HEADERS, timeout=180)
        if r.status_code == 200:
            return r.json()
        wait = 2 ** (attempt + 1)
        print(f"  Overpass returned {r.status_code}, retrying in {wait}s")
        time.sleep(wait)
    r.raise_for_status()
    return {}


def to_geojson(elements: list) -> dict:
    features = []
    for el in elements:
        if el["type"] == "node":
            lon, lat = el["lon"], el["lat"]
        elif "center" in el:
            lon, lat = el["center"]["lon"], el["center"]["lat"]
        else:
            continue
        tags = el.get("tags", {})
        features.append({
            "type": "Feature",
            "geometry": {"type": "Point", "coordinates": [lon, lat]},
            "properties": {
                "osm_id": f"{el['type']}/{el['id']}",
                "name": tags.get("name", "(unnamed)"),
                "brand": tags.get("brand", ""),
                "shop": tags.get("shop", ""),
                "addr_street": tags.get("addr:street", ""),
                "addr_city": tags.get("addr:city", ""),
            },
        })
    return {"type": "FeatureCollection", "features": features}


def main() -> None:
    print("Querying Overpass for competitor stores...")
    data = fetch(build_query())
    fc = to_geojson(data.get("elements", []))
    OUT_FILE.write_text(json.dumps(fc))
    by_type: dict = {}
    for f in fc["features"]:
        by_type[f["properties"]["shop"]] = by_type.get(
            f["properties"]["shop"], 0) + 1
    print(f"Wrote {len(fc['features'])} competitors -> {OUT_FILE}")
    for shop, n in sorted(by_type.items(), key=lambda x: -x[1]):
        print(f"  {shop}: {n}")


if __name__ == "__main__":
    main()
