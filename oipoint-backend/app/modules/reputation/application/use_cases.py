"""Reputation use cases."""

from __future__ import annotations

from uuid import UUID

from app.modules.reputation.application.scoring import badges_for_score
from app.modules.reputation.infra.repository import ReputationRepository


def recalc_user_reputation(*, repo: ReputationRepository, user_id: UUID) -> int:
    signals = repo.signals_for(user_id)
    score = signals.score()
    repo.set_score(user_id, score)
    for code in badges_for_score(score):
        repo.award_badge(user_id, code)
    return score
