# 🛒 GroceryCompare

A web app to **find grocery stores by ZIP code and compare their prices,
deals, and online-vs-in-store pricing** — then build shopping lists that are
automatically split across stores.

> Built with Next.js 14 (App Router) + TypeScript + Tailwind CSS.

## Features

- **Store discovery by ZIP** — enter a 5-digit ZIP; the app geocodes it and
  pulls nearby supermarkets/grocery stores from OpenStreetMap (Overpass API,
  the same free source the parent repo uses). No API keys required. Falls back
  to bundled sample stores if the public API is unreachable, so it always demos.
- **Price & deal comparison** — a side-by-side table of ~30 common grocery
  items across the stores you select, with the cheapest store per item
  highlighted and active deals shown as badges.
- **Online vs. in-store** — toggle the whole table between in-store and online
  pricing; each cell also shows the other channel's price with an up/down arrow.
- **Shopping lists split by store** — add items to a list; the app groups them
  under whichever selected store is cheapest (or move an item to a specific
  store manually). Per-store subtotals + an estimated grand total.
- **Drive-up / curbside links** — stores that support drive-up get a
  **"Set up drive-up"** link straight to that chain's pickup page; others get a
  **"Shop online"** or website link.
- **Multiple lists** — create/rename/delete separate lists (e.g. "Weekly",
  "Costco run").

## Accounts

Account sign-up is **intentionally not built yet** (per request — left out
"till we are done testing"). Lists are saved in the browser via `localStorage`.
The persistence layer is isolated in `lib/storage.ts`; when accounts are added,
swap those read/write helpers for user-scoped API calls — the data shapes stay
the same.

## Run it

```bash
cd grocery-compare
npm install
npm run dev
# open http://localhost:3000
```

Try ZIP **89101** (Las Vegas), **10001** (NYC), or **78701** (Austin).

## Going live + real prices

See **[DEPLOY.md](DEPLOY.md)** for the full walkthrough:

- **Deploy to Vercel** (~15 min, free) — root directory `grocery-compare`.
- **Turn on real Kroger-family prices** (free) — register at
  [developer.kroger.com](https://developer.kroger.com) and set
  `KROGER_CLIENT_ID` / `KROGER_CLIENT_SECRET` (see `.env.example`). Kroger,
  Ralphs, Fry's, King Soopers, **Smith's**, Fred Meyer, QFC, etc. then show a
  **"✓ Live prices"** badge with real per-store prices — updated live on every
  request. No keys set = sample prices, so it never breaks.
- Walmart/Target need a paid managed-scraper API (SerpApi/Unwrangle); don't
  self-scrape a public app.

## How the data works

| Layer | Source | Real or sample? |
|---|---|---|
| ZIP → lat/lng | [Zippopotam.us](https://api.zippopotam.us) (free) | **Real** (with fallback table) |
| Nearby stores | [OSM Overpass API](https://overpass-api.de) | **Real** (with sample fallback) |
| Prices / deals | `lib/catalog.ts` pricing engine | **Sample** — deterministic, realistic |
| Drive-up / online links | `lib/driveup.ts` brand config | **Real** chain pickup URLs |

> **Why prices are sample data:** there is no free, legal real-time grocery
> pricing API. Prices are generated per (store, product) deterministically so
> they're stable and realistic for testing. The pricing engine is isolated
> behind the `/api/catalog` route so a real pricing feed can replace it without
> touching the UI.

## Project layout

```
grocery-compare/
├── app/
│   ├── page.tsx            main UI (search, tabs, state)
│   ├── layout.tsx          root layout + metadata
│   └── api/
│       ├── stores/route.ts ZIP -> nearby stores
│       └── catalog/route.ts stores -> priced catalog  (pricing seam)
├── components/
│   ├── StoreCard.tsx       store tile w/ drive-up + online links
│   ├── CompareTable.tsx    price comparison grid
│   └── ListPanel.tsx       shopping list grouped by store
├── lib/
│   ├── stores.ts           geocoding + Overpass + fallback
│   ├── catalog.ts          product catalog + pricing engine
│   ├── driveup.ts          brand config (drive-up/online URLs, price index)
│   ├── storage.ts          localStorage lists (account stub)
│   └── types.ts            shared types
```

## Next steps

- User accounts + server-side list sync (replace `lib/storage.ts`).
- Real pricing integration behind `/api/catalog`.
- Map view of nearby stores.
- Total-basket optimizer ("cheapest way to buy this whole list across N stops").
