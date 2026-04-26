import { describe, expect, it, vi } from "vitest";
import { render, screen } from "@testing-library/react";
import CatalogPage from "@/app/catalog/page";

vi.mock("@/lib/server-api", () => {
  return {
    serverApiGet: vi.fn(async () => ({ ok: true, data: [] })),
  };
});

describe("Catalog CTAs", () => {
  it("shows Suggest a place CTA on Places tab and empty state", async () => {
    const el = await CatalogPage({ searchParams: Promise.resolve({ catalog_kind: "place" }) });
    render(el);
    expect(screen.getAllByText("Suggest a place").length).toBeGreaterThanOrEqual(1);
    expect(screen.getByText("No places found.")).toBeInTheDocument();
  });

  it("shows Add your service CTA on Services tab and empty state", async () => {
    const el = await CatalogPage({ searchParams: Promise.resolve({ catalog_kind: "service" }) });
    render(el);
    expect(screen.getAllByText("Add your service").length).toBeGreaterThanOrEqual(1);
    expect(screen.getByText("No services found.")).toBeInTheDocument();
  });
});

