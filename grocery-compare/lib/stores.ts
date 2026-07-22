// Store discovery: ZIP -> centroid -> nearby grocery stores.
//
// Uses two free, no-key sources:
//   1. Zippopotam.us       ZIP  -> lat/lng
//   2. OpenStreetMap Overpass  lat/lng -> supermarkets/grocery within a radius
//
// Both calls fall back gracefully to bundled sample data so the app is always
// testable offline / when a public API is rate-limited.
//
// >>> Real pricing note: store *discovery* here is real. Store *prices*
//     (lib/catalog.ts) are generated sample data — swap that layer for a real
//     pricing API/feed when one is available.

import { resolveBrand, type BrandConfig } from "./driveup";
import type { Store, StoreSearchResult } from "./types";

const OVERPASS_ENDPOINT = "https://overpass-api.de/api/interpreter";
const DEFAULT_RADIUS_MI = 6;
const MI_PER_M = 0.000621371;

interface LatLng {
  lat: number;
  lng: number;
  place: string;
}

// A few hardcoded ZIP centroids so geocoding works even if Zippopotam is down.
const FALLBACK_ZIPS: Record<string, LatLng> = {
  "89101": { lat: 36.1716, lng: -115.1265, place: "Las Vegas, NV" },
  "89109": { lat: 36.1215, lng: -115.1705, place: "Las Vegas, NV (Strip)" },
  "89117": { lat: 36.1447, lng: -115.2879, place: "Las Vegas, NV" },
  "89052": { lat: 36.0019, lng: -115.1175, place: "Henderson, NV" },
  "90001": { lat: 33.9731, lng: -118.2479, place: "Los Angeles, CA" },
  "10001": { lat: 40.7506, lng: -73.9972, place: "New York, NY" },
  "60601": { lat: 41.8858, lng: -87.6229, place: "Chicago, IL" },
  "78701": { lat: 30.2711, lng: -97.7437, place: "Austin, TX" },
};

export function haversineMi(
  a: { lat: number; lng: number },
  b: { lat: number; lng: number }
): number {
  const R = 3958.8; // Earth radius in miles
  const dLat = ((b.lat - a.lat) * Math.PI) / 180;
  const dLng = ((b.lng - a.lng) * Math.PI) / 180;
  const lat1 = (a.lat * Math.PI) / 180;
  const lat2 = (b.lat * Math.PI) / 180;
  const h =
    Math.sin(dLat / 2) ** 2 +
    Math.cos(lat1) * Math.cos(lat2) * Math.sin(dLng / 2) ** 2;
  return 2 * R * Math.asin(Math.sqrt(h));
}

export function isValidZip(zip: string): boolean {
  return /^\d{5}$/.test(zip.trim());
}

async function geocodeZip(zip: string): Promise<LatLng | null> {
  try {
    const res = await fetch(`https://api.zippopotam.us/us/${zip}`, {
      // don't let a slow public API hang the request forever
      signal: AbortSignal.timeout(6000),
    });
    if (!res.ok) throw new Error(`zippopotam ${res.status}`);
    const data: any = await res.json();
    const p = data.places?.[0];
    if (!p) throw new Error("no place");
    return {
      lat: parseFloat(p.latitude),
      lng: parseFloat(p.longitude),
      place: `${p["place name"]}, ${p["state abbreviation"]}`,
    };
  } catch {
    return FALLBACK_ZIPS[zip] ?? null;
  }
}

interface OverpassElement {
  type: string;
  id: number;
  lat?: number;
  lon?: number;
  center?: { lat: number; lon: number };
  tags?: Record<string, string>;
}

function buildStore(el: OverpassElement, center: LatLng): Store | null {
  const tags = el.tags ?? {};
  const lat = el.lat ?? el.center?.lat;
  const lng = el.lon ?? el.center?.lon;
  if (lat == null || lng == null) return null;

  const name = tags.name ?? tags.brand ?? "Grocery Store";
  const brand: BrandConfig = resolveBrand(name, tags.brand);

  const addrParts = [
    [tags["addr:housenumber"], tags["addr:street"]].filter(Boolean).join(" "),
    tags["addr:city"],
    tags["addr:state"],
    tags["addr:postcode"],
  ].filter(Boolean);
  const address = addrParts.length ? addrParts.join(", ") : "Address unavailable";

  return {
    id: `osm-${el.type}-${el.id}`,
    name,
    brand: brand.key,
    address,
    lat,
    lng,
    distanceMi: Math.round(haversineMi(center, { lat, lng }) * 10) / 10,
    hasDriveUp: brand.hasDriveUp,
    driveUpUrl: brand.driveUpUrl,
    onlineShopUrl: brand.onlineShopUrl,
    website: tags.website ?? brand.website,
    pricingSource: "sample",
  };
}

