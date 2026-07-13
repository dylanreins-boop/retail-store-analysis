"""PyQGIS: load all project layers into QGIS with basic styling.

Run from the QGIS Python Console (Plugins > Python Console > Show Editor,
open this file, Run). Assumes the repo is your working directory; adjust
REPO if not.
"""

from pathlib import Path

from qgis.core import (
    QgsProject,
    QgsRasterLayer,
    QgsVectorLayer,
)

REPO = Path.home() / "retail-store-analysis"   # <-- adjust to your clone
project = QgsProject.instance()

# OpenStreetMap basemap
osm = QgsRasterLayer(
    "type=xyz&url=https://tile.openstreetmap.org/{z}/{x}/{y}.png"
    "&zmax=19&zmin=0",
    "OpenStreetMap", "wms")
project.addMapLayer(osm)

LAYERS = [
    ("data/raw/census_tracts_clark.geojson", "Census Tracts (2020 pop)"),
    ("data/raw/competitors.geojson", "Competitors (OSM)"),
    ("data/raw/traffic_aadt.geojson", "Traffic Stations (NDOT AADT)"),
    ("data/study_areas.geojson", "Submarket Study Areas"),
]

for rel, title in LAYERS:
    lyr = QgsVectorLayer(str(REPO / rel), title, "ogr")
    if not lyr.isValid():
        print(f"FAILED to load {rel}")
        continue
    project.addMapLayer(lyr)
    print(f"loaded {title}: {lyr.featureCount()} features")

# Project CRS: NAD83 / UTM 11N — all buffer distances are then in meters.
from qgis.core import QgsCoordinateReferenceSystem
project.setCrs(QgsCoordinateReferenceSystem("EPSG:26911"))
print("Project CRS set to EPSG:26911 (meters)")
