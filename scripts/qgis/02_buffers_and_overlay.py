"""PyQGIS: buffering + overlay steps of the site-selection workflow.

Produces:
  - competitors reprojected to EPSG:26911
  - 1-mile competitor trade-area buffers (dissolved)
  - population density field on tracts
  - tracts clipped out of competitor buffers = "gap" areas
    (the overlay: where demand exists but no competitor is within 1 mile)

Run from the QGIS Python Console after 01_load_project.py.
"""

from pathlib import Path

import processing
from qgis.core import QgsProject, QgsVectorLayer

REPO = Path.home() / "retail-store-analysis"   # <-- adjust to your clone
OUT = REPO / "data" / "processed"
OUT.mkdir(parents=True, exist_ok=True)
MILE_M = 1609.34

project = QgsProject.instance()


def load(path, name):
    lyr = QgsVectorLayer(str(path), name, "ogr")
    assert lyr.isValid(), path
    return lyr


tracts = load(REPO / "data/raw/census_tracts_clark.geojson", "tracts")
comps = load(REPO / "data/raw/competitors.geojson", "competitors")

# 1) Reproject to meters
comps_utm = processing.run("native:reprojectlayer", {
    "INPUT": comps,
    "TARGET_CRS": "EPSG:26911",
    "OUTPUT": "memory:competitors_utm",
})["OUTPUT"]

tracts_utm = processing.run("native:reprojectlayer", {
    "INPUT": tracts,
    "TARGET_CRS": "EPSG:26911",
    "OUTPUT": "memory:tracts_utm",
})["OUTPUT"]

# 2) Population density (people/km²) via field calculator
tracts_dens = processing.run("native:fieldcalculator", {
    "INPUT": tracts_utm,
    "FIELD_NAME": "pop_den_km2",
    "FIELD_TYPE": 0,  # float
    "FORMULA": '"POP100" / ($area / 1000000)',
    "OUTPUT": str(OUT / "qgis_tracts_density.gpkg"),
})["OUTPUT"]

# 3) 1-mile competitor buffers, dissolved into a single service area
buffers = processing.run("native:buffer", {
    "INPUT": comps_utm,
    "DISTANCE": MILE_M,
    "SEGMENTS": 24,
    "DISSOLVE": True,
    "OUTPUT": str(OUT / "qgis_competitor_buffers_1mi.gpkg"),
})["OUTPUT"]

# 4) Overlay: demand areas NOT served by any competitor within 1 mile
gaps = processing.run("native:difference", {
    "INPUT": tracts_dens,
    "OVERLAY": buffers,
    "OUTPUT": str(OUT / "qgis_unserved_gaps.gpkg"),
})["OUTPUT"]

for p, title in [(tracts_dens, "Tracts + density"),
                 (buffers, "Competitor buffers (1 mi)"),
                 (gaps, "Unserved gap areas")]:
    project.addMapLayer(QgsVectorLayer(str(p), title, "ogr"))

print("Buffers + overlay complete. Green field: style 'Unserved gap areas'")
print("by pop_den_km2 to see where dense population has no nearby store.")
