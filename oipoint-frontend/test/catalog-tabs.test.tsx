import { describe, expect, it } from "vitest";
import { render, screen } from "@testing-library/react";
import { BusinessCard } from "@/components/business-card";
import type { Business } from "@/lib/types";

const base: Business = {
  id: "b1",
  catalog_kind: "place",
  type: "cafe",
  name: "Sierra Coffee",
  description: "Specialty coffee with Wi‑Fi and plenty of seats.",
  country: "kg",
  city: "Bishkek",
  verified: true,
  verified_at: null,
  created_by: null,
  created_at: new Date().toISOString(),
  rating_avg: 4.7,
  rating_count: 12,
};

describe("Catalog UI signals", () => {
  it("renders Place badge on place cards", () => {
    render(<BusinessCard business={base} />);
    expect(screen.getByText("Place")).toBeInTheDocument();
  });

  it("renders Service badge on service cards", () => {
    render(<BusinessCard business={{ ...base, id: "b2", catalog_kind: "service", type: "tour_guide" }} />);
    expect(screen.getByText("Service")).toBeInTheDocument();
  });
});

