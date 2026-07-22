import { NextRequest, NextResponse } from "next/server";
import { findStores, isValidZip } from "@/lib/stores";

// GET /api/stores?zip=89101&radius=6
// Returns grocery stores near a ZIP centroid (real data via OSM Overpass,
// with a bundled sample fallback).
export async function GET(req: NextRequest) {
  const zip = (req.nextUrl.searchParams.get("zip") ?? "").trim();
  const radiusParam = req.nextUrl.searchParams.get("radius");
  const radius = radiusParam ? Math.min(25, Math.max(1, Number(radiusParam))) : undefined;

  if (!isValidZip(zip)) {
    return NextResponse.json(
      { error: "Please provide a valid 5-digit US ZIP code." },
      { status: 400 }
    );
  }

  const result = await findStores(zip, radius);
  if (!result) {
    return NextResponse.json(
      { error: `Couldn't locate ZIP ${zip}. Try another nearby ZIP.` },
      { status: 404 }
    );
  }

  return NextResponse.json(result);
}
