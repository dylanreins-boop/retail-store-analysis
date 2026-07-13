"""Build and execute the findings notebook (vegas_retail_findings.ipynb).

Regenerate with:  python notebooks/build_notebook.py
"""

import nbformat as nbf
from nbclient import NotebookClient
from pathlib import Path

HERE = Path(__file__).resolve().parent
nb = nbf.v4.new_notebook()
cells = []

md = lambda s: cells.append(nbf.v4.new_markdown_cell(s))
code = lambda s: cells.append(nbf.v4.new_code_cell(s))

md("""\
# Retail Store Location Analysis — Las Vegas Valley: Findings

**Question:** where should a new neighborhood retail store go in the Las Vegas
Valley, and how do Summerlin, Centennial Hills, Henderson and North Las Vegas
compare to the Strip on both performance and cost?

**Method (full details in `docs/qgis_tutorial.md` and `scripts/`):** a 1 km
hexagonal grid over the valley, each hex scored 0–1 on three criteria and
combined as a weighted overlay:

| Criterion | Measure | Weight |
|---|---|---|
| Demand | population within a 3 km trade-area buffer (2020 Census, areal interpolation) | 40% |
| Competition | distance to nearest competitor store (OSM; reward capped at 8 km) | 30% |
| Traffic | max NDOT AADT within 1.5 km, log-scaled | 30% |

Data: 535 census tracts (TIGERweb), 377 competitor stores (Overpass),
995 NDOT traffic stations — all fetched by `scripts/01–03`, snapshots
committed in `data/raw/`.\
""")

code("""\
from pathlib import Path

import geopandas as gpd
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path.cwd().parent if Path.cwd().name == "notebooks" else Path.cwd()

hexes = gpd.read_file(ROOT / "data/processed/suitability_hexgrid.geojson")
tracts = gpd.read_file(ROOT / "data/processed/tracts_density.geojson")
comps = gpd.read_file(ROOT / "data/raw/competitors.geojson")
traffic = gpd.read_file(ROOT / "data/raw/traffic_aadt.geojson")
areas = gpd.read_file(ROOT / "data/study_areas.geojson")
summary = pd.read_csv(ROOT / "outputs/submarket_summary.csv")
rankings = pd.read_csv(ROOT / "outputs/site_rankings.csv")

print(f"{len(hexes):,} scored hexes | {len(comps)} competitors | "
      f"{len(traffic)} traffic stations | pop {int(tracts.pop_density_km2.notna().sum())} tracts")\
""")

md("## 1. Submarket ranking (weighted suitability)")

code("""\
summary.style.background_gradient(subset=["mean_suitability"], cmap="RdYlGn") \\
    .format({"mean_pop_3km": "{:,.0f}", "mean_comp_dist_m": "{:,.0f}",
             "mean_max_aadt": "{:,.0f}"})\
""")

md("""\
**How to read this:** the Strip tops raw suitability — but only because its
traffic criterion is saturated (mean max AADT ≈ 157k, 4× any suburb). Its
*resident* trade-area population is mid-pack and its mean distance to the
nearest competitor is the shortest in the valley (~0.96 km — it is already
saturated with retail). **North Las Vegas is the strongest residential
submarket**: the highest demand (≈54k people within 3 km of the average hex)
with wide competitor gaps and the valley's cheapest real estate.\
""")

md("## 2. The suitability surface")

code("""\
hexes_utm = hexes.to_crs(26911)
areas_utm = areas.to_crs(26911)

fig, ax = plt.subplots(figsize=(11, 11))
hexes_utm.plot(ax=ax, column="suitability", cmap="RdYlGn", linewidth=0,
               legend=True, legend_kwds={"shrink": 0.6, "label": "suitability (0-1)"})
areas_utm.boundary.plot(ax=ax, color="black", linewidth=1.2)
for _, r in areas_utm.iterrows():
    c = r.geometry.centroid
    ax.annotate(r["submarket"], (c.x, c.y), ha="center", fontsize=8, weight="bold")
top10 = hexes_utm.sort_values("suitability", ascending=False).head(10)
top10.geometry.centroid.plot(ax=ax, color="black", marker="*", markersize=110, zorder=5)
ax.set_axis_off()
ax.set_title("Retail site suitability — stars mark the 10 best hexes")
plt.show()\
""")

md("""\
Two clusters of top sites (stars):

1. **US-95 corridor on Summerlin's northern edge** — high-income trade area,
   freeway visibility (AADT ≈ 227k), competitor gap ≈ 1.3 km.
2. **East valley (Charleston / Boulder Hwy corridor)** — the densest resident
   population in the valley (≈100k+ within 3 km) with thin competitor
   coverage. Sits just outside the five named submarkets, between downtown
   and Henderson.

Notably, **none of the top hexes are on the Strip.**\
""")

