"use client";

import type { ApiEnvelope, AuthSuccess } from "./types";

const PUBLIC_BASE = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";
const INTERNAL_BASE = process.env.INTERNAL_API_URL ?? PUBLIC_BASE;

export class ApiError extends Error {
  status: number;
  code: string;
  constructor(message: string, status: number, code = "error") {
    super(message);
    this.status = status;
    this.code = code;
  }
}

const ACCESS_KEY = "oipoint.access_token";
const REFRESH_KEY = "oipoint.refresh_token";
const USER_KEY = "oipoint.user";

export const tokenStore = {
  getAccess(): string | null {
    if (typeof window === "undefined") return null;
    return window.localStorage.getItem(ACCESS_KEY);
  },
  getRefresh(): string | null {
    if (typeof window === "undefined") return null;
    return window.localStorage.getItem(REFRESH_KEY);
  },
  setTokens(access: string, refresh: string) {
    if (typeof window === "undefined") return;
    window.localStorage.setItem(ACCESS_KEY, access);
    window.localStorage.setItem(REFRESH_KEY, refresh);
  },
  setUser(user: unknown) {
    if (typeof window === "undefined") return;
    window.localStorage.setItem(USER_KEY, JSON.stringify(user));
  },
  getUser<T>(): T | null {
    if (typeof window === "undefined") return null;
    const raw = window.localStorage.getItem(USER_KEY);
    if (!raw) return null;
    try {
      return JSON.parse(raw) as T;
    } catch {
      return null;
    }
  },
  clear() {
    if (typeof window === "undefined") return;
    window.localStorage.removeItem(ACCESS_KEY);
    window.localStorage.removeItem(REFRESH_KEY);
    window.localStorage.removeItem(USER_KEY);
  },
};

interface RequestOptions {
  method?: "GET" | "POST" | "PUT" | "PATCH" | "DELETE";
  body?: unknown;
  query?: Record<string, string | number | boolean | undefined | null>;
  auth?: boolean;
  signal?: AbortSignal;
  internal?: boolean;
  cache?: RequestCache;
  next?: { revalidate?: number; tags?: string[] };
}

function buildUrl(path: string, query: RequestOptions["query"], base: string) {
  const url = new URL(path.startsWith("/") ? path : `/${path}`, base);
  if (query) {
    for (const [k, v] of Object.entries(query)) {
      if (v === undefined || v === null || v === "") continue;
      url.searchParams.append(k, String(v));
    }
  }
  return url.toString();
}

async function refreshTokens(): Promise<boolean> {
  const refresh = tokenStore.getRefresh();
  if (!refresh) return false;
  try {
    const res = await fetch(`${PUBLIC_BASE}/api/v1/auth/refresh`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ refresh_token: refresh }),
    });
    if (!res.ok) {
      tokenStore.clear();
      return false;
    }
    const env = (await res.json()) as ApiEnvelope<AuthSuccess>;
    if (env.error || !env.data) {
      tokenStore.clear();
      return false;
    }
    tokenStore.setTokens(env.data.tokens.access_token, env.data.tokens.refresh_token);
    tokenStore.setUser(env.data.user);
    return true;
  } catch {
    tokenStore.clear();
    return false;
  }
}

export async function apiFetch<T>(path: string, opts: RequestOptions = {}): Promise<T> {
  const base = opts.internal ? INTERNAL_BASE : PUBLIC_BASE;
  const url = buildUrl(`/api/v1${path}`, opts.query, base);
  const headers: Record<string, string> = {};
  if (opts.body !== undefined) headers["Content-Type"] = "application/json";

  const access = opts.auth ? tokenStore.getAccess() : null;
  if (access) headers.Authorization = `Bearer ${access}`;

  const init: RequestInit = {
    method: opts.method ?? "GET",
    headers,
    signal: opts.signal,
    cache: opts.cache,
    // eslint-disable-next-line @typescript-eslint/no-explicit-any
    next: opts.next as any,
  };
  if (opts.body !== undefined) init.body = JSON.stringify(opts.body);

  let res = await fetch(url, init);

  if (res.status === 401 && opts.auth && typeof window !== "undefined") {
    const ok = await refreshTokens();
    if (ok) {
      const newAccess = tokenStore.getAccess();
      if (newAccess) {
        headers.Authorization = `Bearer ${newAccess}`;
        res = await fetch(url, { ...init, headers });
      }
    }
  }

  let envelope: ApiEnvelope<T> | null = null;
  try {
    envelope = (await res.json()) as ApiEnvelope<T>;
  } catch {
    if (!res.ok) {
      throw new ApiError(res.statusText || "request_failed", res.status);
    }
    return undefined as unknown as T;
  }

  if (!res.ok || envelope?.error) {
    const err = envelope?.error;
    throw new ApiError(err?.message ?? res.statusText, res.status, err?.code ?? "error");
  }
  return (envelope?.data ?? null) as T;
}

export const api = {
  get: <T>(path: string, opts: Omit<RequestOptions, "method" | "body"> = {}) =>
    apiFetch<T>(path, { ...opts, method: "GET" }),
  post: <T>(path: string, body?: unknown, opts: Omit<RequestOptions, "method" | "body"> = {}) =>
    apiFetch<T>(path, { ...opts, method: "POST", body }),
  put: <T>(path: string, body?: unknown, opts: Omit<RequestOptions, "method" | "body"> = {}) =>
    apiFetch<T>(path, { ...opts, method: "PUT", body }),
  patch: <T>(path: string, body?: unknown, opts: Omit<RequestOptions, "method" | "body"> = {}) =>
    apiFetch<T>(path, { ...opts, method: "PATCH", body }),
  del: <T>(path: string, opts: Omit<RequestOptions, "method" | "body"> = {}) =>
    apiFetch<T>(path, { ...opts, method: "DELETE" }),
};

export { PUBLIC_BASE, INTERNAL_BASE };
