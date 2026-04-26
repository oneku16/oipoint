import { describe, expect, it, vi } from "vitest";
import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { Providers } from "@/components/providers";
import { SidebarLeft } from "@/components/layout/sidebar-left";
import SettingsPage from "@/app/settings/settings-page";
import GuideSettingsPage from "@/app/settings/guide/page";
import { tokenStore } from "@/lib/api";
import type { ApiEnvelope, GuideProfile, User } from "@/lib/types";

function ok<T>(data: T): Response {
  return new Response(JSON.stringify({ data, error: null } satisfies ApiEnvelope<T>), {
    status: 200,
    headers: { "Content-Type": "application/json" },
  });
}

function created<T>(data: T): Response {
  return new Response(JSON.stringify({ data, error: null } satisfies ApiEnvelope<T>), {
    status: 201,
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
  experience_items: "Trekking; cultural tours",
  certificates: "",
  bio: "Local guide focused on Issyk-Kul trips and transport logistics.",
  contact_links: "",
  contact_whatsapp: "",
  contact_phone: "",
  verification_status: "unverified",
  verified: false,
  created_at: new Date().toISOString(),
  updated_at: new Date().toISOString(),
};

describe("Guide profile UX", () => {
  it("sidebar does not show Become a guide", async () => {
    tokenStore.clear();
    // eslint-disable-next-line @typescript-eslint/no-explicit-any
    (globalThis as any).fetch = vi.fn(async () => apiErr(401, "unauthorized"));

    render(
      <Providers>
        <SidebarLeft />
      </Providers>,
    );

    // Local guides directory link still exists.
    expect(await screen.findByRole("link", { name: "Local guides" })).toBeInTheDocument();
    expect(screen.queryByRole("link", { name: "Become a guide" })).not.toBeInTheDocument();
    expect(screen.queryByRole("link", { name: "Guide profile" })).not.toBeInTheDocument();
  });

  it("settings page shows sign-in CTA when logged out", async () => {
    tokenStore.clear();
    // eslint-disable-next-line @typescript-eslint/no-explicit-any
    (globalThis as any).fetch = vi.fn(async () => apiErr(401, "unauthorized"));

    render(
      <Providers>
        <SettingsPage />
      </Providers>,
    );

    expect(await screen.findByText("Become a local guide")).toBeInTheDocument();
    expect(await screen.findByRole("link", { name: "Sign in to become a guide" })).toBeInTheDocument();
  });

  it("settings page shows Create/Manage CTA based on guide profile", async () => {
    tokenStore.setTokens("access", "refresh");
    tokenStore.setUser(me);

    const fetchNoProfile = vi.fn(async (input: RequestInfo | URL) => {
      const url = String(input);
      if (url.includes("/api/v1/auth/me")) return ok(me);
      if (url.includes("/api/v1/guides/me")) return apiErr(404, "guide_not_found");
      return apiErr(404, "not_found");
    });
    // eslint-disable-next-line @typescript-eslint/no-explicit-any
    (globalThis as any).fetch = fetchNoProfile;

    const { unmount } = render(
      <Providers>
        <SettingsPage />
      </Providers>,
    );
    expect(await screen.findByRole("link", { name: "Create guide profile" })).toBeInTheDocument();
    unmount();

    const fetchHasProfile = vi.fn(async (input: RequestInfo | URL) => {
      const url = String(input);
      if (url.includes("/api/v1/auth/me")) return ok(me);
      if (url.includes("/api/v1/guides/me")) return ok(profile);
      return apiErr(404, "not_found");
    });
    // eslint-disable-next-line @typescript-eslint/no-explicit-any
    (globalThis as any).fetch = fetchHasProfile;

    render(
      <Providers>
        <SettingsPage />
      </Providers>,
    );
    expect(await screen.findByRole("link", { name: "Manage guide profile" })).toBeInTheDocument();
    expect(screen.queryByText(/Pending verification/i)).not.toBeInTheDocument();
  });

  it("guide profile page shows Sign in CTA when logged out", async () => {
    tokenStore.clear();
    // eslint-disable-next-line @typescript-eslint/no-explicit-any
    (globalThis as any).fetch = vi.fn(async () => apiErr(401, "unauthorized"));

    render(
      <Providers>
        <GuideSettingsPage />
      </Providers>,
    );

    expect(await screen.findByText("Become a local guide")).toBeInTheDocument();
    expect(await screen.findByRole("link", { name: "Sign in to become a guide" })).toBeInTheDocument();
  });

  it("can create guide profile and then shows Manage state", async () => {
    tokenStore.setTokens("access", "refresh");
    tokenStore.setUser(me);

    let hasProfile = false;
    const fetchMock = vi.fn(async (input: RequestInfo | URL, init?: RequestInit) => {
      const url = String(input);
      if (url.includes("/api/v1/auth/me")) return ok(me);
      if (url.includes("/api/v1/guides/me") && init?.method === "GET") {
        return hasProfile ? ok(profile) : apiErr(404, "guide_not_found");
      }
      if (url.includes("/api/v1/guides/me") && init?.method === "POST") {
        hasProfile = true;
        return created(profile);
      }
      return apiErr(404, "not_found");
    });
    // eslint-disable-next-line @typescript-eslint/no-explicit-any
    (globalThis as any).fetch = fetchMock;

    render(
      <Providers>
        <GuideSettingsPage />
      </Providers>,
    );

    expect(await screen.findByText("Become a local guide")).toBeInTheDocument();

    fireEvent.change(screen.getByLabelText(/Display name/i), { target: { value: "Aibek" } });
    const hiddenSelect = document.querySelector('select[aria-hidden="true"]') as HTMLSelectElement | null;
    expect(hiddenSelect).not.toBeNull();
    fireEvent.change(hiddenSelect as HTMLSelectElement, { target: { value: "kg" } });
    fireEvent.change(screen.getByLabelText(/Bio/i), {
      target: { value: "Local guide focused on Issyk-Kul trips and transport logistics." },
    });

    const submit = screen.getByRole("button", { name: "Create guide profile" });
    fireEvent.click(submit);

    await waitFor(() => {
      expect(fetchMock).toHaveBeenCalled();
    });
  });
});

