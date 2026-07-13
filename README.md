# Retail Store Location Analysis — Las Vegas Valley, NV

A GIS site-selection project: find the best location for a new
neighborhood retail store in the Las Vegas Valley by combining
**population density**, **competitor locations**, and **traffic volume**
into a weighted suitability surface — then compare what each submarket
costs (Summerlin, Centennial Hills, Henderson, North Las Vegas vs. the
Strip).

**GIS skills demonstrated:** buffering, vector overlays
(intersection/difference), spatial joins, areal interpolation, weighted
suitability modeling, reprojection, thematic cartography — reproducible
both in **QGIS** (full click-by-click tutorial + PyQGIS scripts) and in
**Python/geopandas**.

![Suitability map](outputs/maps/suitability.png)

**TL;DR of the findings:** [notebooks/vegas_retail_findings.ipynb](notebooks/vegas_retail_findings.ipynb)
— an executed notebook with the ranking tables, maps, cost comparison, and
conclusions (renders directly on GitHub).

## Results

Suitability per submarket (weighted overlay: population 40%, competitor
gap 30%, traffic 30% — full table in `outputs/submarket_summary.csv`):

| Rank | Submarket | Mean suitability | Mean pop w/in 3 km | Mean dist. to competitor | Cost tier |
|---|---|---|---|---|---|
| 1* | The Strip (resort corridor) | 0.489 | 46,900 | 0.96 km | $$$$$ |
| 2 | North Las Vegas | 0.475 | 54,400 | 1.55 km | $ |
| 3 | Summerlin | 0.424 | 48,500 | 1.49 km | $$$ |
| 4 | Centennial Hills | 0.414 | 40,800 | 1.70 km | $$ |
| 5 | Henderson | 0.371 | 32,300 | 2.07 km | $$ |

\* Inflated by traffic on I-15/Las Vegas Blvd; the Strip's demand is
tourists, not residents, and its retail rents run 5–18× suburban rates —
see [docs/market_cost_comparison.md](docs/market_cost_comparison.md).

**Recommendation:** North Las Vegas / east-valley corridor for value
(highest residential demand per dollar, largest competitor gaps), or
Summerlin's US-95 edge for a premium-demographic play. Top 25 individual
candidate sites with coordinates: `outputs/site_rankings.csv`.

## Data (all free, no API keys)

| Dataset | Source | Script |
|---|---|---|
| 535 census tracts + 2020 population | [Census TIGERweb](https://tigerweb.geo.census.gov/arcgis/rest/services/TIGERweb/tigerWMS_Census2020/MapServer) (ArcGIS REST) | `scripts/01_fetch_population.py` |
| 377 competitor stores (supermarket, department, wholesale, variety) | [OpenStreetMap Overpass API](https://overpass-api.de) | `scripts/02_fetch_competitors.py` |
| 995 traffic count stations w/ AADT | [NDOT TRINA](https://gis.dot.nv.gov/arcgis/rest/services/Applications/TRINA/FeatureServer) (ArcGIS REST) | `scripts/03_fetch_traffic.py` |
| 5 submarket study areas | hand-defined (approximate) | `scripts/00_make_study_areas.py` |

Fetched snapshots are committed under `data/raw/` so the analysis runs
offline.

## Reproduce it

### Python (validates the whole pipeline)

```bash
pip install -r requirements.txt
cd scripts
python 00_make_study_areas.py   # study-area polygons
python 01_fetch_population.py   # ~30 s
python 02_fetch_competitors.py  # Overpass; retry if busy
python 03_fetch_traffic.py
python 04_suitability_analysis.py
```

Outputs land in `data/processed/`, `outputs/site_rankings.csv`,
`outputs/submarket_summary.csv`, and four maps in `outputs/maps/`.

### QGIS (the portfolio piece)

Follow **[docs/qgis_tutorial.md](docs/qgis_tutorial.md)** — a complete
GUI walkthrough (Create grid → Buffer → Intersection → Join by nearest →
Field Calculator weighted score → print layout). Or run the PyQGIS
scripts from the QGIS Python console:

```
scripts/qgis/01_load_project.py      # load + style all layers
scripts/qgis/02_buffers_and_overlay.py  # trade-area buffers + gap overlay
scripts/qgis/03_suitability_score.py    # full weighted model in QGIS
```

## Method

1. **Demand** — hex grid (1 km) over the valley; population within a 3 km
   trade-area buffer of each hex, apportioned from tracts by area
   (areal interpolation).
2. **Competition** — distance from each hex to the nearest competitor;
   reward saturates at 8 km so desert isolation doesn't win.
3. **Traffic** — max NDOT AADT within 1.5 km, log-scaled so I-15's 300k
   vehicles/day doesn't flatten arterial roads to zero.
4. **Score** = 0.40·demand + 0.30·gap + 0.30·traffic, each normalized 0–1;
   hexes with <500 people in the trade area dropped.
5. **Overlay** the scored grid on the five submarket polygons for the
   comparison table; join with market costs for the final call.

## Repo layout

```
scripts/            data pipeline + analysis (config.py holds all knobs)
scripts/qgis/       PyQGIS versions for the QGIS Python console
data/raw/           fetched source data (committed snapshots)
data/processed/     analysis outputs (GeoJSON)
outputs/            rankings, submarket summary, maps
docs/               QGIS tutorial + market cost comparison
```

## Limitations / next steps

- Submarket boundaries are approximate rectangles — swap in official city
  limits / master-plan boundaries from Clark County GIS.
- OSM competitor coverage is community-maintained; cross-check against a
  commercial POI feed for production use.
- Population is 2020 Census; the northwest valley has grown since — ACS
  5-year estimates (needs a free Census API key) would refresh it.
- Drive-time trade areas (ORS/OSRM isochrones) would beat straight-line
  buffers, especially across I-15 and the wash corridors.
