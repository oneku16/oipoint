import { describe, expect, it, vi } from "vitest";
import { render, screen } from "@testing-library/react";
import { Providers } from "@/components/providers";
import { tokenStore } from "@/lib/api";
import { BusinessDetailView } from "@/app/catalog/[id]/business-detail-view";
import type { ApiEnvelope, BusinessDetail, User } from "@/lib/types";

function ok<T>(data: T): Response {
  return new Response(JSON.stringify({ data, error: null } satisfies ApiEnvelope<T>), {
    status: 200,
    headers: { "Content-Type": "application/json" },
  });
}

describe("Catalog media UX", () => {
  it("place detail shows Sign in CTA when logged out", async () => {
    tokenStore.clear();

    const initial: BusinessDetail = {
      business: {
        id: "aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa",
        catalog_kind: "place",
        type: "cafe",
        name: "Nice cafe",
        description: "Description long enough to satisfy validators for create business.",
        country: "kg",
        city: "Bishkek",
        address: null,
        verified: false,
        verified_at: null,
        created_by: "11111111-1111-1111-1111-111111111111",
        created_at: new Date().toISOString(),
        rating_avg: 0,
        rating_count: 0,
      },
      reviews: [],
    };

    // eslint-disable-next-line @typescript-eslint/no-explicit-any
    (globalThis as any).fetch = vi.fn(async (input: RequestInfo | URL) => {
      const url = String(input);
      if (url.includes("/api/v1/media")) return ok([]);
      if (url.includes("/api/v1/auth/me")) return new Response(JSON.stringify({ data: null, error: null }), { status: 200 });
      if (url.includes("/api/v1/catalog/")) return ok(initial);
      return new Response(JSON.stringify({ data: null, error: { code: "not_found", message: "not found" } }), { status: 404 });
    });

    render(
      <Providers>
        <BusinessDetailView initial={initial} />
      </Providers>,
    );

    expect(await screen.findByRole("link", { name: "Sign in to add photo/video" })).toBeInTheDocument();
    expect(screen.queryByRole("button", { name: "Add photo/video" })).toBeNull();
  });

  it("place detail shows Add photo/video for logged-in users", async () => {
    const me: User = {
      id: "33333333-3333-3333-3333-333333333333",
      email: "me@example.com",
      name: "Me",
      role: "user",
      reputation_score: 0,
      created_at: new Date().toISOString(),
    };
    tokenStore.setTokens("access", "refresh");
    tokenStore.setUser(me);

    const initial: BusinessDetail = {
      business: {
        id: "bbbbbbbb-bbbb-bbbb-bbbb-bbbbbbbbbbbb",
        catalog_kind: "place",
        type: "cafe",
        name: "Place",
        description: "Description long enough to satisfy validators for create business.",
        country: "kg",
        city: "Bishkek",
        address: null,
        verified: false,
        verified_at: null,
        created_by: "11111111-1111-1111-1111-111111111111",
        created_at: new Date().toISOString(),
        rating_avg: 0,
        rating_count: 0,
      },
      reviews: [],
    };

    // eslint-disable-next-line @typescript-eslint/no-explicit-any
    (globalThis as any).fetch = vi.fn(async (input: RequestInfo | URL) => {
      const url = String(input);
      if (url.includes("/api/v1/auth/me")) return ok(me);
      if (url.includes("/api/v1/media")) return ok([]);
      if (url.includes("/api/v1/catalog/")) return ok(initial);
      return new Response(JSON.stringify({ data: null, error: { code: "not_found", message: "not found" } }), { status: 404 });
    });

    render(
      <Providers>
        <BusinessDetailView initial={initial} />
      </Providers>,
    );

    expect(await screen.findByRole("button", { name: "Add photo/video" })).toBeInTheDocument();
    expect(screen.queryByRole("link", { name: "Sign in to add photo/video" })).toBeNull();
  });

  it("service detail shows Manage media only for owner/admin", async () => {
    const me: User = {
      id: "33333333-3333-3333-3333-333333333333",
      email: "me@example.com",
      name: "Me",
      role: "user",
      reputation_score: 0,
      created_at: new Date().toISOString(),
    };
    tokenStore.setTokens("access", "refresh");
    tokenStore.setUser(me);

    const initial: BusinessDetail = {
      business: {
        id: "cccccccc-cccc-cccc-cccc-cccccccccccc",
        catalog_kind: "service",
        type: "tour",
        name: "Service",
        description: "Description long enough to satisfy validators for create business.",
        country: "kg",
        city: "Bishkek",
        address: null,
        verified: false,
        verified_at: null,
        created_by: "11111111-1111-1111-1111-111111111111",
        created_at: new Date().toISOString(),
        rating_avg: 0,
        rating_count: 0,
      },
      reviews: [],
    };

    // eslint-disable-next-line @typescript-eslint/no-explicit-any
    (globalThis as any).fetch = vi.fn(async (input: RequestInfo | URL) => {
      const url = String(input);
      if (url.includes("/api/v1/auth/me")) return ok(me);
      if (url.includes("/api/v1/media")) return ok([]);
      if (url.includes("/api/v1/catalog/")) return ok(initial);
      return new Response(JSON.stringify({ data: null, error: { code: "not_found", message: "not found" } }), { status: 404 });
    });

    render(
      <Providers>
        <BusinessDetailView initial={initial} />
      </Providers>,
    );

    expect(screen.queryByRole("button", { name: "Manage media" })).toBeNull();
  });

  it("service owner sees Manage media", async () => {
    const me: User = {
      id: "33333333-3333-3333-3333-333333333333",
      email: "me@example.com",
      name: "Me",
      role: "user",
      reputation_score: 0,
      created_at: new Date().toISOString(),
    };
    tokenStore.setTokens("access", "refresh");
    tokenStore.setUser(me);

    const initial: BusinessDetail = {
      business: {
        id: "dddddddd-dddd-dddd-dddd-dddddddddddd",
        catalog_kind: "service",
        type: "tour",
        name: "My service",
        description: "Description long enough to satisfy validators for create business.",
        country: "kg",
        city: "Bishkek",
        address: null,
        verified: false,
        verified_at: null,
        created_by: me.id,
        created_at: new Date().toISOString(),
        rating_avg: 0,
        rating_count: 0,
      },
      reviews: [],
    };

    // eslint-disable-next-line @typescript-eslint/no-explicit-any
    (globalThis as any).fetch = vi.fn(async (input: RequestInfo | URL) => {
      const url = String(input);
      if (url.includes("/api/v1/auth/me")) return ok(me);
      if (url.includes("/api/v1/media")) return ok([]);
      if (url.includes("/api/v1/catalog/")) return ok(initial);
      return new Response(JSON.stringify({ data: null, error: { code: "not_found", message: "not found" } }), { status: 404 });
    });

    render(
      <Providers>
        <BusinessDetailView initial={initial} />
      </Providers>,
    );

    expect(await screen.findByRole("button", { name: "Manage media" })).toBeInTheDocument();
  });
});

