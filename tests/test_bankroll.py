import pandas as pd
from dfs.portfolio_manager import manage_portfolio


def test_bankroll_allocation(prepared):
    slate = prepared.slate_id
    contest = "contest_123"
    sims_path = f"working/sims_{slate}_{contest}.parquet"
    manage_portfolio(slate, contest, K=3, budget=90, kelly_fraction=0.5, sims_path=sims_path)
    stakes = pd.read_csv(f"outputs/stakes_{slate}_{contest}.csv")
    assert stakes["stake_usd"].sum() <= 90
    portfolio = pd.read_parquet(f"outputs/portfolio_{slate}_{contest}.parquet")
    df = portfolio.merge(stakes, on="lineup_id").sort_values("EV")
    assert df["stake_usd"].is_monotonic_increasing
