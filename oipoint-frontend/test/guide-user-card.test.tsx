import { describe, expect, it } from "vitest";
import { render, screen } from "@testing-library/react";
import { GuideUserCard } from "@/components/guide-user-card";
import type { GuideListItem } from "@/lib/types";

const guide: GuideListItem = {
  user_id: "11111111-1111-1111-1111-111111111111",
  name: "Aigerim",
  role: "guide",
  reputation_score: 120,
  verified: true,
  trusted: true,
  country_base: "kg",
  cities: "Bishkek, Karakol",
  languages: "ru, en",
};

describe("GuideUserCard", () => {
  it("renders verified badge", () => {
    render(<GuideUserCard guide={guide} />);
    expect(screen.getByText("Aigerim")).toBeInTheDocument();
    expect(screen.getByText(/Verified guide/i)).toBeInTheDocument();
  });
});