md("## 3. Top individual candidate sites")

code("""\
rankings.head(10).style.format({"pop_3km": "{:,.0f}", "comp_dist_m": "{:,.0f}",
                                "aadt_max": "{:,.0f}"})\
""")

md("## 4. Why not the Strip? Demand vs. saturation")

code("""\
fig, axes = plt.subplots(1, 2, figsize=(16, 8))

tracts_utm = tracts.to_crs(26911)
tracts_utm.plot(ax=axes[0], column="pop_density_km2", cmap="viridis",
                vmax=tracts_utm.pop_density_km2.quantile(0.98), legend=True,
                legend_kwds={"shrink": 0.55, "label": "people / km²"})
areas_utm.boundary.plot(ax=axes[0], color="white", linewidth=1)
axes[0].set_title("Population density (2020) — tourists don't live on the Strip")
axes[0].set_axis_off()

comps_utm = comps.to_crs(26911)
tracts_utm.plot(ax=axes[1], color="#eeeeee", edgecolor="#cccccc", linewidth=0.2)
comps_utm.buffer(1609).plot(ax=axes[1], color="#d62728", alpha=0.15)
comps_utm.plot(ax=axes[1], color="#d62728", markersize=5)
areas_utm.boundary.plot(ax=axes[1], color="black", linewidth=1)
axes[1].set_xlim(*hexes_utm.total_bounds[[0, 2]])
axes[1].set_ylim(*hexes_utm.total_bounds[[1, 3]])
axes[1].set_title("Competitors + 1-mile trade-area buffers — the core is saturated")
axes[1].set_axis_off()
plt.tight_layout(); plt.show()\
""")

md("""\
## 5. Cost: what each submarket charges for entry

Approximate mid-2026 figures; live values behind the links
(full sourcing in `docs/market_cost_comparison.md`).

| Submarket | Typical home value (Zillow ZHVI) | Indicative retail rent (NNN $/SF/yr) | vs. Strip |
|---|---|---|---|
| [The Strip](https://www.zillow.com/home-values/18959/las-vegas-nv/) | n/a (resort corridor) | $150–500+ | baseline |
| [Summerlin](https://www.zillow.com/home-values/275609/summerlin-north-las-vegas-nv/) | ~$550–650k | $35–55 | 5–10× cheaper |
| [Henderson](https://www.zillow.com/home-values/11867/henderson-nv/) | ~$460–530k | $28–45 | 6–12× cheaper |
| [Centennial Hills](https://www.zillow.com/home-values/95827/las-vegas-nv-89131/) | ~$430–470k | $25–40 | 8–14× cheaper |
| [North Las Vegas](https://www.zillow.com/home-values/26187/north-las-vegas-nv/) | ~$375–390k | $20–35 | 10–18× cheaper |

## 6. Conclusions

1. **Best value: North Las Vegas.** #1 residential demand (≈54k people in the
   average 3 km trade area), widest competitor gaps among the big four
   suburbs, and the valley's lowest land and lease costs. Best
   suitability-per-dollar by a wide margin.
2. **Best premium play: Summerlin's US-95 edge.** Contains the #2–3 ranked
   hexes overall (suitability ≈ 0.70): affluent customers, 227k AADT freeway
   exposure — at roughly 1.5–2× North Las Vegas occupancy costs.
3. **Sleeper: the east-valley Charleston/Boulder Hwy corridor.** The single
   highest-scoring hexes in the valley; dense, underserved, cheap — worth a
   dedicated micro-study.
4. **The Strip is the wrong product for a neighborhood store.** Its score is
   traffic-driven; residents are few, competition is the densest anywhere in
   the valley, and rents run 5–18× the suburbs. On-Strip space only pencils
   for tourist-facing flagship formats.

**Sensitivity note:** re-weighting to 60/20/20 (demand-heavy) pushes North
Las Vegas to #1 overall; the Strip only leads under traffic-heavy weightings.
Tune `WEIGHTS` in `scripts/config.py` and re-run to test your own priorities.\
""")

nb["cells"] = cells
nb["metadata"]["kernelspec"] = {
    "name": "python3", "display_name": "Python 3", "language": "python"}

client = NotebookClient(nb, timeout=600, kernel_name="python3",
                        resources={"metadata": {"path": str(HERE)}})
client.execute()

out = HERE / "vegas_retail_findings.ipynb"
nbf.write(nb, out)
print(f"wrote {out}")
