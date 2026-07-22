// Brand configuration: how to normalize an OSM store name to a brand key,
// and per-brand drive-up / curbside pickup + online shopping links.
//
// Drive-up URLs point at each chain's real pickup-setup / account page so a
// shopper can go schedule a curbside/drive-up order for that store.

export interface BrandConfig {
  key: string;
  label: string;
  // substrings (lowercased) that identify this brand in an OSM store name/brand tag
  match: string[];
  hasDriveUp: boolean;
  driveUpUrl: string | null;
  onlineShopUrl: string | null;
  website: string | null;
  // relative price positioning used by the sample pricing engine (1.0 = average)
  priceIndex: number;
  // online price vs in-store: >1 means online costs more (delivery/markup), <1 cheaper
  onlineIndex: number;
}

export const BRANDS: BrandConfig[] = [
  {
    key: "walmart",
    label: "Walmart",
    match: ["walmart"],
    hasDriveUp: true,
    driveUpUrl: "https://www.walmart.com/grocery/",
    onlineShopUrl: "https://www.walmart.com/grocery/",
    website: "https://www.walmart.com",
    priceIndex: 0.9,
    onlineIndex: 1.0,
  },
  {
    key: "target",
    label: "Target",
    match: ["target"],
    hasDriveUp: true,
    driveUpUrl: "https://www.target.com/drive-up-order-pickup",
    onlineShopUrl: "https://www.target.com/c/grocery/-/N-5xt1a",
    website: "https://www.target.com",
    priceIndex: 1.02,
    onlineIndex: 1.0,
  },
  {
    key: "kroger",
    label: "Kroger",
    match: ["kroger"],
    hasDriveUp: true,
    driveUpUrl: "https://www.kroger.com/i/ways-to-shop/pickup",
    onlineShopUrl: "https://www.kroger.com",
    website: "https://www.kroger.com",
    priceIndex: 1.0,
    onlineIndex: 1.03,
  },
  {
    key: "smiths",
    label: "Smith's (Kroger)",
    match: ["smith's", "smiths", "smith’s"],
    hasDriveUp: true,
    driveUpUrl: "https://www.smithsfoodanddrug.com/i/ways-to-shop/pickup",
    onlineShopUrl: "https://www.smithsfoodanddrug.com",
    website: "https://www.smithsfoodanddrug.com",
    priceIndex: 1.0,
    onlineIndex: 1.03,
  },
  {
    key: "safeway",
    label: "Safeway / Albertsons",
    match: ["safeway", "albertsons", "vons"],
    hasDriveUp: true,
    driveUpUrl: "https://www.safeway.com/shop/pickup.html",
    onlineShopUrl: "https://www.safeway.com",
    website: "https://www.safeway.com",
    priceIndex: 1.05,
    onlineIndex: 1.04,
  },
  {
    key: "wholefoods",
    label: "Whole Foods Market",
    match: ["whole foods"],
    hasDriveUp: true,
    driveUpUrl: "https://www.amazon.com/wholefoodsmarket",
    onlineShopUrl: "https://www.amazon.com/wholefoodsmarket",
    website: "https://www.wholefoodsmarket.com",
    priceIndex: 1.28,
    onlineIndex: 1.05,
  },
  {
    key: "sprouts",
    label: "Sprouts Farmers Market",
    match: ["sprouts"],
    hasDriveUp: true,
    driveUpUrl: "https://www.sprouts.com/shop-online/",
    onlineShopUrl: "https://www.sprouts.com/shop-online/",
    website: "https://www.sprouts.com",
    priceIndex: 1.12,
    onlineIndex: 1.08,
  },
  {
    key: "aldi",
    label: "ALDI",
    match: ["aldi"],
    hasDriveUp: true,
    driveUpUrl: "https://www.aldi.us/grocery-delivery/curbside-grocery-pickup/",
    onlineShopUrl: "https://www.aldi.us/grocery-delivery/",
    website: "https://www.aldi.us",
    priceIndex: 0.82,
    onlineIndex: 1.12,
  },
  {
    key: "costco",
    label: "Costco",
    match: ["costco"],
    hasDriveUp: false,
    driveUpUrl: null,
    onlineShopUrl: "https://www.costco.com/grocery-household.html",
    website: "https://www.costco.com",
    priceIndex: 0.88,
    onlineIndex: 1.1,
  },
  {
    key: "traderjoes",
    label: "Trader Joe's",
    match: ["trader joe"],
    hasDriveUp: false,
    driveUpUrl: null,
    onlineShopUrl: null,
    website: "https://www.traderjoes.com",
    priceIndex: 0.95,
    onlineIndex: 1.0,
  },
  {
    key: "winco",
    label: "WinCo Foods",
    match: ["winco"],
    hasDriveUp: false,
    driveUpUrl: null,
    onlineShopUrl: null,
    website: "https://www.wincofoods.com",
    priceIndex: 0.85,
    onlineIndex: 1.0,
  },
];

const DEFAULT_BRAND: BrandConfig = {
  key: "generic",
  label: "Local Grocery",
  match: [],
  hasDriveUp: false,
  driveUpUrl: null,
  onlineShopUrl: null,
  website: null,
  priceIndex: 1.0,
  onlineIndex: 1.02,
};

/** Match an OSM store name / brand tag to a known brand config. */
export function resolveBrand(name: string | undefined, brandTag?: string): BrandConfig {
  const haystack = `${name ?? ""} ${brandTag ?? ""}`.toLowerCase();
  for (const b of BRANDS) {
    if (b.match.some((m) => haystack.includes(m))) return b;
  }
  return DEFAULT_BRAND;
}
