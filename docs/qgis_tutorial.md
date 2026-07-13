# QGIS Tutorial — Retail Site Selection in the Las Vegas Valley

A complete, click-by-click walkthrough of the analysis in QGIS 3.34+.
Every step names the exact Processing tool, so you can reproduce the whole
model in the GUI and talk through it in an interview. The Python scripts in
`scripts/` produce the same outputs — use them to check your work.

**Skills demonstrated:** reprojection, field calculator, **buffering**,
**vector overlays** (intersection / difference), spatial joins,
**weighted suitability analysis**, thematic styling, print layouts.

---

## 0. Setup

1. Run the data scripts once (`python scripts/00...` through `03...`), or use
   the GeoJSONs already committed in `data/`.
2. Open QGIS → **Project ▸ New**.
3. **Project ▸ Properties ▸ CRS** → set to **EPSG:26911 (NAD83 / UTM zone 11N)**.
   The Vegas Valley sits in UTM zone 11; a metric CRS means every buffer
   distance you type is in meters, not degrees.
4. Add a basemap: **Browser panel ▸ XYZ Tiles ▸ OpenStreetMap** (double-click).
5. Drag these files into the map from `data/`:
   - `raw/census_tracts_clark.geojson` — 535 tracts, 2020 Census population
   - `raw/competitors.geojson` — 377 competitor stores (OSM)
   - `raw/traffic_aadt.geojson` — 995 NDOT traffic count stations
   - `study_areas.geojson` — the 5 submarkets being compared

> All four layers arrive in EPSG:4326. QGIS reprojects on the fly for
> display, but Processing tools below that need meters get explicitly
> reprojected first.

## 1. Reproject the working layers

For each of the four layers:

**Processing Toolbox ▸ Vector general ▸ Reproject layer**
- Target CRS: `EPSG:26911`
- Save to `data/processed/<name>_utm.gpkg` (GeoPackage beats shapefile —
  no 10-character field-name limit).

Work with the `_utm` copies from here on.

## 2. Population density (Field Calculator)

1. Select the reprojected tracts layer.
2. Open **Field Calculator** (abacus icon).
3. Create field `pop_den_km2` (Decimal):

   ```
   "POP100" / ($area / 1000000)
   ```

4. Style it: **Symbology ▸ Graduated**, value `pop_den_km2`, ramp *Viridis*,
   mode *Natural Breaks (Jenks)*, 7 classes.

You should see the dense urban core (east of the Strip, around Maryland
Pkwy) light up, with Summerlin/Henderson mid-range and the resort corridor
itself surprisingly low — tourists aren't residents, which matters later.

## 3. Buffering — competitor trade areas

1. **Vector geometry ▸ Buffer** on the competitors layer:
   - Distance: `1609.34` (1 mile)
   - Segments: 24
   - **Dissolve result: yes**
   - Output: `data/processed/competitor_buffers_1mi.gpkg`
2. Style with a red fill at ~15% opacity.

This is the classic trade-area assumption: a resident inside a 1-mile
buffer of an existing supermarket is "served."

## 4. Overlay — find the unserved gaps

**Vector overlay ▸ Difference**:
- Input: tracts with `pop_den_km2`
- Overlay: the dissolved 1-mile buffers
- Output: `data/processed/unserved_gaps.gpkg`

What remains is every piece of a census tract **more than 1 mile from any
competitor**. Style by `pop_den_km2`: dark patches are dense neighborhoods
nobody serves — your shortlist at a glance. (The scripted version of this
step is `scripts/qgis/02_buffers_and_overlay.py`.)

## 5. Build the suitability model

The gaps map is binary (served / not served). The full model scores every
location on a continuous 0–1 scale from three criteria.

### 5.1 Analysis grid

**Vector creation ▸ Create grid**
- Type: **Hexagon**
- Extent: use the tracts layer's extent
- Horizontal/vertical spacing: `1000` m
- CRS: EPSG:26911

Then **Vector geometry ▸ Centroids** on the grid → `hex_centroids`.

### 5.2 Criterion A — demand (population within 3 km)

