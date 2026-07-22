import { NextRequest, NextResponse } from "next/server";
import { buildPricedCatalog } from "@/lib/pricing";
import type { Store } from "@/lib/types";

// POST /api/catalog   body: { stores: Store[] }
// Returns the product catalog priced for each store (in-store + online) plus
// any active deals. This is the seam where a real pricing feed would plug in.
export async function POST(req: NextRequest) {
  let body: { stores?: Store[] };
  try {
    body = await req.json();
  } catch {
    return NextResponse.json({ error: "Invalid JSON body." }, { status: 400 });
  }

  const stores = body.stores;
  if (!Array.isArray(stores) || stores.length === 0) {
    return NextResponse.json(
      { error: "Provide a non-empty `stores` array." },
      { status: 400 }
    );
  }

  return NextResponse.json({ products: await buildPricedCatalog(stores) });
}
