from collections import Counter
import pandas as pd
from dfs.portfolio_manager import manage_portfolio


def test_portfolio_constraints(prepared):
    slate = prepared.slate_id
    contest = "contest_123"
    sims_path = f"working/sims_{slate}_{contest}.parquet"
    manage_portfolio(slate, contest, K=3, budget=100, kelly_fraction=0.5, sims_path=sims_path,
                     exposure_cap=0.5, hamming_min=2)
    portfolio = pd.read_parquet(f"outputs/portfolio_{slate}_{contest}.parquet")
    assert len(portfolio) <= 3
    lineups = portfolio["players"].tolist()
    for i in range(len(lineups)):
        for j in range(i + 1, len(lineups)):
            overlap = len(set(lineups[i]).intersection(set(lineups[j])))
            assert 8 - overlap >= 2
    cnt = Counter()
    for l in lineups:
        for p in l:
            cnt[p] += 1
    cap = int(0.5 * 3)
    for v in cnt.values():
        assert v <= cap
