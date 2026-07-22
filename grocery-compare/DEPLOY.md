# Deploying GroceryCompare & turning on live prices

Two independent things: **(A)** put the app online so people can use it, and
**(B)** feed it real prices. Do A first — it works today on sample data.

---

## A. Go live on Vercel (~15 min, free)

Vercel is the native host for Next.js.

1. **Push to GitHub** (already done — the app lives in `grocery-compare/`).
2. Go to <https://vercel.com>, sign in with GitHub, **Add New → Project**, and
   import this repository.
3. In the import screen set **Root Directory = `grocery-compare`** (important —
   the app is in a subfolder, not the repo root). Vercel auto-detects Next.js;
   leave build/output settings default.
4. Click **Deploy**. In ~1 minute you get a public URL like
   `https://grocery-compare-xyz.vercel.app`. Share it — anyone can use it.
5. **Custom domain (optional):** Project → Settings → Domains → add your domain
   and follow the DNS instructions.

Every push to your branch redeploys automatically.

> Free tier limits (Hobby) are fine for testing and light real use. If you
> monetize, Vercel requires the Pro plan.

---

## B. Turn on real, live prices

Prices update automatically because the app calls the source **at request
time** — there is nothing to sync. You just choose which real source(s) to
enable. See `README.md` → "How the data works" for the full landscape.

### B1. Kroger family — REAL, FREE (do this first)

Covers Kroger, Ralphs, Fry's, King Soopers, **Smith's**, Fred Meyer, QFC,
Dillons, and more.

1. Register a free app at <https://developer.kroger.com> (create an app, note
   the **Client ID** and **Client Secret**).
2. **Locally:** copy `.env.example` to `.env.local` and fill in:
   ```
   KROGER_CLIENT_ID=your_client_id
   KROGER_CLIENT_SECRET=your_client_secret
   ```
   Run `npm run dev` and search a ZIP with a Kroger-family store (e.g. a Smith's
   ZIP in Las Vegas). Those stores show a **"✓ Live prices"** badge and real
   per-store prices/sales.
3. **On Vercel:** Project → Settings → **Environment Variables** → add the same
   two variables → **Redeploy**.

No key set = the app quietly uses sample prices, so it never breaks.

### B2. Walmart / Target / Amazon — paid managed scrapers (later)

There is no free official API for these. Use a managed-scraper API — you call
*their* live endpoint, they own the scraping:

- **SerpApi** — <https://serpapi.com/walmart-product-api>
- **Unwrangle** — <https://docs.unwrangle.com/walmart-product-data-api/>

To add one: implement a provider like `lib/pricing/kroger.ts` (discover +
price), read its key from env, and register it in `lib/pricing/index.ts`. The
UI needs no changes.

> ⚠️ Don't build your own scrapers against major retailers for a public app —
> it violates their Terms of Service, breaks constantly against bot-detection,
> and creates legal exposure. Let a managed provider own that.

---

## C. Caching (do this before real traffic)

Live pricing APIs are rate-limited (and paid ones cost per call), so responses
are cached in `lib/pricing/cache.ts`. That cache is **in-memory**, which is
per-instance — fine for one server, but on Vercel's serverless functions each
cold start is empty. Before real traffic, swap it for a shared cache:

- **Upstash Redis** (<https://upstash.com>, free tier) — keep the same
  `cacheGet` / `cacheSet` shape, back it with Redis.

---

## D. Accounts + saved lists (next milestone)

Lists currently save in the browser (`localStorage`, in `lib/storage.ts`). To
make them follow users across devices:

1. **Auth** — add [Auth.js / NextAuth](https://authjs.dev) (email link or
   Google sign-in).
2. **Database** — a free Postgres from [Supabase](https://supabase.com),
   [Neon](https://neon.tech), or Vercel Postgres; store users + lists.
3. Replace the read/write helpers in `lib/storage.ts` with user-scoped API
   calls. The `ListItem` shape stays the same, so the UI is untouched.
4. Add a privacy policy + terms once you collect emails.
