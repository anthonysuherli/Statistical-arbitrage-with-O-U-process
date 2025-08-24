"""Processor agent: feature engineering, modeling, and lineup generation."""
from __future__ import annotations
from dataclasses import dataclass
from typing import List, Dict
import numpy as np
import pandas as pd
from .utils import parse_positions, eligible, SLOTS, ensure_dir
from .harvester import DataHarvester
from .schemas import DatasetRefs


@dataclass
class ProcessorConfig:
    slate_id: str
    modes: List[str]
    datasets: DatasetRefs
    opt_M: int = 20
    hamming_min: int = 1
    seed: int = 0


def engineer_features(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["log_salary"] = np.log(df["salary"])
    df["value_per_1k"] = df["proj_points"] / (df["salary"] / 1000)
    df["usage_proxy"] = df["proj_points"] / df["proj_minutes"].clip(lower=1)
    df["is_home"] = (df["home_away"] == "home").astype(int)
    for pos in ["PG", "SG", "SF", "PF", "C"]:
        df[f"pos_{pos}"] = df["positions"].str.contains(pos).astype(int)
    df = pd.get_dummies(df, columns=["team", "opp"], drop_first=True)
    features = [
        "salary",
        "proj_points",
        "proj_minutes",
        "game_total",
        "spread",
        "pace",
        "log_salary",
        "value_per_1k",
        "usage_proxy",
        "is_home",
        "news_severity",
        "tag_chalk",
    ] + [c for c in df.columns if c.startswith("team_") or c.startswith("opp_") or c.startswith("pos_")]
    return df, df[features]


def _train_regressor(X: pd.DataFrame, y: pd.Series):
    try:
        from lightgbm import LGBMRegressor
        model = LGBMRegressor(n_estimators=20, learning_rate=0.1, random_state=0)
    except Exception:  # pragma: no cover - fallback
        from sklearn.linear_model import LinearRegression
        model = LinearRegression()
    model.fit(X, y)
    preds = model.predict(X)
    return model, preds


def run_processor(cfg: ProcessorConfig) -> Dict[str, str]:
    harvester = DataHarvester(cfg.datasets)
    data = harvester.load()
    players = data["players"].copy()
    players["positions_list"] = players["positions"].apply(parse_positions)
    df_full, X = engineer_features(players)
    outputs: Dict[str, str] = {}

    if "ownership" in cfg.modes:
        target = players["proj_points"] * 0.8
        model, preds = _train_regressor(X, target)
        preds = np.clip(preds, 0, None)
        preds *= 800 / preds.sum()
        out = pd.DataFrame({"player_id": players["player_id"], "ownership": preds})
        ensure_dir("predictions")
        path = f"predictions/ownership_{cfg.slate_id}.csv"
        out.to_csv(path, index=False)
        outputs["ownership"] = path

    if "outcomes" in cfg.modes:
        target = players["proj_points"]
        model, mu = _train_regressor(X, target)
        sigma = np.maximum(mu * 0.1, 1)
        out = pd.DataFrame({"player_id": players["player_id"], "mu": mu, "sigma": sigma})
        ensure_dir("predictions")
        path = f"predictions/outcomes_{cfg.slate_id}.csv"
        out.to_csv(path, index=False)
        outputs["outcomes"] = path

    if "optimize" in cfg.modes:
        own = pd.read_csv(f"predictions/ownership_{cfg.slate_id}.csv")
        outs = pd.read_csv(f"predictions/outcomes_{cfg.slate_id}.csv")
        df = players.merge(own, on="player_id").merge(outs, on="player_id")
        rng = np.random.default_rng(cfg.seed)
        lineups = []
        attempts = 0
        while len(lineups) < cfg.opt_M and attempts < 10000:
            attempts += 1
            chosen = []
            remaining = df.copy()
            for slot in SLOTS:
                elig = remaining[remaining["positions_list"].apply(lambda x: eligible(slot, x))]
                if elig.empty:
                    break
                row = elig.sample(1, random_state=int(rng.integers(0, 1e9)))
                chosen.append(row.iloc[0])
                remaining = remaining.drop(row.index)
            if len(chosen) != len(SLOTS):
                continue
            lineup_players = [r.player_id for r in chosen]
            salary = sum(r.salary for r in chosen)
            if salary > 50000:
                continue
            lineup_id = len(lineups)
            proj_mean = float(sum(r.mu for r in chosen))
            proj_var = float(sum((r.sigma) ** 2 for r in chosen))
            sum_own = float(sum(r.ownership for r in chosen))
            lineups.append({
                "lineup_id": lineup_id,
                "players": lineup_players,
                "salary": salary,
                "proj_mean": proj_mean,
                "proj_var": proj_var,
                "sum_own_pct": sum_own,
            })
        ensure_dir("working")
        path = f"working/candidates_{cfg.slate_id}.parquet"
        pd.DataFrame(lineups).to_parquet(path, index=False)
        outputs["candidates"] = path
    return outputs
