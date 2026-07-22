// Pricing orchestrator: the single seam the API routes talk to.
//
// It merges live sources (currently Kroger) with the sample engine so the app
// shows REAL prices where a provider is configured and falls back to generated
// data everywhere else — all behind one interface. To add another live source
// (e.g. a SerpApi/Unwrangle-backed Walmart provider), implement discovery +
// pricing like lib/pricing/kroger.ts and wire it in here.

import { buildCatalog, PRODUCTS, quoteFor } from "../catalog";
import { findStores, haversineMi } from "../stores";
import {
  discoverKrogerStores,
  isKrogerEnabled,
  priceKrogerStore,
} from "./kroger";
import type { ProductWithQuotes, Store, StoreSearchResult } from "../types";

/** Store discovery, merging live Kroger locations with OSM/sample results. */
export async function discoverStores(
  zip: string,
  radiusMi?: number
): Promise<StoreSearchResult | null> {
  const base = await findStores(zip, radiusMi);
  if (!base) return null;
  if (!isKrogerEnabled()) return base;

  let krogerStores: Store[] = [];
  try {
    krogerStores = await discoverKrogerStores(zip, base.radiusMi);
  } catch {
    krogerStores = []; // live source failed — keep base results
  }
  if (krogerStores.length === 0) return base;

  // fill in distance for Kroger stores using the ZIP centroid
  for (const s of krogerStores) {
    if (s.lat && s.lng) {
      s.distanceMi =
        Math.round(haversineMi(base.center, { lat: s.lat, lng: s.lng }) * 10) / 10;
    }
  }

  // Prefer the Kroger record (it carries a locationId for real pricing) over
  // any OSM duplicate of the same Kroger-family store at the same spot.
  const isDupe = (osm: Store) =>
    krogerStores.some(
      (k) =>
        k.brand === osm.brand &&
        Math.abs(k.lat - osm.lat) < 0.01 &&
        Math.abs(k.lng - osm.lng) < 0.01
    );
  const merged = [...krogerStores, ...base.stores.filter((s) => !isDupe(s))].sort(
    (a, b) => a.distanceMi - b.distanceMi
  );

  return {
    ...base,
    source: base.source === "sample" ? "sample" : "overpass",
    stores: merged.slice(0, 24),
  };
}

/** Build the priced catalog: live Kroger prices for Kroger stores, sample otherwise. */
export async function buildPricedCatalog(
  stores: Store[]
): Promise<ProductWithQuotes[]> {
  const krogerStores = stores.filter((s) => s.pricingSource === "kroger");
  const sampleStores = stores.filter((s) => s.pricingSource !== "kroger");

  // fetch real Kroger prices per store (cached internally)
  const krogerQuotes = new Map<string, Map<string, any>>();
  for (const store of krogerStores) {
    try {
      krogerQuotes.set(store.id, await priceKrogerStore(store, PRODUCTS));
    } catch {
      krogerQuotes.set(store.id, new Map());
    }
  }

  // sample stores keep the deterministic engine
  const sampleCatalog = buildCatalog(sampleStores);
  const sampleByProduct = new Map(sampleCatalog.map((p) => [p.id, p]));

  return PRODUCTS.map((product) => {
    const quotes = stores
      .map((store) => {
        if (store.pricingSource === "kroger") {
          const q = krogerQuotes.get(store.id)?.get(product.id);
          return q ?? null; // omit items Kroger didn't return for this store
        }
        return (
          sampleByProduct.get(product.id)?.quotes.find((q) => q.storeId === store.id) ??
          quoteFor(store, product)
        );
      })
      .filter((q): q is NonNullable<typeof q> => q !== null);
    return { ...product, quotes };
  });
}
