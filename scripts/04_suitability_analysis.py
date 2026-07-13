"""Retail site suitability analysis for the Las Vegas Valley.

This is the scripted twin of the QGIS workflow in docs/qgis_tutorial.md.
Every step maps 1:1 to a QGIS Processing tool so the two stay comparable:

  1. Hex grid over the valley .............. QGIS "Create grid"
  2. Population density per tract .......... Field Calculator
  3. Trade-area demand per hex ............. "Buffer" + area-weighted
                                             "Intersection" (overlay)
  4. Distance to nearest competitor ........ "Distance to nearest hub"
  5. Traffic exposure per hex .............. "Buffer" + "Join attributes
                                             by location (summary)"
  6. Weighted suitability score ............ Field Calculator
  7. Submarket statistics .................. "Join attributes by location
                                             (summary)" against study areas

Outputs
  data/processed/tracts_density.geojson     tracts + pop density
  data/processed/suitability_hexgrid.geojson  scored hex grid
  data/processed/competitor_buffers_1mi.geojson  1-mile competitor buffers
  outputs/site_rankings.csv                 top candidate hexes
  outputs/submarket_summary.csv             the 5-submarket comparison
  outputs/maps/*.png                        static maps
"""

import math

import geopandas as gpd
import numpy as np
import pandas as pd
from shapely.geometry import Polygon

from config import (
    COMPETITOR_SAT_M,
    CRS_ANALYSIS,
    CRS_WGS84,
    DATA_PROCESSED,
    DATA_RAW,
    DEMAND_RADIUS_M,
    HEX_SIZE_M,
    MAPS,
    OUTPUTS,
    PROJECT_ROOT,
    TRAFFIC_RADIUS_M,
    VALLEY_BBOX,
    WEIGHTS,
)

MILE_M = 1609.34


# ---------------------------------------------------------------------------
# Step 1 — hexagonal analysis grid (QGIS: Vector creation > Create grid)
# ---------------------------------------------------------------------------
def make_hexgrid(bounds_wgs84, size_m: float) -> gpd.GeoDataFrame:
    bbox = gpd.GeoSeries(
        [Polygon([
            (bounds_wgs84[0], bounds_wgs84[1]),
            (bounds_wgs84[2], bounds_wgs84[1]),
            (bounds_wgs84[2], bounds_wgs84[3]),
            (bounds_wgs84[0], bounds_wgs84[3]),
        ])], crs=CRS_WGS84,
    ).to_crs(CRS_ANALYSIS)
    minx, miny, maxx, maxy = bbox.total_bounds

    # pointy-top hexagons in offset rows
    r = size_m / math.sqrt(3)          # circumradius from flat-to-flat width
    dx = size_m                        # horizontal spacing
    dy = 1.5 * r                       # vertical spacing
    hexes = []
    row = 0
    y = miny
    while y < maxy + dy:
        x_off = (dx / 2) if row % 2 else 0
        x = minx + x_off
        while x < maxx + dx:
            hexes.append(Polygon([
                (x + r * math.sin(math.radians(a)),
                 y + r * math.cos(math.radians(a)))
                for a in range(0, 360, 60)
            ]))
            x += dx
        y += dy
        row += 1
    grid = gpd.GeoDataFrame({"hex_id": range(len(hexes))},
                            geometry=hexes, crs=CRS_ANALYSIS)
    return grid


# ---------------------------------------------------------------------------
# Step 2 — population density (QGIS: Field Calculator)
# ---------------------------------------------------------------------------
def load_tracts() -> gpd.GeoDataFrame:
    tracts = gpd.read_file(DATA_RAW / "census_tracts_clark.geojson")
    tracts = tracts.to_crs(CRS_ANALYSIS)
    tracts["area_km2"] = tracts.geometry.area / 1e6
    tracts["pop"] = tracts["POP100"].fillna(0)
    tracts["pop_density_km2"] = tracts["pop"] / tracts["area_km2"]
    return tracts


# ---------------------------------------------------------------------------
# Step 3 — demand: population inside a trade-area buffer around each hex
# center, apportioned from tracts by area weighting
# (QGIS: Buffer, then Intersection overlay, then aggregate)
# ---------------------------------------------------------------------------
def trade_area_population(grid: gpd.GeoDataFrame,
                          tracts: gpd.GeoDataFrame) -> pd.Series:
    centers = grid.copy()
    centers["geometry"] = grid.geometry.centroid
    buffers = centers.copy()
    buffers["geometry"] = centers.geometry.buffer(DEMAND_RADIUS_M)

    inter = gpd.overlay(
        buffers[["hex_id", "geometry"]],
        tracts[["GEOID", "pop", "geometry"]].assign(
            tract_area=tracts.geometry.area),
        how="intersection", keep_geom_type=True,
    )
    inter["pop_share"] = inter["pop"] * inter.geometry.area / inter["tract_area"]
    pop = inter.groupby("hex_id")["pop_share"].sum()
    return grid["hex_id"].map(pop).fillna(0)


