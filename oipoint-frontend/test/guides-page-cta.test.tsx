import { describe, expect, it, vi } from "vitest";
import { render, screen } from "@testing-library/react";
import { Providers } from "@/components/providers";
import { tokenStore } from "@/lib/api";
import type { ApiEnvelope, GuideProfile, User } from "@/lib/types";
import { GuidesCtaLink } from "@/app/guides/guides-cta";

function ok<T>(data: T): Response {
  return new Response(JSON.stringify({ data, error: null } satisfies ApiEnvelope<T>), {
    status: 200,
    headers: { "Content-Type": "application/json" },
  });
}

function apiErr(status: number, code: string): Response {
  return new Response(JSON.stringify({ data: null, error: { code, message: code } }), {
    status,
    headers: { "Content-Type": "application/json" },
  });
}

const me: User = {
  id: "33333333-3333-3333-3333-333333333333",
  email: "me@example.com",
  name: "Me",
  role: "user",
  reputation_score: 0,
  created_at: new Date().toISOString(),
};

const profile: GuideProfile = {
  user_id: me.id,
  display_name: "Aibek",
  country_base: "kg",
  cities: "Karakol",
  languages: "en, ru",
  regions: "Issyk-Kul",
  years_of_experience: 5,
  experience_items: "",
  certificates: "",
  bio: "Local guide focused on Issyk-Kul trips and transport logistics.",
  contact_links: "",
  contact_whatsapp: "",
  contact_phone: "",
  verification_status: "verified",
  verified: true,
  created_at: new Date().toISOString(),
  updated_at: new Date().toISOString(),
};

describe("Local guides header CTA", () => {
  it("logged out shows Sign in to become a guide", async () => {
    tokenStore.clear();
    // eslint-disable-next-line @typescript-eslint/no-explicit-any
    (globalThis as any).fetch = vi.fn(async () => apiErr(401, "unauthorized"));

    render(
      <Providers>
        <GuidesCtaLink />
      </Providers>,
    );

    expect(await screen.findByRole("link", { name: "Sign in to become a guide" })).toBeInTheDocument();
  });

  it("logged in without profile shows Become a local guide", async () => {
    tokenStore.setTokens("access", "refresh");
    tokenStore.setUser(me);

    const fetchMock = vi.fn(async (input: RequestInfo | URL) => {
      const url = String(input);
      if (url.includes("/api/v1/auth/me")) return ok(me);
      if (url.includes("/api/v1/guides/me")) return apiErr(404, "guide_not_found");
      return apiErr(404, "not_found");
    });
    // eslint-disable-next-line @typescript-eslint/no-explicit-any
    (globalThis as any).fetch = fetchMock;

    render(
      <Providers>
        <GuidesCtaLink />
      </Providers>,
    );

    expect(await screen.findByRole("link", { name: "Become a local guide" })).toBeInTheDocument();
  });

  it("logged in with profile shows Manage guide profile", async () => {
    tokenStore.setTokens("access", "refresh");
    tokenStore.setUser(me);

    const fetchMock = vi.fn(async (input: RequestInfo | URL) => {
      const url = String(input);
      if (url.includes("/api/v1/auth/me")) return ok(me);
      if (url.includes("/api/v1/guides/me")) return ok(profile);
      return apiErr(404, "not_found");
    });
    // eslint-disable-next-line @typescript-eslint/no-explicit-any
    (globalThis as any).fetch = fetchMock;

    render(
      <Providers>
        <GuidesCtaLink />
      </Providers>,
    );

    expect(await screen.findByRole("link", { name: "Manage guide profile" })).toBeInTheDocument();
  });
});

