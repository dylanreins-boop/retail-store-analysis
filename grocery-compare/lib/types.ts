// Shared types for the grocery comparison app.

export interface Store {
  id: string;
  name: string;
  brand: string; // normalized brand key, e.g. "walmart", used for pricing + drive-up lookup
  address: string;
  lat: number;
  lng: number;
  distanceMi: number; // straight-line distance from the searched ZIP centroid
  hasDriveUp: boolean;
  driveUpUrl: string | null;
  onlineShopUrl: string | null;
  website: string | null;
  // Which pricing source can quote this store. "sample" = generated data;
  // "kroger" = live Kroger Products API (real prices).
  pricingSource: "sample" | "kroger";
  // Kroger location id, present only when pricingSource === "kroger". Used to
  // fetch per-store prices from the Kroger Products API.
  krogerLocationId?: string;
}

export interface StoreSearchResult {
  zip: string;
  center: { lat: number; lng: number; place: string };
  radiusMi: number;
  source: "overpass" | "sample";
  stores: Store[];
}

export type Channel = "instore" | "online";

export interface Deal {
  label: string; // e.g. "2 for $5", "20% off"
  savingsPct: number; // approximate discount already reflected in the price
}

export interface PriceQuote {
  storeId: string;
  brand: string;
  inStorePrice: number;
  onlinePrice: number;
  deal: Deal | null;
}

export interface Product {
  id: string;
  name: string;
  category: string;
  unit: string; // e.g. "gal", "dozen", "lb"
  basePrice: number; // reference price before per-store adjustment
  image: string; // emoji used as a lightweight icon
}

export interface ProductWithQuotes extends Product {
  quotes: PriceQuote[];
}

export interface CatalogResponse {
  products: ProductWithQuotes[];
}

// A single line on the user's shopping list. Persisted in localStorage.
export interface ListItem {
  productId: string;
  qty: number;
  // Store the user has assigned this item to. If null, the app auto-assigns
  // to whichever in-scope store is cheapest for the chosen channel.
  assignedStoreId: string | null;
  channel: Channel;
}