# ---------------------------------------------------------------------------
# Step 4 — competition: distance from hex center to nearest competitor
# (QGIS: Distance to nearest hub, or NNJoin plugin)
# ---------------------------------------------------------------------------
def nearest_competitor_distance(grid: gpd.GeoDataFrame,
                                comps: gpd.GeoDataFrame) -> pd.Series:
    centers = grid.copy()
    centers["geometry"] = grid.geometry.centroid
    joined = gpd.sjoin_nearest(centers, comps[["geometry"]],
                               distance_col="dist_m")
    # sjoin_nearest can duplicate rows on ties — keep first per hex
    return joined.groupby("hex_id")["dist_m"].first().reindex(
        grid["hex_id"]).values


# ---------------------------------------------------------------------------
# Step 5 — traffic: strongest AADT within reach of the hex
# (QGIS: Join attributes by location (summary) with a buffered grid)
# ---------------------------------------------------------------------------
def traffic_exposure(grid: gpd.GeoDataFrame,
                     traffic: gpd.GeoDataFrame) -> pd.Series:
    buffered = grid.copy()
    buffered["geometry"] = grid.geometry.centroid.buffer(TRAFFIC_RADIUS_M)
    joined = gpd.sjoin(buffered, traffic[["aadt", "geometry"]],
                       how="left", predicate="intersects")
    return joined.groupby("hex_id")["aadt"].max().reindex(
        grid["hex_id"]).fillna(0).values


def minmax(s: pd.Series) -> pd.Series:
    rng = s.max() - s.min()
    return (s - s.min()) / rng if rng else s * 0


def main() -> None:
    print("Loading inputs...")
    tracts = load_tracts()
    comps = gpd.read_file(DATA_RAW / "competitors.geojson").to_crs(CRS_ANALYSIS)
    traffic = gpd.read_file(DATA_RAW / "traffic_aadt.geojson").to_crs(CRS_ANALYSIS)
    areas = gpd.read_file(
        PROJECT_ROOT / "data" / "study_areas.geojson").to_crs(CRS_ANALYSIS)

    tracts.to_crs(CRS_WGS84).to_file(
        DATA_PROCESSED / "tracts_density.geojson", driver="GeoJSON")

    print("Building hex grid...")
    grid = make_hexgrid(VALLEY_BBOX, HEX_SIZE_M)
    print(f"  {len(grid)} hexes")

    print("Scoring demand (trade-area population)...")
    grid["pop_3km"] = trade_area_population(grid, tracts)

    print("Scoring competition (nearest competitor distance)...")
    grid["comp_dist_m"] = nearest_competitor_distance(grid, comps)

    print("Scoring traffic (max AADT within reach)...")
    grid["aadt_max"] = traffic_exposure(grid, traffic)

    # Drop empty desert: hexes with essentially no one living nearby can
    # never be viable retail sites and only skew the normalization.
    grid = grid[grid["pop_3km"] >= 500].copy()
    print(f"  {len(grid)} hexes after removing unpopulated desert")

    # Step 6 — weighted suitability (QGIS: Field Calculator)
    grid["s_pop"] = minmax(grid["pop_3km"])
    # competition: a gap is good, but cap the reward at COMPETITOR_SAT_M so
    # remote desert doesn't win on isolation alone
    grid["s_comp"] = np.clip(grid["comp_dist_m"] / COMPETITOR_SAT_M, 0, 1)
    # traffic: log-scale, since 300k on I-15 would otherwise flatten
    # every arterial road to ~0
    grid["s_traf"] = minmax(np.log1p(grid["aadt_max"]))

    grid["suitability"] = (
        WEIGHTS["population"] * grid["s_pop"]
        + WEIGHTS["competition"] * grid["s_comp"]
        + WEIGHTS["traffic"] * grid["s_traf"]
    ).round(4)

    # Step 7 — submarket overlay statistics
    hex_pts = grid.copy()
    hex_pts["geometry"] = grid.geometry.centroid
    tagged = gpd.sjoin(hex_pts, areas[["submarket", "geometry"]],
                       how="inner", predicate="within")
    # guard against study areas that touch/overlap tagging a hex twice
    tagged = tagged.drop_duplicates(subset="hex_id")
    summary = (
        tagged.groupby("submarket")
        .agg(hexes=("hex_id", "count"),
             mean_suitability=("suitability", "mean"),
             max_suitability=("suitability", "max"),
             mean_pop_3km=("pop_3km", "mean"),
             mean_comp_dist_m=("comp_dist_m", "mean"),
             mean_max_aadt=("aadt_max", "mean"))
        .sort_values("mean_suitability", ascending=False)
        .round({"mean_suitability": 3, "max_suitability": 3,
                "mean_pop_3km": 0, "mean_comp_dist_m": 0,
                "mean_max_aadt": 0})
    )
    summary.to_csv(OUTPUTS / "submarket_summary.csv")
    print("\n=== Submarket ranking (suitability for a NEW store) ===")
    print(summary.to_string())

    # attach submarket label back to hexes, save outputs
    grid = grid.merge(tagged[["hex_id", "submarket"]], on="hex_id", how="left")
    grid.to_crs(CRS_WGS84).to_file(
        DATA_PROCESSED / "suitability_hexgrid.geojson", driver="GeoJSON")

    comp_buf = comps.copy()
    comp_buf["geometry"] = comps.geometry.buffer(MILE_M)
    comp_buf.to_crs(CRS_WGS84).to_file(
        DATA_PROCESSED / "competitor_buffers_1mi.geojson", driver="GeoJSON")

    top = (grid.sort_values("suitability", ascending=False)
           .head(25)[["hex_id", "submarket", "suitability", "pop_3km",
                      "comp_dist_m", "aadt_max"]])
    centers_ll = grid.set_index("hex_id").geometry.centroid.to_crs(CRS_WGS84)
    top["lat"] = top["hex_id"].map(centers_ll.y).round(5)
    top["lon"] = top["hex_id"].map(centers_ll.x).round(5)
    top.to_csv(OUTPUTS / "site_rankings.csv", index=False)
    print(f"\nTop 25 candidate sites -> {OUTPUTS / 'site_rankings.csv'}")

    make_maps(grid, tracts, comps, traffic, areas)


