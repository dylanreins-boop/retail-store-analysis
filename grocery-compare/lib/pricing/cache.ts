// Minimal in-memory TTL cache.
//
// Live pricing APIs are rate-limited and (for paid providers) cost money per
// call, so responses MUST be cached. This is a process-local cache — fine for a
// single server / low traffic. For production on serverless (Vercel) where each
// function invocation may be a cold instance, swap this for a shared store like
// Upstash Redis (https://upstash.com) using the same get/set shape.

interface Entry<T> {
  value: T;
  expires: number;
}

const store = new Map<string, Entry<unknown>>();

export function cacheGet<T>(key: string): T | undefined {
  const e = store.get(key);
  if (!e) return undefined;
  if (Date.now() > e.expires) {
    store.delete(key);
    return undefined;
  }
  return e.value as T;
}

export function cacheSet<T>(key: string, value: T, ttlMs: number): void {
  store.set(key, { value, expires: Date.now() + ttlMs });
}

/** Get from cache or compute + store. De-dupes nothing fancy — just memoizes. */
export async function cached<T>(
  key: string,
  ttlMs: number,
  compute: () => Promise<T>
): Promise<T> {
  const hit = cacheGet<T>(key);
  if (hit !== undefined) return hit;
  const value = await compute();
  cacheSet(key, value, ttlMs);
  return value;
}
