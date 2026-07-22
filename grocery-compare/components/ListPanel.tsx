"use client";

import { useMemo } from "react";
import { priceFor } from "@/lib/catalog";
import type { NamedList } from "@/lib/storage";
import type { Channel, ListItem, ProductWithQuotes, Store } from "@/lib/types";

function fmt(n: number): string {
  return `$${n.toFixed(2)}`;
}

// Resolve which store an item belongs to: the user's explicit choice, or the
// cheapest selected store for that item's channel.
function resolveStore(
  item: ListItem,
  product: ProductWithQuotes,
  stores: Store[]
): { store: Store; unit: number } | null {
  if (stores.length === 0) return null;
  const candidates = stores
    .map((s) => {
      const q = product.quotes.find((x) => x.storeId === s.id);
      return q ? { store: s, unit: priceFor(q, item.channel) } : null;
    })
    .filter((x): x is { store: Store; unit: number } => x !== null);
  if (candidates.length === 0) return null;

  if (item.assignedStoreId) {
    const picked = candidates.find((c) => c.store.id === item.assignedStoreId);
    if (picked) return picked;
  }
  return candidates.reduce((a, b) => (b.unit < a.unit ? b : a));
}

export function ListPanel({
  list,
  products,
  stores,
  onChange,
}: {
  list: NamedList;
  products: ProductWithQuotes[];
  stores: Store[];
  onChange: (items: ListItem[]) => void;
}) {
  const productById = useMemo(
    () => Object.fromEntries(products.map((p) => [p.id, p])),
    [products]
  );

  const setItem = (idx: number, patch: Partial<ListItem>) => {
    const next = list.items.map((it, i) => (i === idx ? { ...it, ...patch } : it));
    onChange(next);
  };
  const removeItem = (idx: number) => {
    onChange(list.items.filter((_, i) => i !== idx));
  };

  // group items by resolved store
  const groups = useMemo(() => {
    const map = new Map<string, { store: Store; entries: { item: ListItem; idx: number; unit: number }[] }>();
    list.items.forEach((item, idx) => {
      const product = productById[item.productId];
      if (!product) return;
      const resolved = resolveStore(item, product, stores);
      if (!resolved) return;
      const g = map.get(resolved.store.id) ?? { store: resolved.store, entries: [] };
      g.entries.push({ item, idx, unit: resolved.unit });
      map.set(resolved.store.id, g);
    });
    return Array.from(map.values());
  }, [list.items, productById, stores]);

  const grandTotal = groups.reduce(
    (sum, g) => sum + g.entries.reduce((s, e) => s + e.unit * e.item.qty, 0),
    0
  );

  if (list.items.length === 0) {
    return (
      <p className="rounded-lg border border-dashed border-slate-300 p-6 text-center text-slate-500">
        This list is empty. Add items from the <strong>Compare</strong> tab.
      </p>
    );
  }

  if (stores.length === 0) {
    return (
      <p className="rounded-lg border border-dashed border-slate-300 p-6 text-center text-slate-500">
        Select stores to price out this list.
      </p>
    );
  }

  return (
    <div className="space-y-4">
      {groups.map((g) => {
        const subtotal = g.entries.reduce((s, e) => s + e.unit * e.item.qty, 0);
        return (
          <div key={g.store.id} className="rounded-xl border border-slate-200 bg-white">
            <div className="flex flex-wrap items-center justify-between gap-2 border-b border-slate-100 px-4 py-3">
              <div>
                <h3 className="font-semibold">{g.store.name}</h3>
                <p className="text-xs text-slate-400">
                  {g.store.distanceMi} mi · {g.entries.length} item
                  {g.entries.length > 1 ? "s" : ""}
                </p>
              </div>
              <div className="flex items-center gap-3">
                {g.store.hasDriveUp && g.store.driveUpUrl && (
                  <a
                    href={g.store.driveUpUrl}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="rounded-full bg-blue-50 px-3 py-1 text-xs font-medium text-blue-700 hover:bg-blue-100"
                  >
                    🚗 Set up drive-up
                  </a>
                )}
                <span className="font-semibold">{fmt(subtotal)}</span>
              </div>
            </div>

            <ul className="divide-y divide-slate-100">
              {g.entries.map((e) => {
                const product = productById[e.item.productId];
                return (
                  <li
                    key={e.idx}
                    className="flex flex-wrap items-center gap-3 px-4 py-2.5 text-sm"
                  >
                    <span className="text-lg" aria-hidden>
                      {product.image}
                    </span>
                    <span className="min-w-0 flex-1 font-medium">{product.name}</span>

                    {/* qty stepper */}
                    <div className="flex items-center rounded-lg border border-slate-200">
                      <button
                        className="px-2 text-slate-500 hover:text-slate-800"
                        onClick={() => setItem(e.idx, { qty: Math.max(1, e.item.qty - 1) })}
                        aria-label="decrease quantity"
                      >
                        −
                      </button>
                      <span className="w-6 text-center">{e.item.qty}</span>
                      <button
                        className="px-2 text-slate-500 hover:text-slate-800"
                        onClick={() => setItem(e.idx, { qty: e.item.qty + 1 })}
                        aria-label="increase quantity"
                      >
                        +
                      </button>
                    </div>

                    {/* channel toggle */}
                    <select
                      value={e.item.channel}
                      onChange={(ev) =>
                        setItem(e.idx, { channel: ev.target.value as Channel })
                      }
                      className="rounded-lg border border-slate-200 px-2 py-1 text-xs"
                    >
                      <option value="instore">In-store</option>
                      <option value="online">Online</option>
                    </select>

                    {/* move to another store */}
                    <select
                      value={e.item.assignedStoreId ?? "auto"}
                      onChange={(ev) =>
                        setItem(e.idx, {
                          assignedStoreId:
                            ev.target.value === "auto" ? null : ev.target.value,
                        })
                      }
                      className="rounded-lg border border-slate-200 px-2 py-1 text-xs"
                      title="Assign to a store"
                    >
                      <option value="auto">Cheapest (auto)</option>
                      {stores.map((s) => (
                        <option key={s.id} value={s.id}>
                          {s.name}
                        </option>
                      ))}
                    </select>

                    <span className="w-16 text-right font-medium">
                      {fmt(e.unit * e.item.qty)}
                    </span>
                    <button
                      onClick={() => removeItem(e.idx)}
                      className="text-slate-300 hover:text-rose-500"
                      aria-label="remove item"
                    >
                      ✕
                    </button>
                  </li>
                );
              })}
            </ul>
          </div>
        );
      })}

      <div className="flex items-center justify-between rounded-xl bg-slate-900 px-4 py-3 text-white">
        <span className="font-medium">Estimated total ({groups.length} store{groups.length > 1 ? "s" : ""})</span>
        <span className="text-lg font-bold">{fmt(grandTotal)}</span>
      </div>
    </div>
  );
}
