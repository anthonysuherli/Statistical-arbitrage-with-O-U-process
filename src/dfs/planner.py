"""Slate planner agent."""
from __future__ import annotations
from typing import List
from .schemas import SlatePlan


def plan_slate(slate_id: str, contests: List[str], K: int, target_pct: float,
               budget_usd: float, kelly_fraction: float) -> SlatePlan:
    """Create a slate plan."""
    return SlatePlan(
        slate_id=slate_id,
        contests=contests,
        K=K,
        target_pct=target_pct,
        budget_usd=budget_usd,
        kelly_fraction=kelly_fraction,
    )
