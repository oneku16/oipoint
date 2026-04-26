import { afterEach, describe, expect, it, vi } from "vitest";
import { fireEvent, render, screen } from "@testing-library/react";
import { BusinessDetailView } from "@/app/catalog/[id]/business-detail-view";
import { Providers } from "@/components/providers";
import { tokenStore } from "@/lib/api";
import type { ApiEnvelope, User } from "@/lib/types";
import type { BusinessDetail } from "@/lib/types";

const detail: BusinessDetail = {
  business: {
    id: "11111111-1111-1111-1111-111111111111",
    catalog_kind: "place",
    type: "cafe",
    name: "Test Cafe",
    description: "A nice cafe with espresso and plov nearby.",
    country: "kz",
    city: "Almaty",
    verified: false,
    created_by: "22222222-2222-2222-2222-222222222222",
    created_at: new Date().toISOString(),
    rating_avg: 0,
    rating_count: 0,
  },
  reviews: [],
};

describe("BusinessDetailView review form validation", () => {
  it("disables submit until trimmed content >= 10", async () => {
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

    const fetchMock = vi.fn(async (input: RequestInfo | URL) => {
      const url = String(input);
      const ok = (data: unknown): Response =>
        new Response(JSON.stringify({ data, error: null } satisfies ApiEnvelope<unknown>), {
          status: 200,
          headers: { "Content-Type": "application/json" },
        });
      if (url.includes("/api/v1/auth/me")) return ok(me);
      if (url.includes(`/api/v1/catalog/${detail.business.id}`)) return ok(detail);
      return new Response(JSON.stringify({ data: null, error: { code: "not_found", message: "not found" } }), {
        status: 404,
        headers: { "Content-Type": "application/json" },
      });
    });
    // eslint-disable-next-line @typescript-eslint/no-explicit-any
    (globalThis as any).fetch = fetchMock;

    render(
      <Providers>
        <BusinessDetailView initial={detail} />
      </Providers>,
    );

    const textarea = screen.getByLabelText(/your review/i);
    const submit = screen.getByRole("button", { name: /post review/i });
    expect(submit).toBeDisabled();

    fireEvent.change(textarea, { target: { value: "too short" } }); // 9 chars
    expect(submit).toBeDisabled();

    fireEvent.change(textarea, { target: { value: "long enough!!" } }); // >=10
    expect(submit).not.toBeDisabled();
  });
});

afterEach(() => {
  tokenStore.clear();
});
