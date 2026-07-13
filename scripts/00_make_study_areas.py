"""Create the five submarket study-area polygons.

These are simplified, hand-defined boundaries (WGS84) approximating the
five Las Vegas Valley submarkets being compared. They are intentionally
coarse — good enough for area-weighted overlay statistics. Refine them in
QGIS against the official city-limit / master-plan layers if you need
legal boundaries.

Output: data/study_areas.geojson
"""

import json

from config import PROJECT_ROOT

OUT_FILE = PROJECT_ROOT / "data" / "study_areas.geojson"

# lon/lat rings (counter-clockwise, first point repeated at the end)
AREAS = {
    "Summerlin": {
        "ring": [
            (-115.365, 36.045), (-115.230, 36.045), (-115.230, 36.225),
            (-115.365, 36.225), (-115.365, 36.045),
        ],
        "note": "Master-planned community, west valley",
    },
    "Centennial Hills": {
        "ring": [
            (-115.340, 36.235), (-115.200, 36.235), (-115.200, 36.325),
            (-115.340, 36.325), (-115.340, 36.235),
        ],
        "note": "Northwest Las Vegas growth corridor",
    },
    "North Las Vegas": {
        "ring": [
            (-115.200, 36.185), (-115.050, 36.185), (-115.050, 36.300),
            (-115.200, 36.300), (-115.200, 36.185),
        ],
        "note": "Incorporated city, northeast valley",
    },
    "Henderson": {
        "ring": [
            (-115.120, 35.960), (-114.920, 35.960), (-114.920, 36.090),
            (-115.120, 36.090), (-115.120, 35.960),
        ],
        "note": "Green Valley / Anthem / Water Street",
    },
    "The Strip (Resort Corridor)": {
        "ring": [
            (-115.195, 36.075), (-115.135, 36.075), (-115.135, 36.150),
            (-115.195, 36.150), (-115.195, 36.075),
        ],
        "note": "Las Vegas Blvd resort corridor, baseline for cost comparison",
    },
}


def main() -> None:
    features = []
    for name, spec in AREAS.items():
        features.append({
            "type": "Feature",
            "geometry": {
                "type": "Polygon",
                "coordinates": [[list(pt) for pt in spec["ring"]]],
            },
            "properties": {"submarket": name, "note": spec["note"]},
        })
    OUT_FILE.write_text(json.dumps(
        {"type": "FeatureCollection", "features": features}))
    print(f"Wrote {len(features)} study areas -> {OUT_FILE}")


if __name__ == "__main__":
    main()
