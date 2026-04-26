import type { ApiEnvelope } from "./types";

const PUBLIC_BASE = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";
const INTERNAL_BASE = process.env.INTERNAL_API_URL ?? PUBLIC_BASE;

interface ServerFetchOptions {
  query?: Record<string, string | number | boolean | undefined | null>;
  cache?: RequestCache;
  revalidate?: number;
}

export type ServerApiResult<T> =
  | { ok: true; data: T }
  | { ok: false; status: number; message: string };

export async function serverApiGet<T>(
  path: string,
  opts: ServerFetchOptions = {},
): Promise<ServerApiResult<T>> {
  const url = new URL(`/api/v1${path.startsWith("/") ? path : `/${path}`}`, INTERNAL_BASE);
  if (opts.query) {
    for (const [k, v] of Object.entries(opts.query)) {
      if (v === undefined || v === null || v === "") continue;
      url.searchParams.append(k, String(v));
    }
  }
  try {
    const res = await fetch(url.toString(), {
      cache: opts.cache ?? "no-store",
      next: opts.revalidate ? { revalidate: opts.revalidate } : undefined,
    });
    let env: ApiEnvelope<T> | null = null;
    try {
      env = (await res.json()) as ApiEnvelope<T>;
    } catch {
      env = null;
    }

    if (!res.ok) {
      return {
        ok: false,
        status: res.status,
        message: env?.error?.message ?? res.statusText ?? "request_failed",
      };
    }
    if (env?.error) {
      return {
        ok: false,
        status: res.status,
        message: env.error.message ?? "request_failed",
      };
    }
    return { ok: true, data: (env?.data ?? null) as T };
  } catch {
    return { ok: false, status: 0, message: "network_error" };
  }
}

export { PUBLIC_BASE, INTERNAL_BASE };
