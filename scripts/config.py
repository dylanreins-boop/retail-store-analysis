"""Shared configuration for the Las Vegas retail site-selection analysis.

All scripts read from here so the study area, data paths, and scoring
weights live in one place.
"""

from pathlib import Path

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_RAW = PROJECT_ROOT / "data" / "raw"
DATA_PROCESSED = PROJECT_ROOT / "data" / "processed"
OUTPUTS = PROJECT_ROOT / "outputs"
MAPS = OUTPUTS / "maps"

for _d in (DATA_RAW, DATA_PROCESSED, OUTPUTS, MAPS):
    _d.mkdir(parents=True, exist_ok=True)

# ---------------------------------------------------------------------------
# Study area: the urbanized Las Vegas Valley (Clark County, NV)
# Bounding box in WGS84: (min_lon, min_lat, max_lon, max_lat)
# Covers Summerlin west to Henderson east, Enterprise south to
# Centennial Hills north.
# ---------------------------------------------------------------------------
VALLEY_BBOX = (-115.42, 35.93, -114.88, 36.36)

STATE_FIPS = "32"   # Nevada
COUNTY_FIPS = "003"  # Clark County

# Projected CRS for distance/area math (meters). UTM zone 11N, NAD83 —
# the same CRS NDOT publishes in, and the one to use in QGIS.
CRS_ANALYSIS = "EPSG:26911"
CRS_WGS84 = "EPSG:4326"

# ---------------------------------------------------------------------------
# Data source endpoints (all free, no API key required)
# ---------------------------------------------------------------------------
TIGERWEB_TRACTS_URL = (
    "https://tigerweb.geo.census.gov/arcgis/rest/services/TIGERweb/"
    "tigerWMS_Census2020/MapServer/6/query"
)
OVERPASS_URL = "https://overpass-api.de/api/interpreter"
NDOT_TRINA_STATIONS_URL = (
    "https://gis.dot.nv.gov/arcgis/rest/services/Applications/TRINA/"
    "FeatureServer/1/query"
)

HTTP_HEADERS = {
    "User-Agent": "vegas-retail-site-analysis/1.0 (QGIS portfolio project)"
}

# ---------------------------------------------------------------------------
# Competitor definition (OpenStreetMap tags)
# The analysis targets a general-merchandise / grocery retail store, so
# competitors are supermarkets, big-box and department stores.
# ---------------------------------------------------------------------------
COMPETITOR_TAGS = [
    ('shop', 'supermarket'),
    ('shop', 'department_store'),
    ('shop', 'wholesale'),      # Costco, Sam's Club
    ('shop', 'variety_store'),  # dollar stores
]

# ---------------------------------------------------------------------------
# Suitability model
# ---------------------------------------------------------------------------
HEX_SIZE_M = 1000          # flat-to-flat width of analysis hexagons
DEMAND_RADIUS_M = 3000     # trade-area buffer for population demand
TRAFFIC_RADIUS_M = 1500    # how far a traffic count station can be to
                           # count toward a site's visibility/access
COMPETITOR_SAT_M = 8000    # distance at which competitor influence
                           # is considered fully decayed

WEIGHTS = {
    "population": 0.40,  # demand within trade area
    "competition": 0.30, # distance to nearest competitor (gap = good)
    "traffic": 0.30,     # nearby AADT (visibility & access)
}

# Latest AADT year to prefer when reading NDOT station records.
AADT_YEARS_PREFERENCE = [2025, 2024, 2023, 2022, 2021, 2020, 2019]
