// Product catalog + pricing engine.
//
// IMPORTANT: prices here are generated SAMPLE data, not live retail prices.
// There is no free, legal, real-time grocery pricing API, so this module
// produces realistic, *deterministic* prices per (store, product) that are
// stable across reloads. It is deliberately isolated behind quoteFor() /
// buildCatalog() so it can be replaced by a real pricing feed later without
// touching the UI or the store-discovery code.

import { BRANDS, resolveBrand } from "./driveup";
import type { Deal, PriceQuote, Product, ProductWithQuotes, Store } from "./types";

export const PRODUCTS: Product[] = [
  { id: "milk", name: "Whole Milk", category: "Dairy & Eggs", unit: "gal", basePrice: 3.79, image: "🥛" },
  { id: "eggs", name: "Large Eggs", category: "Dairy & Eggs", unit: "dozen", basePrice: 3.29, image: "🥚" },
  { id: "butter", name: "Butter", category: "Dairy & Eggs", unit: "lb", basePrice: 4.49, image: "🧈" },
  { id: "cheese", name: "Cheddar Cheese", category: "Dairy & Eggs", unit: "8 oz", basePrice: 3.99, image: "🧀" },
  { id: "bread", name: "Whole Wheat Bread", category: "Bakery", unit: "loaf", basePrice: 2.99, image: "🍞" },
  { id: "bagels", name: "Bagels", category: "Bakery", unit: "6 ct", basePrice: 3.49, image: "🥯" },
  { id: "bananas", name: "Bananas", category: "Produce", unit: "lb", basePrice: 0.59, image: "🍌" },
  { id: "apples", name: "Gala Apples", category: "Produce", unit: "lb", basePrice: 1.79, image: "🍎" },
  { id: "spinach", name: "Baby Spinach", category: "Produce", unit: "5 oz", basePrice: 2.99, image: "🥬" },
  { id: "tomatoes", name: "Roma Tomatoes", category: "Produce", unit: "lb", basePrice: 1.49, image: "🍅" },
  { id: "avocado", name: "Avocado", category: "Produce", unit: "each", basePrice: 1.25, image: "🥑" },
  { id: "chicken", name: "Chicken Breast", category: "Meat & Seafood", unit: "lb", basePrice: 4.29, image: "🍗" },
  { id: "beef", name: "Ground Beef 80/20", category: "Meat & Seafood", unit: "lb", basePrice: 5.49, image: "🥩" },
  { id: "salmon", name: "Atlantic Salmon", category: "Meat & Seafood", unit: "lb", basePrice: 9.99, image: "🐟" },
  { id: "bacon", name: "Bacon", category: "Meat & Seafood", unit: "12 oz", basePrice: 5.99, image: "🥓" },
  { id: "rice", name: "White Rice", category: "Pantry", unit: "5 lb", basePrice: 6.49, image: "🍚" },
  { id: "pasta", name: "Spaghetti", category: "Pantry", unit: "16 oz", basePrice: 1.49, image: "🍝" },
  { id: "cereal", name: "Breakfast Cereal", category: "Pantry", unit: "18 oz", basePrice: 4.29, image: "🥣" },
  { id: "peanutbutter", name: "Peanut Butter", category: "Pantry", unit: "16 oz", basePrice: 3.49, image: "🥜" },
  { id: "coffee", name: "Ground Coffee", category: "Pantry", unit: "12 oz", basePrice: 7.99, image: "☕" },
  { id: "oliveoil", name: "Olive Oil", category: "Pantry", unit: "17 oz", basePrice: 8.49, image: "🫒" },
  { id: "orangejuice", name: "Orange Juice", category: "Beverages", unit: "52 oz", basePrice: 4.29, image: "🧃" },
  { id: "soda", name: "Cola 12-pack", category: "Beverages", unit: "12 ct", basePrice: 6.99, image: "🥤" },
  { id: "water", name: "Bottled Water 24-pack", category: "Beverages", unit: "24 ct", basePrice: 4.49, image: "💧" },
  { id: "chips", name: "Potato Chips", category: "Snacks", unit: "8 oz", basePrice: 3.99, image: "🥔" },
  { id: "icecream", name: "Ice Cream", category: "Frozen", unit: "48 oz", basePrice: 5.49, image: "🍨" },
  { id: "pizza", name: "Frozen Pizza", category: "Frozen", unit: "each", basePrice: 6.49, image: "🍕" },
  { id: "papertowels", name: "Paper Towels", category: "Household", unit: "6 rolls", basePrice: 9.99, image: "🧻" },
  { id: "dishsoap", name: "Dish Soap", category: "Household", unit: "16 oz", basePrice: 3.29, image: "🧼" },
  { id: "eggsub", name: "Almond Milk", category: "Dairy & Eggs", unit: "64 oz", basePrice: 3.99, image: "🥛" },
];

