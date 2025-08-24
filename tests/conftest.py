import pytest
from dfs.schemas import DatasetRefs
from dfs.processor import ProcessorConfig, run_processor
from dfs.simulator import simulate


@pytest.fixture(scope="session")
def prepared():
    slate = "2025-01-15"
    refs = DatasetRefs(
        players=f"data/raw/slates/{slate}/players.csv",
        payouts="data/raw/contests/contest_123_payouts.csv",
        hist="data/raw/historical/player_game_stats.parquet",
    )
    cfg = ProcessorConfig(slate, ["ownership", "outcomes", "optimize"], refs, opt_M=5, seed=0)
    run_processor(cfg)
    simulate(slate, "contest_123", 100, f"working/candidates_{slate}.parquet",
             "data/raw/contests/contest_123_payouts.csv")
    return cfg
