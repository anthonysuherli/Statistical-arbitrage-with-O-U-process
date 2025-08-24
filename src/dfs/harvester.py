"""Data harvester agent."""
from __future__ import annotations
from pathlib import Path
from typing import Dict
import pandas as pd
from .schemas import DatasetRefs
from .utils import ensure_dir


class DataHarvester:
    """Loads local datasets for a slate."""

    def __init__(self, refs: DatasetRefs):
        self.refs = refs

    def load(self) -> Dict[str, pd.DataFrame]:
        players = pd.read_csv(self.refs.players)
        payouts = pd.read_csv(self.refs.payouts)
        hist_path = Path(self.refs.hist)
        if hist_path.exists():
            hist = pd.read_parquet(hist_path)
        else:
            # generate tiny synthetic history based on players
            ensure_dir(hist_path.parent)
            hist = players[["player_id", "team", "opp"]].copy()
            hist["date"] = "2024-01-01"
            hist["game_id"] = range(len(hist))
            hist["minutes"] = players["proj_minutes"]
            hist["fpts_dk"] = players["proj_points"]
            hist["usage_pct"] = 20
            hist["pace"] = players["pace"]
            hist["game_total"] = players["game_total"]
            hist["spread"] = players["spread"]
            hist.to_parquet(hist_path, index=False)
        return {"players": players, "payouts": payouts, "hist": hist}
