"""Portfolio manager agent."""
from __future__ import annotations
from typing import Tuple, List, Dict
import numpy as np
import pandas as pd
from .utils import ensure_dir


def manage_portfolio(slate_id: str, contest_id: str, K: int, budget: float, kelly_fraction: float,
                     sims_path: str, exposure_cap: float = 0.6, hamming_min: int = 1) -> Tuple[str, str]:
    sims = pd.read_parquet(sims_path).sort_values("EV", ascending=False)
    selected: List[pd.Series] = []
    exposures: Dict[str, int] = {}
    for _, row in sims.iterrows():
        if len(selected) >= K:
            break
        players = set(row.players)
        # hamming distance check
        ok = True
        for s in selected:
            overlap = len(players.intersection(set(s.players)))
            if 8 - overlap < hamming_min:
                ok = False
                break
        if not ok:
            continue
        # exposure cap
        exceed = False
        for p in players:
            if exposures.get(p, 0) + 1 > exposure_cap * K:
                exceed = True
                break
        if exceed:
            continue
        selected.append(row)
        for p in players:
            exposures[p] = exposures.get(p, 0) + 1
    portfolio = pd.DataFrame(selected)
    ensure_dir("outputs")
    portfolio_path = f"outputs/portfolio_{slate_id}_{contest_id}.parquet"
    portfolio.to_parquet(portfolio_path, index=False)

    evs = np.clip(portfolio["EV"].values, a_min=0, a_max=None)
    if evs.sum() > 0:
        stakes = budget * kelly_fraction * evs / evs.sum()
    else:
        stakes = np.zeros_like(evs)
    stakes_df = pd.DataFrame({"lineup_id": portfolio["lineup_id"], "stake_usd": stakes})
    stakes_path = f"outputs/stakes_{slate_id}_{contest_id}.csv"
    stakes_df.to_csv(stakes_path, index=False)
    return portfolio_path, stakes_path
