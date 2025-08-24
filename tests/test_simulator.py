import pandas as pd
from dfs.simulator import simulate


def test_simulator_ev_increases(prepared):
    slate = prepared.slate_id
    base_path = simulate(slate, "contest_123", 100, f"working/candidates_{slate}.parquet",
                         "data/raw/contests/contest_123_payouts.csv")
    sims1 = pd.read_parquet(base_path)
    df = pd.read_csv("data/raw/contests/contest_123_payouts.csv")
    df["payout_usd"] *= 2
    df["contest_id"] = "contest_big"
    improved_path = "data/raw/contests/contest_big_payouts.csv"
    df.to_csv(improved_path, index=False)
    path2 = simulate(slate, "contest_big", 100, f"working/candidates_{slate}.parquet", improved_path)
    sims2 = pd.read_parquet(path2)
    assert sims2["EV"].mean() > sims1["EV"].mean()
