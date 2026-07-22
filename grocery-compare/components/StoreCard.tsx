"use client";

import type { Store } from "@/lib/types";

export function StoreCard({
  store,
  selected,
  onToggle,
}: {
  store: Store;
  selected: boolean;
  onToggle: (id: string) => void;
}) {
  return (
    <div
      className={`rounded-xl border p-4 transition shadow-sm ${
        selected ? "border-brand-500 bg-brand-50" : "border-slate-200 bg-white"
      }`}
    >
      <div className="flex items-start justify-between gap-3">
        <div className="min-w-0">
          <h3 className="font-semibold truncate">{store.name}</h3>
          <p className="text-sm text-slate-500 truncate">{store.address}</p>
          <p className="mt-1 text-xs text-slate-400">{store.distanceMi} mi away</p>
        </div>
        <label className="flex shrink-0 cursor-pointer items-center gap-1.5 text-sm">
          <input
            type="checkbox"
            className="h-4 w-4 accent-brand-600"
            checked={selected}
            onChange={() => onToggle(store.id)}
          />
          Compare
        </label>
      </div>

      <div className="mt-3 flex flex-wrap gap-2">
        {store.pricingSource === "kroger" && (
          <span className="rounded-full bg-brand-100 px-2 py-0.5 text-xs font-medium text-brand-700">
            ✓ Live prices
          </span>
        )}
        {store.hasDriveUp && (
          <span className="rounded-full bg-blue-100 px-2 py-0.5 text-xs font-medium text-blue-700">
            🚗 Drive-up
          </span>
        )}
        {store.onlineShopUrl && (
          <span className="rounded-full bg-purple-100 px-2 py-0.5 text-xs font-medium text-purple-700">
            🛒 Online
          </span>
        )}
      </div>

      <div className="mt-3 flex flex-wrap gap-3 text-sm">
        {store.hasDriveUp && store.driveUpUrl && (
          <a
            href={store.driveUpUrl}
            target="_blank"
            rel="noopener noreferrer"
            className="font-medium text-blue-600 hover:underline"
          >
            Set up drive-up →
          </a>
        )}
        {store.onlineShopUrl && (
          <a
            href={store.onlineShopUrl}
            target="_blank"
            rel="noopener noreferrer"
            className="font-medium text-purple-600 hover:underline"
          >
            Shop online →
          </a>
        )}
        {store.website && !store.onlineShopUrl && (
          <a
            href={store.website}
            target="_blank"
            rel="noopener noreferrer"
            className="font-medium text-slate-600 hover:underline"
          >
            Website →
          </a>
        )}
      </div>
    </div>
  );
}
