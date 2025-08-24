"""Pydantic schema definitions for DFS pipeline."""
from typing import List, Optional, Literal, Dict
from pydantic import BaseModel


class SlatePlan(BaseModel):
    slate_id: str
    contests: List[str]
    K: int
    target_pct: float
    budget_usd: float
    kelly_fraction: float


class DatasetRefs(BaseModel):
    players: str
    payouts: str
    hist: str
    dk_lineups: Optional[str] = None


class ProcessorJob(BaseModel):
    slate_id: str
    target: Literal["ownership", "outcomes", "optimize"]
    datasets: DatasetRefs
    config: str


class ModelRef(BaseModel):
    target: str
    path: str
    metrics: Dict[str, float]


class PredRef(BaseModel):
    target: str
    slate_id: str
    path: str


class CandidatesRef(BaseModel):
    slate_id: str
    path: str
    M: int


class SimsRef(BaseModel):
    slate_id: str
    contest_id: str
    path: str


class PortfolioRef(BaseModel):
    slate_id: str
    contest_id: str
    path: str


class StakesRef(BaseModel):
    slate_id: str
    contest_id: str
    path: str