1. **Buffer** the centroids by `3000` m (dissolve **off**) → `demand_buffers`.
2. Add a tract-area field to the tracts first (Field Calculator:
   `tract_a = $area`), because after the overlay `$area` will be the area of
   the *piece*, and you need the ratio piece/whole.
3. **Vector overlay ▸ Intersection**: input `demand_buffers`, overlay tracts.
4. Field Calculator on the result:

   ```
   pop_share = "POP100" * $area / "tract_a"
   ```

   This apportions each tract's population by how much of it falls inside
   the buffer (areal interpolation).
5. **Vector analysis ▸ Statistics by categories**: values `pop_share`,
   category `id` (the hex id) → per-hex population sums.
6. **Join attributes by field value** back onto the hex grid (`id` ↔ `id`),
   keeping the `sum` field → rename/think of it as `pop_3km`.

### 5.3 Criterion B — competition (distance to nearest store)

**Vector analysis ▸ Join by nearest** (`hex_centroids` ← competitors,
neighbors = 1). The output `distance` field is meters to the nearest
competitor. Join it back to the grid on `id` as `comp_dist_m`.

### 5.4 Criterion C — traffic (best AADT within 1.5 km)

1. **Buffer** `hex_centroids` by `1500` m (dissolve off).
2. **Vector general ▸ Join attributes by location (summary)**:
   - Join layer: traffic stations, predicate *intersects*
   - Field: `aadt`, summary: **max**
3. Join `aadt_max` back onto the grid on `id`.

### 5.5 Weighted score (Field Calculator)

On the grid, create `suitability` (Decimal):

```
0.40 * ("pop_3km"  / maximum("pop_3km"))
+ 0.30 * min("comp_dist_m" / 8000, 1)
+ 0.30 * (ln(1 + coalesce("aadt_max", 0)) / maximum(ln(1 + coalesce("aadt_max", 0))))
```

Design decisions worth being able to explain:
- **Weights 40/30/30** — demand matters most; competition gap and traffic
  access are equal seconds. Try 60/20/20 and watch the ranking shift.
- **Competition capped at 8 km** — beyond that, "far from competitors" just
  means "in the desert," so the reward saturates.
- **Traffic is log-scaled** — I-15 carries ~300k vehicles/day; without the
  log, every normal arterial would normalize to ≈0.

Finally, **Extract by expression** with `"pop_3km" >= 500` to drop
uninhabited desert hexes, and save as
`data/processed/suitability_hexgrid.gpkg`.
(Scripted version: `scripts/qgis/03_suitability_score.py`.)

### 5.6 Style it

Graduated renderer on `suitability`, ramp *RdYlGn*, Natural Breaks,
9 classes, stroke color transparent. Overlay `study_areas.geojson` with no
fill + bold labels (field `submarket`).

## 6. Compare the five submarkets

**Vector general ▸ Join attributes by location (summary)**:
- Input: `study_areas.geojson`
- Join: the scored hex grid, predicate *intersects*
- Fields: `suitability`, `pop_3km`, `comp_dist_m`, `aadt_max`
- Summaries: mean, max

Open the attribute table — this is the table in
`outputs/submarket_summary.csv`, computed entirely inside QGIS.

## 7. Print layout

**Project ▸ New Print Layout**: add the map, a legend (filtered to the
suitability layer), scale bar, north arrow, title, and a text note citing
sources (Census 2020 via TIGERweb, OSM/Overpass, NDOT TRINA). Export at
300 dpi. Compare with `outputs/maps/suitability.png`.

---

## Reading the results

| Question the map answers | Where to look |
|---|---|
| Where is demand densest? | `population_density.png` / step 2 |
| Where are competitors absent? | `competitor_buffers.png` / step 4 |
| Where do all three factors align? | `suitability.png` / step 5 |

Headline finding: the best *new-store* hexes are **not on the Strip** —
they cluster (a) along the US-95 corridor on Summerlin's northern edge and
(b) in the east valley around Charleston/Boulder Hwy, where density is high
and competitor coverage thin. The Strip scores high on traffic but has few
residents and the highest real-estate costs in the valley — see
`docs/market_cost_comparison.md`.
