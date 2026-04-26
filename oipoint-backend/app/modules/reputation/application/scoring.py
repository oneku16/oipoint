"""Pure scoring logic. No DB. Easy to unit test."""

from __future__ import annotations

from dataclasses import dataclass

# Default weights — tuned to reward quality answers and verified contributions.
W_ANSWER_UPVOTE = 5
W_THREAD_UPVOTE = 1
W_ACCEPTED_ANSWER = 15
W_REVIEW_POSTED = 1
W_VERIFIED_BUSINESS = 25


@dataclass(slots=True, frozen=True)
class ReputationSignals:
    answer_upvotes: int = 0
    thread_upvotes: int = 0
    accepted_answers: int = 0
    reviews_posted: int = 0
    verified_businesses_owned: int = 0

    def score(self) -> int:
        return max(
            0,
            self.answer_upvotes * W_ANSWER_UPVOTE
            + self.thread_upvotes * W_THREAD_UPVOTE
            + self.accepted_answers * W_ACCEPTED_ANSWER
            + self.reviews_posted * W_REVIEW_POSTED
            + self.verified_businesses_owned * W_VERIFIED_BUSINESS,
        )


# Keep the badge catalogue here so it's easy to extend without a migration.
BADGE_CATALOGUE: list[tuple[str, str, str, int]] = [
    ("newcomer", "Newcomer", "Joined the community", 0),
    ("contributor", "Contributor", "Earned 25 reputation points", 25),
    ("trusted", "Trusted", "Earned 100 reputation points", 100),
    ("local_expert", "Local Expert", "Earned 500 reputation points", 500),
]


def badges_for_score(score: int) -> list[str]:
    return [code for code, _, _, threshold in BADGE_CATALOGUE if score >= threshold]
