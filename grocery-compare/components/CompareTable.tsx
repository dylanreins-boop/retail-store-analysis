"use client";

import { useMemo } from "react";
import { priceFor } from "@/lib/catalog";
import type { Channel, ProductWithQuotes, Store } from "@/lib/types";

function fmt(n: number): string {
  return `$${n.toFixed(2)}`;
}

export function CompareTable({
  products,
  stores,
  channel,
  onAdd,
}: {
  products: ProductWithQuotes[];
  stores: Store[];
  channel: Channel;
  onAdd: (productId: string, storeId: string) => void;
}) {
  const storeById = useMemo(
    () => Object.fromEntries(stores.map((s) => [s.id, s])),
    [stores]
  );

  if (stores.length === 0) {
    return (
      <p className="rounded-lg border border-dashed border-slate-300 p-6 text-center text-slate-500">
        Select one or more stores on the <strong>Stores</strong> tab to compare prices.
      </p>
    );
  }

  return (
    <div className="scroll-thin overflow-x-auto rounded-xl border border-slate-200 bg-white">
      <table className="w-full min-w-[640px] border-collapse text-sm">
        <thead>
          <tr className="bg-slate-50 text-left">
            <th className="sticky left-0 z-10 bg-slate-50 px-4 py-3 font-semibold">
              Item
            </th>
            {stores.map((s) => (
              <th key={s.id} className="px-3 py-3 font-semibold whitespace-nowrap">
                {s.name}
                <span className="block text-xs font-normal text-slate-400">
                  {s.distanceMi} mi
                </span>
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {products.map((p) => {
            // find cheapest store for this product on the active channel
            const prices = p.quotes.map((q) => ({
              storeId: q.storeId,
              price: priceFor(q, channel),
              quote: q,
            }));
            const min = Math.min(...prices.map((x) => x.price));

            return (
              <tr key={p.id} className="border-t border-slate-100 hover:bg-slate-50/60">
                <td className="sticky left-0 z-10 bg-white px-4 py-3">
                  <div className="flex items-center gap-2">
                    <span className="text-lg" aria-hidden>
                      {p.image}
                    </span>
                    <div>
                      <div className="font-medium">{p.name}</div>
                      <div className="text-xs text-slate-400">
                        {p.category} · per {p.unit}
                      </div>
                    </div>
                  </div>
                </td>

                {stores.map((s) => {
                  const row = prices.find((x) => x.storeId === s.id);
                  if (!row) {
                    return (
                      <td key={s.id} className="px-3 py-3 text-slate-300">
                        —
                      </td>
                    );
                  }
                  const isMin = row.price === min && stores.length > 1;
                  const other =
                    channel === "instore"
                      ? priceFor(row.quote, "online")
                      : priceFor(row.quote, "instore");
                  const otherLabel = channel === "instore" ? "online" : "in-store";
                  const delta = other - row.price;

                  return (
                    <td key={s.id} className="px-3 py-3 align-top">
                      <div
                        className={`inline-flex flex-col rounded-lg px-2 py-1 ${
                          isMin ? "bg-brand-100 ring-1 ring-brand-500" : ""
                        }`}
                      >
                        <span
                          className={`font-semibold ${
                            isMin ? "text-brand-700" : "text-slate-800"
                          }`}
                        >
                          {fmt(row.price)}
                        </span>
                        <span className="text-[11px] text-slate-400">
                          {otherLabel} {fmt(other)}
                          {Math.abs(delta) >= 0.01 && (
                            <span
                              className={
                                delta > 0 ? "text-brand-600" : "text-rose-500"
                              }
                            >
                              {" "}
                              {delta > 0 ? "▲" : "▼"}
                            </span>
                          )}
                        </span>
                        {row.quote.deal && (
                          <span className="mt-0.5 rounded bg-amber-100 px-1 text-[10px] font-medium text-amber-700">
                            {row.quote.deal.label}
                          </span>
                        )}
                        <button
                          onClick={() => onAdd(p.id, s.id)}
                          className="mt-1 text-[11px] font-medium text-brand-600 hover:underline"
                        >
                          + Add to list
                        </button>
                      </div>
                    </td>
                  );
                })}
              </tr>
            );
          })}
        </tbody>
      </table>
    </div>
  );
}