export const CATEGORIES: string[] = Array.from(new Set(PRODUCTS.map((p) => p.category)));

// Small deterministic hash so the same (store, product) always yields the same
// pseudo-random adjustment — prices don't jump around between page loads.
function hash(str: string): number {
  let h = 2166136261;
  for (let i = 0; i < str.length; i++) {
    h ^= str.charCodeAt(i);
    h = Math.imul(h, 16777619);
  }
  return (h >>> 0) / 4294967295; // 0..1
}

function round99(n: number): number {
  // snap to the nearest dime with a realistic ".x9" ending, e.g. 3.39, 3.49,
  // 3.59 — keeps prices believable while preserving enough spread that stores
  // actually differ (a 4-bucket snap made too many stores tie).
  const dime = Math.round(n * 10) / 10;
  return Math.max(0.19, Math.round((dime - 0.01) * 100) / 100);
}

const DEAL_TEMPLATES: Array<{ label: string; savingsPct: number }> = [
  { label: "2 for $5", savingsPct: 0.15 },
  { label: "Buy 1 Get 1 50% off", savingsPct: 0.25 },
  { label: "20% off w/ store card", savingsPct: 0.2 },
  { label: "Weekly special", savingsPct: 0.12 },
  { label: "Digital coupon", savingsPct: 0.1 },
];

export function quoteFor(store: Store, product: Product): PriceQuote {
  const brand = resolveBrand(store.name) ?? BRANDS[0];
  const seed = hash(`${brand.key}:${product.id}`);
  const seed2 = hash(`${store.id}:${product.id}`);

  // base adjustment: brand positioning +/- small per-store/product noise
  const noise = 0.9 + seed * 0.2; // 0.90..1.10
  const microNoise = 0.98 + seed2 * 0.04; // 0.98..1.02
  const raw = product.basePrice * brand.priceIndex * noise * microNoise;
  const inStorePrice = Math.max(0.29, round99(raw));

  // online channel differs from in-store by the brand's online index
  const onlineRaw = inStorePrice * brand.onlineIndex * (0.99 + seed2 * 0.02);
  const onlinePrice = Math.max(0.29, round99(onlineRaw));

  // roughly 22% of (store, product) pairs carry a deal
  let deal: Deal | null = null;
  if (hash(`deal:${store.id}:${product.id}`) > 0.78) {
    const t = DEAL_TEMPLATES[Math.floor(seed2 * DEAL_TEMPLATES.length) % DEAL_TEMPLATES.length];
    deal = { label: t.label, savingsPct: t.savingsPct };
  }

  return { storeId: store.id, brand: brand.key, inStorePrice, onlinePrice, deal };
}

export function priceFor(quote: PriceQuote, channel: "instore" | "online"): number {
  const base = channel === "online" ? quote.onlinePrice : quote.inStorePrice;
  // a deal discount applies to the shelf price
  return quote.deal ? Math.max(0.29, round99(base * (1 - quote.deal.savingsPct))) : base;
}

export function buildCatalog(stores: Store[]): ProductWithQuotes[] {
  return PRODUCTS.map((p) => ({
    ...p,
    quotes: stores.map((s) => quoteFor(s, p)),
  }));
}