def make_maps(grid, tracts, comps, traffic, areas) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    def style(ax, title):
        areas.boundary.plot(ax=ax, color="#222222", linewidth=1.2)
        for _, r in areas.iterrows():
            c = r.geometry.centroid
            ax.annotate(r["submarket"], (c.x, c.y), ha="center",
                        fontsize=7, weight="bold", color="#222222")
        ax.set_title(title, fontsize=12)
        ax.set_axis_off()

    fig, ax = plt.subplots(figsize=(10, 10), dpi=150)
    tracts.plot(ax=ax, column="pop_density_km2", cmap="viridis",
                legend=True, legend_kwds={"shrink": 0.6,
                                          "label": "people / km²"},
                vmax=tracts["pop_density_km2"].quantile(0.98))
    style(ax, "Las Vegas Valley — Population Density (2020 Census)")
    fig.savefig(MAPS / "population_density.png", bbox_inches="tight")
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(10, 10), dpi=150)
    tracts.plot(ax=ax, color="#eeeeee", edgecolor="#cccccc", linewidth=0.2)
    buf = comps.copy()
    buf["geometry"] = comps.geometry.buffer(MILE_M)
    buf.plot(ax=ax, color="#d62728", alpha=0.15)
    comps.plot(ax=ax, color="#d62728", markersize=6)
    style(ax, "Competitors + 1-mile Trade-Area Buffers (OSM)")
    ax.set_xlim(grid.total_bounds[0], grid.total_bounds[2])
    ax.set_ylim(grid.total_bounds[1], grid.total_bounds[3])
    fig.savefig(MAPS / "competitor_buffers.png", bbox_inches="tight")
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(10, 10), dpi=150)
    tracts.plot(ax=ax, color="#eeeeee", edgecolor="#cccccc", linewidth=0.2)
    traffic.plot(ax=ax, column="aadt", cmap="plasma", markersize=8,
                 legend=True, legend_kwds={"shrink": 0.6, "label": "AADT"})
    style(ax, "NDOT Traffic Count Stations — latest AADT")
    ax.set_xlim(grid.total_bounds[0], grid.total_bounds[2])
    ax.set_ylim(grid.total_bounds[1], grid.total_bounds[3])
    fig.savefig(MAPS / "traffic_aadt.png", bbox_inches="tight")
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(10, 10), dpi=150)
    grid.plot(ax=ax, column="suitability", cmap="RdYlGn", legend=True,
              legend_kwds={"shrink": 0.6, "label": "suitability (0–1)"},
              linewidth=0)
    top10 = grid.sort_values("suitability", ascending=False).head(10)
    top10.geometry.centroid.plot(ax=ax, color="black", marker="*",
                                 markersize=90, zorder=5)
    style(ax, "Retail Site Suitability — weighted overlay "
              f"(pop {WEIGHTS['population']:.0%} / gap "
              f"{WEIGHTS['competition']:.0%} / traffic "
              f"{WEIGHTS['traffic']:.0%})")
    fig.savefig(MAPS / "suitability.png", bbox_inches="tight")
    plt.close(fig)

    print(f"Maps written to {MAPS}")


if __name__ == "__main__":
    main()
