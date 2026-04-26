import "@testing-library/jest-dom/vitest";
import { vi } from "vitest";

vi.mock("next/navigation", async () => {
  return {
    useRouter: () => ({
      push: vi.fn(),
      replace: vi.fn(),
      back: vi.fn(),
      forward: vi.fn(),
      refresh: vi.fn(),
      prefetch: vi.fn(),
    }),
    useSearchParams: () => new URLSearchParams(),
    usePathname: () => "/",
  };
});

// Vitest/jsdom can run with an incomplete localStorage implementation depending on environment.
// Our auth layer relies on localStorage, so provide a minimal in-memory shim for tests.
if (typeof window !== "undefined") {
  const ls = (window as unknown as { localStorage?: unknown }).localStorage as
    | {
        getItem?: (k: string) => string | null;
        setItem?: (k: string, v: string) => void;
        removeItem?: (k: string) => void;
        clear?: () => void;
      }
    | undefined;

  if (!ls?.getItem || !ls?.setItem || !ls?.removeItem || !ls?.clear) {
    const store = new Map<string, string>();
    Object.defineProperty(window, "localStorage", {
      value: {
        getItem: (k: string) => store.get(k) ?? null,
        setItem: (k: string, v: string) => {
          store.set(k, v);
        },
        removeItem: (k: string) => {
          store.delete(k);
        },
        clear: () => {
          store.clear();
        },
      },
      configurable: true,
    });
  }
}

// Radix UI Select calls `scrollIntoView` in effects; jsdom may not implement it.
if (typeof window !== "undefined") {
  // eslint-disable-next-line @typescript-eslint/no-explicit-any
  const elProto = (window as any).Element?.prototype as { scrollIntoView?: () => void } | undefined;
  if (elProto && typeof elProto.scrollIntoView !== "function") {
    elProto.scrollIntoView = vi.fn();
  }
}