async function fetchOverpass(center: LatLng, radiusMi: number): Promise<Store[]> {
  const radiusM = Math.round(radiusMi / MI_PER_M);
  const q = `
    [out:json][timeout:25];
    (
      node["shop"="supermarket"](around:${radiusM},${center.lat},${center.lng});
      way["shop"="supermarket"](around:${radiusM},${center.lat},${center.lng});
      node["shop"="grocery"](around:${radiusM},${center.lat},${center.lng});
      way["shop"="grocery"](around:${radiusM},${center.lat},${center.lng});
    );
    out center tags;`;

  const res = await fetch(OVERPASS_ENDPOINT, {
    method: "POST",
    headers: { "Content-Type": "application/x-www-form-urlencoded" },
    body: `data=${encodeURIComponent(q)}`,
    signal: AbortSignal.timeout(25000),
  });
  if (!res.ok) throw new Error(`overpass ${res.status}`);
  const data: { elements: OverpassElement[] } = await res.json();

  const stores = data.elements
    .map((el) => buildStore(el, center))
    .filter((s): s is Store => s !== null)
    // OSM often has unnamed corner stores; keep only ones with a real name
    .filter((s) => s.name !== "Grocery Store" || s.address !== "Address unavailable");

  // de-dupe by name+rounded location (nodes + ways can overlap)
  const seen = new Set<string>();
  const deduped = stores.filter((s) => {
    const key = `${s.name}|${s.lat.toFixed(3)}|${s.lng.toFixed(3)}`;
    if (seen.has(key)) return false;
    seen.add(key);
    return true;
  });

  return deduped.sort((a, b) => a.distanceMi - b.distanceMi).slice(0, 20);
}

// Bundled sample stores so the app demos without any network access.
function sampleStores(center: LatLng): Store[] {
  const seeds: Array<{ name: string; dLat: number; dLng: number; addr: string }> = [
    { name: "Walmart Supercenter", dLat: 0.012, dLng: 0.02, addr: "Main St" },
    { name: "Target", dLat: -0.018, dLng: 0.011, addr: "Center Ave" },
    { name: "Smith's Food & Drug", dLat: 0.021, dLng: -0.015, addr: "Sahara Ave" },
    { name: "Albertsons", dLat: -0.009, dLng: -0.024, addr: "Charleston Blvd" },
    { name: "Whole Foods Market", dLat: 0.028, dLng: 0.03, addr: "Rainbow Blvd" },
    { name: "Sprouts Farmers Market", dLat: -0.031, dLng: 0.017, addr: "Flamingo Rd" },
    { name: "ALDI", dLat: 0.006, dLng: -0.033, addr: "Decatur Blvd" },
    { name: "Trader Joe's", dLat: -0.022, dLng: -0.008, addr: "Fort Apache Rd" },
  ];
  return seeds
    .map((s, i) => {
      const lat = center.lat + s.dLat;
      const lng = center.lng + s.dLng;
      const brand = resolveBrand(s.name);
      return {
        id: `sample-${i}`,
        name: s.name,
        brand: brand.key,
        address: `${s.addr}, ${center.place}`,
        lat,
        lng,
        distanceMi: Math.round(haversineMi(center, { lat, lng }) * 10) / 10,
        hasDriveUp: brand.hasDriveUp,
        driveUpUrl: brand.driveUpUrl,
        onlineShopUrl: brand.onlineShopUrl,
        website: brand.website,
        pricingSource: "sample",
      } as Store;
    })
    .sort((a, b) => a.distanceMi - b.distanceMi);
}

export async function findStores(
  zip: string,
  radiusMi = DEFAULT_RADIUS_MI
): Promise<StoreSearchResult | null> {
  const center = await geocodeZip(zip);
  if (!center) return null;

  let stores: Store[] = [];
  let source: "overpass" | "sample" = "overpass";
  try {
    stores = await fetchOverpass(center, radiusMi);
  } catch {
    stores = [];
  }
  if (stores.length === 0) {
    stores = sampleStores(center);
    source = "sample";
  }

  return { zip, center, radiusMi, source, stores };
}
