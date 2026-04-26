import { describe, expect, it, vi } from "vitest";
import { fireEvent, render, screen } from "@testing-library/react";
import TripPlannerPage from "@/app/trip-planner/page";

describe("Trip planner page", () => {
  it("renders coming soon copy, form fields, CTAs, and no network calls", async () => {
    // Ensure the page doesn't call any AI/network endpoint.
    // eslint-disable-next-line @typescript-eslint/no-explicit-any
    const fetchMock = vi.fn(async () => new Response("{}", { status: 200 })) as any;
    // eslint-disable-next-line @typescript-eslint/no-explicit-any
    (globalThis as any).fetch = fetchMock;

    render(<TripPlannerPage />);

    expect(screen.getByRole("heading", { name: "AI Trip Planner" })).toBeInTheDocument();
    expect(screen.getAllByText(/Coming soon/i).length).toBeGreaterThanOrEqual(1);
    expect(
      screen.getByText(/Once we have enough trusted data, OiPoint will generate trip plans/i),
    ).toBeInTheDocument();

    expect(screen.getByLabelText("Destination")).toBeInTheDocument();
    expect(screen.getByLabelText("Number of days")).toBeInTheDocument();
    expect(screen.getByLabelText("Budget")).toBeInTheDocument();
    expect(screen.getByLabelText("Interests")).toBeInTheDocument();
    expect(screen.getByLabelText("Travel style")).toBeInTheDocument();

    fireEvent.click(screen.getByRole("button", { name: "Generate plan" }));
    expect(
      await screen.findByText(/AI trip planning is not available yet/i),
    ).toBeInTheDocument();

    expect(screen.getByRole("link", { name: "Explore catalog" })).toHaveAttribute("href", "/catalog");
    expect(screen.getByRole("link", { name: "Ask community" })).toHaveAttribute("href", "/ask");
    expect(screen.getByRole("link", { name: "Browse local guides" })).toHaveAttribute("href", "/guides");

    expect(fetchMock).not.toHaveBeenCalled();
  });
});

