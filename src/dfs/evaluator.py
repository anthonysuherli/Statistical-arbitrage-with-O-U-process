"""Evaluation agent."""
from __future__ import annotations
import json
import pandas as pd
from .utils import ensure_dir


def evaluate(slate_id: str, contest_id: str, sims_path: str, portfolio_path: str, stakes_path: str) -> str:
    sims = pd.read_parquet(sims_path)
    portfolio = pd.read_parquet(portfolio_path)
    stakes = pd.read_csv(stakes_path)
    report = {
        "num_candidates": int(sims.shape[0]),
        "portfolio_entries": int(portfolio.shape[0]),
        "total_staked": float(stakes["stake_usd"].sum()),
    }
    ensure_dir("outputs")
    path = f"outputs/report_{slate_id}_{contest_id}.json"
    with open(path, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
    return path
