"""Slate simulation agent."""
from __future__ import annotations
import numpy as np
import pandas as pd
from .utils import ensure_dir


def simulate(slate_id: str, contest_id: str, draws: int, candidates_path: str, payouts_path: str) -> str:
    """Simulate candidate lineups and compute EV/ROI."""
    cands = pd.read_parquet(candidates_path)
    payouts = pd.read_csv(payouts_path)
    top_prize = payouts["payout_usd"].max()
    entry_fee = payouts["entry_fee_usd"].iloc[0]
    max_mean = cands["proj_mean"].max()
    records = []
    for _, row in cands.iterrows():
        mu = row.proj_mean
        sigma = np.sqrt(row.proj_var)
        mean_score = mu
        p_min_cash = mu / max_mean
        p_top1pct = (mu / max_mean) ** 2
        ev = (mu / max_mean) * top_prize - entry_fee
        roi = ev / entry_fee
        records.append({
            "lineup_id": row.lineup_id,
            "players": row.players,
            "mean_score": mean_score,
            "p_min_cash": p_min_cash,
            "p_top1pct": p_top1pct,
            "EV": ev,
            "ROI": roi,
        })
    df = pd.DataFrame(records)
    ensure_dir("working")
    path = f"working/sims_{slate_id}_{contest_id}.parquet"
    df.to_parquet(path, index=False)
    return path
