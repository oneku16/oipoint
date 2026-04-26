import { describe, expect, it, vi } from "vitest";
import { fireEvent, render, screen, waitFor, within } from "@testing-library/react";
import { Providers } from "@/components/providers";
import MyBusinessesPage from "@/app/settings/business/my-businesses-page";
import { tokenStore } from "@/lib/api";
import type { ApiEnvelope, Business, User } from "@/lib/types";

const pushMock = vi.fn();
vi.mock("next/navigation", async () => {
  const actual = await vi.importActual<typeof import("next/navigation")>("next/navigation");
  return {
    ...actual,
    useRouter: () => ({ push: pushMock }),
  };
});

function ok<T>(data: T): Response {
  return new Response(JSON.stringify({ data, error: null } satisfies ApiEnvelope<T>), {
    status: 200,
    headers: { "Content-Type": "application/json" },
  });
}

describe("My businesses create listing UI", () => {
  it("creates a service listing from the form", async () => {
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

    const created: Business = {
      id: "aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa",
      catalog_kind: "service",
      type: "tour",
      name: "Trip to Issyk-Kul",
      description: "Weekend trip from Bishkek to Issyk-Kul with local stops and guide support.",
      country: "kg",
      city: "Bishkek",
      address: null,
      verified: false,
      verified_at: null,
      created_by: me.id,
      created_at: new Date().toISOString(),
      rating_avg: 0,
      rating_count: 0,
    };

    let mineCalls = 0;
    const fetchMock = vi.fn(async (input: RequestInfo | URL, init?: RequestInit) => {
      const url = String(input);

      if (url.includes("/api/v1/auth/me")) return ok(me);

      if (url.includes("/api/v1/guides/me")) {
        return new Response(JSON.stringify({ data: null, error: { code: "guide_not_found", message: "not found" } }), {
          status: 404,
          headers: { "Content-Type": "application/json" },
        });
      }

      if (url.includes("/api/v1/catalog/mine")) {
        mineCalls += 1;
        return ok(mineCalls === 1 ? ([] as Business[]) : ([created] as Business[]));
      }

      if (url.includes("/api/v1/catalog") && init?.method === "POST") {
        const body = init.body ? JSON.parse(String(init.body)) : null;
        expect(body).toMatchObject({
          name: "Trip to Issyk-Kul",
          catalog_kind: "service",
          type: "tour",
          country: "kg",
          city: "Bishkek",
        });
        return new Response(JSON.stringify({ data: created, error: null } satisfies ApiEnvelope<Business>), {
          status: 201,
          headers: { "Content-Type": "application/json" },
        });
      }

      return new Response(JSON.stringify({ data: null, error: { code: "not_found", message: "not found" } }), {
        status: 404,
        headers: { "Content-Type": "application/json" },
      });
    });

    // eslint-disable-next-line @typescript-eslint/no-explicit-any
    (globalThis as any).fetch = fetchMock;

    render(
      <Providers>
        <MyBusinessesPage />
      </Providers>,
    );

    // Empty state copy should not mention API-only flow.
    expect(screen.queryByText(/Create one via the API/i)).not.toBeInTheDocument();
    expect((await screen.findAllByRole("button", { name: "Add place" })).length).toBeGreaterThanOrEqual(1);
    const addService = (await screen.findAllByRole("button", { name: "Add service" }))[0];
    expect(addService).toBeInTheDocument();

    fireEvent.click(addService);

    // Form opens with required fields.
    expect(await screen.findByText(/Create a listing/i)).toBeInTheDocument();
    expect(screen.getByLabelText(/Name/i)).toBeInTheDocument();
    expect(screen.getByText(/Catalog kind/i)).toBeInTheDocument();
    expect(screen.getByText(/^Type$/i)).toBeInTheDocument();
    expect(screen.getByText(/^Country$/i)).toBeInTheDocument();
    expect(screen.getByLabelText(/City/i)).toBeInTheDocument();
    expect(screen.getByLabelText(/Description/i)).toBeInTheDocument();

    // Changing Place/Service should change Type options.
    const triggers = screen.getAllByRole("combobox");
    const kindTrigger = triggers[0];
    fireEvent.click(kindTrigger);
    fireEvent.click(await screen.findByRole("option", { name: "Place" }));

    // Open Type select and ensure place-only option exists.
    const typeTriggerAfterPlace = screen.getAllByRole("combobox")[1];
    fireEvent.click(typeTriggerAfterPlace);
    expect(await screen.findByRole("option", { name: "Restaurants" })).toBeInTheDocument();

    // Switch back to Service.
    fireEvent.keyDown(document.activeElement ?? document.body, { key: "Escape" });
    fireEvent.click(kindTrigger);
    fireEvent.click(await screen.findByRole("option", { name: "Service" }));

    const typeTrigger = screen.getAllByRole("combobox")[1];
    fireEvent.click(typeTrigger);
    expect(await screen.findByRole("option", { name: "Tours" })).toBeInTheDocument();
    fireEvent.click(screen.getByRole("option", { name: "Tours" }));

    // Fill required fields.
    fireEvent.change(screen.getByLabelText(/Name/i), { target: { value: "Trip to Issyk-Kul" } });
    fireEvent.change(screen.getByLabelText(/City/i), { target: { value: "Bishkek" } });
    fireEvent.change(screen.getByLabelText(/Description/i), {
      target: { value: "Weekend trip from Bishkek to Issyk-Kul with local stops and guide support." },
    });

    const submit = screen.getByRole("button", { name: /Create listing/i });
    fireEvent.click(submit);

    // After success, query invalidation should refetch and show the created listing card.
    expect(await screen.findByText("Trip to Issyk-Kul")).toBeInTheDocument();
    expect(pushMock).toHaveBeenCalledWith(`/catalog/${created.id}#media`);
    await waitFor(() => {
      // Called at least: mine (initial) + create (post) + mine (refetch)
      expect(fetchMock).toHaveBeenCalled();
      expect(mineCalls).toBeGreaterThanOrEqual(2);
    });
  });
});

