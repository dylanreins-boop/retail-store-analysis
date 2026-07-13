# Submarket Cost Comparison — Summerlin, Centennial Hills, Henderson, North Las Vegas vs. the Strip

The suitability model (`outputs/submarket_summary.csv`) says where a store
*performs*; this document adds what each submarket *costs*. Together they
answer the real question: **where is the best suitability-per-dollar?**

> Figures are approximate as of mid-2026. Housing values are Zillow Home
> Value Index (ZHVI) numbers — click the links to see live values. Retail
> lease rates are indicative ranges from published Las Vegas market
> reports; always verify against current listings before making decisions.

## Residential values (proxy for land cost + customer income)

| Submarket | Typical home value (ZHVI) | Zillow link |
|---|---|---|
| Summerlin | ~$550–650k | [Summerlin North](https://www.zillow.com/home-values/275609/summerlin-north-las-vegas-nv/) · [Summerlin South](https://www.zillow.com/home-values/396209/summerlin-south-las-vegas-nv/) |
| Henderson | ~$460–530k | [Henderson, NV](https://www.zillow.com/home-values/11867/henderson-nv/) |
| Centennial Hills (NW LV, 89131/89149) | ~$430–470k | [ZIP 89131](https://www.zillow.com/home-values/95827/las-vegas-nv-89131/) |
| Las Vegas (citywide baseline) | ~$425k | [Las Vegas, NV](https://www.zillow.com/home-values/18959/las-vegas-nv/) |
| North Las Vegas | ~$375–390k | [North Las Vegas, NV](https://www.zillow.com/home-values/26187/north-las-vegas-nv/) |

Browse actual listings (useful for eyeballing land/retail-pad availability):

- [Zillow: Summerlin homes](https://www.zillow.com/summerlin-las-vegas-nv/)
- [Zillow: Centennial Hills homes](https://www.zillow.com/centennial-hills-las-vegas-nv/)
- [Zillow: Henderson homes](https://www.zillow.com/henderson-nv/)
- [Zillow: North Las Vegas homes](https://www.zillow.com/north-las-vegas-nv/)
- [Zillow: Las Vegas land](https://www.zillow.com/las-vegas-nv/land/)

Zillow doesn't list commercial retail space — for actual storefront lease
comps use [LoopNet Las Vegas retail](https://www.loopnet.com/search/retail-space/las-vegas-nv/for-lease/)
or [Crexi Las Vegas](https://www.crexi.com/lease/properties/NV/Las_Vegas/Retail).

## Retail lease cost vs. the Strip

Indicative asking-rent ranges for retail space (NNN, per SF per year):

| Location | Typical retail rent | vs. Strip |
|---|---|---|
| **On-Strip / resort corridor** | $150 – $500+ | baseline (tourist-facing flagship space) |
| Strip-adjacent (off-Blvd) | $40 – $80 | 3–6× cheaper |
| Summerlin (Downtown Summerlin area) | $35 – $55 | ~5–10× cheaper |
| Henderson (Green Valley / St. Rose) | $28 – $45 | ~6–12× cheaper |
| Centennial Hills (Centennial Center) | $25 – $40 | ~8–14× cheaper |
| North Las Vegas (Craig Rd / Aliante) | $20 – $35 | ~10–18× cheaper |

**The takeaway the analysis is built around:** the Strip has the valley's
highest traffic exposure (AADT ~150k+ near I-15) and by far its highest
occupancy cost, but almost no *resident* population — its trade area is
tourists. A neighborhood-serving retail store (grocery, general
merchandise) buys 5–18× cheaper rent in the suburban submarkets while
gaining, not losing, residential demand:

| Submarket | Mean suitability (model) | Mean pop within 3 km | Cost tier |
|---|---|---|---|
| North Las Vegas | 0.475 | ~54,400 | $ (cheapest) |
| Summerlin | 0.424 | ~48,500 | $$$ |
| Centennial Hills | 0.414 | ~40,800 | $$ |
| Henderson | 0.371 | ~32,300 | $$ |
| The Strip | 0.489* | ~46,900 | $$$$$ |

\* The Strip's raw score is inflated by its traffic criterion; its
population is dominated by high-density apartment tracts on its edges, and
none of the top-25 individual candidate hexes (`outputs/site_rankings.csv`)
fall inside the resort corridor once cost is considered.

## Recommendation

1. **Best value:** North Las Vegas — highest residential demand per dollar,
   biggest competitor gaps (mean 1.55 km to nearest competitor), lowest
   rents in the valley. The model's densest cluster of top-25 hexes sits
   just south of its boundary along the Charleston/Boulder Hwy corridor.
2. **Best premium play:** Summerlin's northern edge along US-95 —
   two top-3 hexes, affluent customer base, but expect Summerlin rents.
3. **Avoid for this format:** on-Strip space — the economics only work for
   tourist-facing flagship retail, not a neighborhood store.
