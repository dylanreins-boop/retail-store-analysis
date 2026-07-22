// Live pricing + store discovery via the official Kroger Products/Locations API.
//
// Covers the Kroger family of chains: Kroger, Ralphs, Fry's, King Soopers,
// Smith's, Fred Meyer, QFC, Dillons, and more. Returns REAL per-store prices.
//
// Docs: https://developer.kroger.com  (Products + Locations, public APIs)
//
// Activation: set KROGER_CLIENT_ID and KROGER_CLIENT_SECRET (get them by
// registering a free app at https://developer.kroger.com). When those env vars
// are absent, isKrogerEnabled() is false and the app uses sample data instead —
// so nothing here runs until you opt in with real credentials.
//
// NOTE: this integration is written against Kroger's documented API but has not
// been run against a live key from this build sandbox (outbound APIs are
// blocked here). Verify with a real key + `npm run dev` before relying on it.

import { cached, cacheGet, cacheSet } from "./cache";
import { resolveBrand } from "../driveup";
import type { PriceQuote, Product, Store } from "../types";

const BASE = process.env.KROGER_API_BASE ?? "https://api.kroger.com/v1";
const TOKEN_TTL_MS = 25 * 60 * 1000; // Kroger tokens last 30 min; refresh early
const LOCATIONS_TTL_MS = 24 * 60 * 60 * 1000; // store list is stable; cache a day
const PRICE_TTL_MS = 6 * 60 * 60 * 1000; // prices refresh a few times a day

export function isKrogerEnabled(): boolean {
  return Boolean(process.env.KROGER_CLIENT_ID && process.env.KROGER_CLIENT_SECRET);
}

async function getToken(): Promise<string> {
  const cacheKey = "kroger:token";
  const hit = cacheGet<string>(cacheKey);
  if (hit) return hit;

  const basic = Buffer.from(
    `${process.env.KROGER_CLIENT_ID}:${process.env.KROGER_CLIENT_SECRET}`
  ).toString("base64");

  const res = await fetch(`${BASE}/connect/oauth2/token`, {
    method: "POST",
    headers: {
      Authorization: `Basic ${basic}`,
      "Content-Type": "application/x-www-form-urlencoded",
    },
    body: "grant_type=client_credentials&scope=product.compact",
    signal: AbortSignal.timeout(8000),
  });
  if (!res.ok) throw new Error(`Kroger token ${res.status}`);
  const data: { access_token: string; expires_in: number } = await res.json();
  cacheSet(cacheKey, data.access_token, Math.min(TOKEN_TTL_MS, data.expires_in * 1000));
  return data.access_token;
}

async function krogerGet(path: string): Promise<any> {
  const token = await getToken();
  const res = await fetch(`${BASE}${path}`, {
    headers: { Authorization: `Bearer ${token}`, Accept: "application/json" },
    signal: AbortSignal.timeout(10000),
  });
  if (!res.ok) throw new Error(`Kroger GET ${path} -> ${res.status}`);
  return res.json();
}

interface KrogerLocation {
  locationId: string;
  chain: string;
  name: string;
  address?: { addressLine1?: string; city?: string; state?: string; zipCode?: string };
  geolocation?: { latitude?: number; longitude?: number };
}

/** Discover Kroger-family stores near a ZIP as our normalized Store shape. */
export async function discoverKrogerStores(
  zip: string,
  radiusMi: number
): Promise<Store[]> {
  const key = `kroger:locations:${zip}:${radiusMi}`;
  return cached(key, LOCATIONS_TTL_MS, async () => {
    const data = await krogerGet(
      `/locations?filter.zipCode.near=${zip}&filter.radiusInMiles=${Math.min(
        100,
        Math.max(1, Math.round(radiusMi))
      )}&filter.limit=15`
    );
    const locations: KrogerLocation[] = data.data ?? [];
    return locations.map((loc) => {
      const name = loc.name || loc.chain || "Kroger";
      const brand = resolveBrand(name, loc.chain);
      const a = loc.address ?? {};
      const address = [a.addressLine1, a.city, a.state, a.zipCode]
        .filter(Boolean)
        .join(", ");
      return {
        id: `kroger-${loc.locationId}`,
        name,
        brand: brand.key,
        address: address || "Address unavailable",
        lat: loc.geolocation?.latitude ?? 0,
        lng: loc.geolocation?.longitude ?? 0,
        distanceMi: 0, // Kroger doesn't return distance; filled by caller if needed
        hasDriveUp: brand.hasDriveUp,
        driveUpUrl: brand.driveUpUrl,
        onlineShopUrl: brand.onlineShopUrl,
        website: brand.website,
        pricingSource: "kroger" as const,
        krogerLocationId: loc.locationId,
      } satisfies Store;
    });
  });
}

interface KrogerProduct {
  productId: string;
  description: string;
  items?: Array<{
    price?: { regular?: number; promo?: number };
    fulfillment?: { curbside?: boolean; delivery?: boolean; instore?: boolean };
  }>;
}

/** Price one catalog product at one Kroger store (real regular + promo price). */
async function priceOne(
  locationId: string,
  product: Product
): Promise<PriceQuote | null> {
  const key = `kroger:price:${locationId}:${product.id}`;
  return cached(key, PRICE_TTL_MS, async () => {
    // search the term at this store; take the first item that carries a price
    const term = encodeURIComponent(product.name);
    const data = await krogerGet(
      `/products?filter.term=${term}&filter.locationId=${locationId}&filter.limit=5`
    );
    const products: KrogerProduct[] = data.data ?? [];
    for (const p of products) {
      const item = p.items?.find((it) => it.price?.regular);
      if (!item?.price?.regular) continue;
      const regular = item.price.regular;
      const promo = item.price.promo && item.price.promo > 0 ? item.price.promo : null;
      // Kroger sells online and in-store at the same shelf price (delivery adds
      // a separate fee, not an item markup), so both channels use `regular`.
      return {
        storeId: `kroger-${locationId}`,
        brand: "kroger",
        inStorePrice: regular,
        onlinePrice: regular,
        deal:
          promo && promo < regular
            ? {
                label: `Sale $${promo.toFixed(2)}`,
                savingsPct: Math.round((1 - promo / regular) * 100) / 100,
              }
            : null,
      } satisfies PriceQuote;
    }
    return null;
  });
}

/** Price the whole catalog for a Kroger store. Missing items are omitted. */
export async function priceKrogerStore(
  store: Store,
  products: Product[]
): Promise<Map<string, PriceQuote>> {
  const out = new Map<string, PriceQuote>();
  if (!store.krogerLocationId) return out;
  // sequential to stay well under rate limits; cache makes repeats cheap
  for (const product of products) {
    try {
      const q = await priceOne(store.krogerLocationId, product);
      if (q) out.set(product.id, q);
    } catch {
      // skip a product that fails rather than failing the whole store
    }
  }
  return out;
}
