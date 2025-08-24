import pandas as pd
from dfs.schemas import DatasetRefs
from dfs.processor import ProcessorConfig, run_processor


def test_processor_outputs(prepared):
    slate = prepared.slate_id
    own = pd.read_csv(f"predictions/ownership_{slate}.csv")
    assert (own["ownership"] >= 0).all()
    assert abs(own["ownership"].sum() - 800) < 1e-6 or abs(own["ownership"].sum() - 800) < 1
    cands = pd.read_parquet(f"working/candidates_{slate}.parquet")
    assert len(cands) >= prepared.opt_M
    assert (cands["salary"] <= 50000).all()
    assert cands["players"].apply(len).eq(8).all()
