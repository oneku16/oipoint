import { describe, expect, it } from "vitest";
import { render, screen } from "@testing-library/react";
import { ThreadCard } from "@/components/thread-card";
import type { Thread } from "@/lib/types";

const thread: Thread = {
  id: "11111111-1111-1111-1111-111111111111",
  title: "How to get from Almaty to Bishkek by bus?",
  body: "Looking at options, schedules, costs.",
  country: "kz",
  city: "Almaty",
  author_id: "22222222-2222-2222-2222-222222222222",
  created_at: new Date().toISOString(),
  tags: [{ id: 1, slug: "transport", label: "Transport" }],
  upvotes: 7,
  answer_count: 3,
  has_accepted_answer: true,
};

describe("ThreadCard", () => {
  it("renders title, votes, country, and tag", () => {
    render(<ThreadCard thread={thread} />);
    expect(screen.getByText(thread.title)).toBeInTheDocument();
    expect(screen.getByText("7")).toBeInTheDocument();
    expect(screen.getByText(/Kazakhstan/)).toBeInTheDocument();
    expect(screen.getByText("#transport")).toBeInTheDocument();
    expect(screen.getByText(/Answered/)).toBeInTheDocument();
  });
});
