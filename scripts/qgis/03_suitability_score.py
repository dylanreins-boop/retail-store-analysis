"""PyQGIS: weighted suitability score on a hex grid (the full model).

Mirrors scripts/04_suitability_analysis.py inside QGIS:
  Create grid -> centroid buffers -> area-weighted population overlay ->
  distance to nearest competitor -> traffic join -> weighted score.

Run from the QGIS Python Console after 01_load_project.py.
Takes a few minutes on the ~3,000-hex grid.
"""

from pathlib import Path

import processing
from qgis.core import QgsProject, QgsVectorLayer

REPO = Path.home() / "retail-store-analysis"   # <-- adjust to your clone
OUT = REPO / "data" / "processed"

HEX_SIZE = 1000       # m
DEMAND_RADIUS = 3000  # m
TRAFFIC_RADIUS = 1500 # m
COMP_SAT = 8000       # m
W_POP, W_COMP, W_TRAF = 0.40, 0.30, 0.30

project = QgsProject.instance()


def load(path, name):
    lyr = QgsVectorLayer(str(path), name, "ogr")
    assert lyr.isValid(), path
    return lyr


def reproject(lyr, name):
    return processing.run("native:reprojectlayer", {
        "INPUT": lyr, "TARGET_CRS": "EPSG:26911",
        "OUTPUT": f"memory:{name}"})["OUTPUT"]


tracts = reproject(load(REPO / "data/raw/census_tracts_clark.geojson", "t"),
                   "tracts_utm")
comps = reproject(load(REPO / "data/raw/competitors.geojson", "c"),
                  "comps_utm")
traffic = reproject(load(REPO / "data/raw/traffic_aadt.geojson", "a"),
                    "traffic_utm")

# 1) Hex grid over the extent of the tracts layer
grid = processing.run("native:creategrid", {
    "TYPE": 4,  # hexagon
    "EXTENT": tracts.extent(),
    "HSPACING": HEX_SIZE, "VSPACING": HEX_SIZE,
    "CRS": "EPSG:26911",
    "OUTPUT": "memory:hexgrid"})["OUTPUT"]

centroids = processing.run("native:centroids", {
    "INPUT": grid, "OUTPUT": "memory:hex_centroids"})["OUTPUT"]

# 2) Demand: population within DEMAND_RADIUS of each hex center,
#    apportioned by area of overlap with tracts
demand_buf = processing.run("native:buffer", {
    "INPUT": centroids, "DISTANCE": DEMAND_RADIUS, "SEGMENTS": 12,
    "DISSOLVE": False, "OUTPUT": "memory:demand_buffers"})["OUTPUT"]

tracts_area = processing.run("native:fieldcalculator", {
    "INPUT": tracts, "FIELD_NAME": "tract_a", "FIELD_TYPE": 0,
    "FORMULA": "$area", "OUTPUT": "memory:tracts_a"})["OUTPUT"]

inter = processing.run("native:intersection", {
    "INPUT": demand_buf, "OVERLAY": tracts_area,
    "OUTPUT": "memory:inter"})["OUTPUT"]

inter_pop = processing.run("native:fieldcalculator", {
    "INPUT": inter, "FIELD_NAME": "pop_share", "FIELD_TYPE": 0,
    "FORMULA": '"POP100" * $area / "tract_a"',
    "OUTPUT": "memory:inter_pop"})["OUTPUT"]

pop_stats = processing.run("qgis:statisticsbycategories", {
    "INPUT": inter_pop, "VALUES_FIELD_NAME": "pop_share",
    "CATEGORIES_FIELD_NAME": ["id"],
    "OUTPUT": "memory:pop_stats"})["OUTPUT"]

hexes = processing.run("native:joinattributestable", {
    "INPUT": grid, "FIELD": "id",
    "INPUT_2": pop_stats, "FIELD_2": "id",
    "FIELDS_TO_COPY": ["sum"], "PREFIX": "pop_",
    "OUTPUT": "memory:hex_pop"})["OUTPUT"]

# 3) Competition: distance from hex centroid to nearest competitor
near = processing.run("native:joinbynearest", {
    "INPUT": centroids, "INPUT_2": comps,
    "FIELDS_TO_COPY": [], "PREFIX": "near_",
    "NEIGHBORS": 1, "MAX_DISTANCE": None,
    "OUTPUT": "memory:near"})["OUTPUT"]

hexes = processing.run("native:joinattributestable", {
    "INPUT": hexes, "FIELD": "id",
    "INPUT_2": near, "FIELD_2": "id",
    "FIELDS_TO_COPY": ["distance"], "PREFIX": "comp_",
    "OUTPUT": "memory:hex_pop_comp"})["OUTPUT"]

# 4) Traffic: max AADT within TRAFFIC_RADIUS of the hex center
traf_buf = processing.run("native:buffer", {
    "INPUT": centroids, "DISTANCE": TRAFFIC_RADIUS, "SEGMENTS": 12,
    "DISSOLVE": False, "OUTPUT": "memory:traffic_buffers"})["OUTPUT"]

traf_join = processing.run("native:joinbylocationsummary", {
    "INPUT": traf_buf, "JOIN": traffic, "PREDICATE": [0],  # intersects
    "JOIN_FIELDS": ["aadt"], "SUMMARIES": [3],  # max
    "DISCARD_NONMATCHING": False,
    "OUTPUT": "memory:traf_join"})["OUTPUT"]

hexes = processing.run("native:joinattributestable", {
    "INPUT": hexes, "FIELD": "id",
    "INPUT_2": traf_join, "FIELD_2": "id",
    "FIELDS_TO_COPY": ["aadt_max"], "PREFIX": "",
    "OUTPUT": "memory:hex_all"})["OUTPUT"]

# 5) Weighted score. Normalization bounds come from the layer's own
#    min/max — same idea as the pandas min-max scaling.
score_formula = (
    f'({W_POP} * ("pop_sum" / maximum("pop_sum"))) + '
    f'({W_COMP} * min("comp_distance" / {COMP_SAT}, 1)) + '
    f'({W_TRAF} * (ln(1 + coalesce("aadt_max", 0)) / '
    f'maximum(ln(1 + coalesce("aadt_max", 0)))))'
)

scored = processing.run("native:fieldcalculator", {
    "INPUT": hexes, "FIELD_NAME": "suitability", "FIELD_TYPE": 0,
    "FORMULA": score_formula,
    "OUTPUT": "memory:scored"})["OUTPUT"]

# keep only hexes with real demand (drops open desert)
final = processing.run("native:extractbyexpression", {
    "INPUT": scored, "EXPRESSION": '"pop_sum" >= 500',
    "OUTPUT": str(OUT / "qgis_suitability_hexgrid.gpkg")})["OUTPUT"]

lyr = QgsVectorLayer(str(final), "Suitability (QGIS)", "ogr")
project.addMapLayer(lyr)
print(f"Done: {lyr.featureCount()} scored hexes.")
print("Style with a Graduated renderer on 'suitability', RdYlGn ramp.")
