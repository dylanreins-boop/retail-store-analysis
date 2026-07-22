"use client";

import { useEffect, useMemo, useState } from "react";
import { StoreCard } from "@/components/StoreCard";
import { CompareTable } from "@/components/CompareTable";
import { ListPanel } from "@/components/ListPanel";
import { CATEGORIES } from "@/lib/catalog";
import { newId, useLists, type NamedList } from "@/lib/storage";
import type {
  Channel,
  ListItem,
  ProductWithQuotes,
  Store,
  StoreSearchResult,
} from "@/lib/types";

type Tab = "stores" | "compare" | "lists";

export default function Home() {
  const [zip, setZip] = useState("");
  const [result, setResult] = useState<StoreSearchResult | null>(null);
  const [catalog, setCatalog] = useState<ProductWithQuotes[]>([]);
  const [selectedIds, setSelectedIds] = useState<Set<string>>(new Set());
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const [tab, setTab] = useState<Tab>("stores");
  const [channel, setChannel] = useState<Channel>("instore");
  const [category, setCategory] = useState<string>("All");
  const [search, setSearch] = useState("");

  const { lists, setLists, ready } = useLists();
  const [activeListId, setActiveListId] = useState<string | null>(null);

  // ensure there is always at least one list + an active selection
  useEffect(() => {
    if (!ready) return;
    if (lists.length === 0) {
      const first: NamedList = { id: newId(), name: "My List", items: [] };
      setLists([first]);
      setActiveListId(first.id);
    } else if (!activeListId || !lists.some((l) => l.id === activeListId)) {
      setActiveListId(lists[0].id);
    }
  }, [ready, lists, activeListId]);

  const activeList = lists.find((l) => l.id === activeListId) ?? null;

  async function handleSearch(e?: React.FormEvent) {
    e?.preventDefault();
    if (!/^\d{5}$/.test(zip.trim())) {
      setError("Enter a valid 5-digit ZIP code.");
      return;
    }
    setLoading(true);
    setError(null);
    try {
      const res = await fetch(`/api/stores?zip=${zip.trim()}`);
      const data = await res.json();
      if (!res.ok) throw new Error(data.error ?? "Search failed.");
      const sr = data as StoreSearchResult;
      setResult(sr);
      // pre-select the nearest few stores for an immediate comparison
      setSelectedIds(new Set(sr.stores.slice(0, 4).map((s) => s.id)));

      const catRes = await fetch("/api/catalog", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ stores: sr.stores }),
      });
      const catData = await catRes.json();
      if (!catRes.ok) throw new Error(catData.error ?? "Pricing failed.");
      setCatalog(catData.products as ProductWithQuotes[]);
      setTab("stores");
    } catch (err: any) {
      setError(err.message ?? "Something went wrong.");
      setResult(null);
      setCatalog([]);
    } finally {
      setLoading(false);
    }
  }

  function toggleStore(id: string) {
    setSelectedIds((prev) => {
      const next = new Set(prev);
      next.has(id) ? next.delete(id) : next.add(id);
      return next;
    });
  }

  const selectedStores: Store[] = useMemo(
    () => (result?.stores ?? []).filter((s) => selectedIds.has(s.id)),
    [result, selectedIds]
  );

  const visibleProducts = useMemo(() => {
    let ps = catalog;
    if (category !== "All") ps = ps.filter((p) => p.category === category);
    if (search.trim()) {
      const q = search.toLowerCase();
      ps = ps.filter((p) => p.name.toLowerCase().includes(q));
    }
    return ps;
  }, [catalog, category, search]);

  function updateActiveItems(items: ListItem[]) {
    if (!activeList) return;
    setLists(lists.map((l) => (l.id === activeList.id ? { ...l, items } : l)));
  }

  function addToList(productId: string, storeId: string) {
    if (!activeList) return;
    const existing = activeList.items.find(
      (it) => it.productId === productId && it.assignedStoreId === storeId
    );
    let items: ListItem[];
    if (existing) {
      items = activeList.items.map((it) =>
        it === existing ? { ...it, qty: it.qty + 1 } : it
      );
    } else {
      items = [
        ...activeList.items,
        { productId, qty: 1, assignedStoreId: storeId, channel },
      ];
    }
    setLists(lists.map((l) => (l.id === activeList.id ? { ...l, items } : l)));
  }

  const listCount = activeList?.items.reduce((s, i) => s + i.qty, 0) ?? 0;

  return (
    <main className="mx-auto min-h-screen max-w-6xl px-4 pb-24 pt-8">
      {/* header */}
      <header className="mb-6">
        <h1 className="text-3xl font-bold tracking-tight">
          🛒 Grocery<span className="text-brand-600">Compare</span>
        </h1>
        <p className="mt-1 text-slate-500">
          Find grocery stores by ZIP, compare in-store vs. online prices and deals,
          and split your shopping list across stores.
        </p>
      </header>

      {/* search */}
      <form onSubmit={handleSearch} className="mb-6 flex flex-wrap gap-2">
        <input
          value={zip}
          onChange={(e) => setZip(e.target.value)}
          inputMode="numeric"
          maxLength={5}
          placeholder="Enter ZIP code (e.g. 89101)"
          className="w-56 rounded-lg border border-slate-300 px-4 py-2.5 focus:border-brand-500 focus:outline-none focus:ring-1 focus:ring-brand-500"
        />
        <button
          type="submit"
          disabled={loading}
          className="rounded-lg bg-brand-600 px-5 py-2.5 font-medium text-white hover:bg-brand-700 disabled:opacity-60"
        >
          {loading ? "Searching…" : "Find stores"}
        </button>
      </form>

      {error && (
        <div className="mb-6 rounded-lg border border-rose-200 bg-rose-50 px-4 py-3 text-rose-700">
          {error}
        </div>
      )}

      {result && (
        <>
          <div className="mb-4 flex flex-wrap items-center justify-between gap-2 text-sm text-slate-500">
            <span>
              {result.stores.length} stores near{" "}
              <strong className="text-slate-700">{result.center.place}</strong> ·{" "}
              {selectedStores.length} selected
            </span>
            {result.source === "sample" && (
              <span className="rounded bg-amber-100 px-2 py-0.5 text-xs text-amber-700">
                Showing sample stores (live store data was unavailable)
              </span>
            )}
          </div>

          {/* tabs */}
          <nav className="mb-5 flex gap-1 rounded-lg bg-slate-100 p-1 text-sm">
            {(
              [
                ["stores", `Stores (${result.stores.length})`],
                ["compare", "Compare prices"],
                ["lists", `My list (${listCount})`],
              ] as [Tab, string][]
            ).map(([key, label]) => (
              <button
                key={key}
                onClick={() => setTab(key)}
                className={`flex-1 rounded-md px-3 py-2 font-medium transition ${
                  tab === key
                    ? "bg-white text-slate-900 shadow-sm"
                    : "text-slate-500 hover:text-slate-700"
                }`}
              >
                {label}
              </button>
            ))}
          </nav>

          {/* STORES TAB */}
          {tab === "stores" && (
            <section className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
              {result.stores.map((s) => (
                <StoreCard
                  key={s.id}
                  store={s}
                  selected={selectedIds.has(s.id)}
                  onToggle={toggleStore}
                />
              ))}
            </section>
          )}

          {/* COMPARE TAB */}
          {tab === "compare" && (
            <section>
              <div className="mb-4 flex flex-wrap items-center gap-3">
                <div className="inline-flex rounded-lg bg-slate-100 p-1 text-sm">
                  <button
                    onClick={() => setChannel("instore")}
                    className={`rounded-md px-3 py-1.5 font-medium ${
                      channel === "instore" ? "bg-white shadow-sm" : "text-slate-500"
                    }`}
                  >
                    In-store
                  </button>
                  <button
                    onClick={() => setChannel("online")}
                    className={`rounded-md px-3 py-1.5 font-medium ${
                      channel === "online" ? "bg-white shadow-sm" : "text-slate-500"
                    }`}
                  >
                    Online
                  </button>
                </div>

                <select
                  value={category}
                  onChange={(e) => setCategory(e.target.value)}
                  className="rounded-lg border border-slate-300 px-3 py-2 text-sm"
                >
                  <option value="All">All categories</option>
                  {CATEGORIES.map((c) => (
                    <option key={c} value={c}>
                      {c}
                    </option>
                  ))}
                </select>

                <input
                  value={search}
                  onChange={(e) => setSearch(e.target.value)}
                  placeholder="Search items…"
                  className="flex-1 min-w-[160px] rounded-lg border border-slate-300 px-3 py-2 text-sm"
                />
              </div>

              <p className="mb-2 text-xs text-slate-400">
                Prices shown for <strong>{channel === "online" ? "online" : "in-store"}</strong>.
                Cheapest store per item is highlighted; the small line shows the other
                channel’s price. Deals are already reflected in the price.
              </p>

              <CompareTable
                products={visibleProducts}
                stores={selectedStores}
                channel={channel}
                onAdd={addToList}
              />
            </section>
          )}

          {/* LISTS TAB */}
          {tab === "lists" && activeList && (
            <section>
              <div className="mb-4 flex flex-wrap items-center gap-2">
                <select
                  value={activeList.id}
                  onChange={(e) => setActiveListId(e.target.value)}
                  className="rounded-lg border border-slate-300 px-3 py-2 text-sm"
                >
                  {lists.map((l) => (
                    <option key={l.id} value={l.id}>
                      {l.name} ({l.items.reduce((s, i) => s + i.qty, 0)})
                    </option>
                  ))}
                </select>
                <button
                  onClick={() => {
                    const name = prompt("New list name?", `List ${lists.length + 1}`);
                    if (!name) return;
                    const nl: NamedList = { id: newId(), name, items: [] };
                    setLists([...lists, nl]);
                    setActiveListId(nl.id);
                  }}
                  className="rounded-lg border border-slate-300 px-3 py-2 text-sm hover:bg-slate-50"
                >
                  + New list
                </button>
                {lists.length > 1 && (
                  <button
                    onClick={() => {
                      const remaining = lists.filter((l) => l.id !== activeList.id);
                      setLists(remaining);
                      setActiveListId(remaining[0]?.id ?? null);
                    }}
                    className="rounded-lg border border-slate-300 px-3 py-2 text-sm text-rose-600 hover:bg-rose-50"
                  >
                    Delete list
                  </button>
                )}
                <span className="ml-auto text-xs text-slate-400">
                  Saved in this browser · accounts coming soon
                </span>
              </div>

              <ListPanel
                list={activeList}
                products={catalog}
                stores={selectedStores}
                onChange={updateActiveItems}
              />
            </section>
          )}
        </>
      )}

      {!result && !loading && (
        <div className="rounded-2xl border border-dashed border-slate-300 bg-white p-10 text-center">
          <p className="text-lg font-medium">Start by entering a ZIP code</p>
          <p className="mt-1 text-slate-500">
            Try <button className="font-medium text-brand-600 underline" onClick={() => { setZip("89101"); }}>89101</button>{" "}
            (Las Vegas), 10001 (NYC), or 78701 (Austin).
          </p>
        </div>
      )}
    </main>
  );
}
