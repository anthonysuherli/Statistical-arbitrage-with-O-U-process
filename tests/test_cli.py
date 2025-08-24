import os
import subprocess


def test_cli_end_to_end():
    slate = "2025-01-15"
    contest = "contest_123"
    subprocess.run([
        "python", "-m", "dfs.cli", "processor", "run", "--slate", slate,
        "--modes", "ownership", "--modes", "outcomes", "--modes", "optimize"
    ], check=True)
    subprocess.run([
        "python", "-m", "dfs.cli", "simulate", "run", "--slate", slate,
        "--contest", contest, "--draws", "100"
    ], check=True)
    subprocess.run([
        "python", "-m", "dfs.cli", "portfolio", "manage", "--slate", slate,
        "--contest", contest, "--K", "10", "--budget", "200", "--kelly", "0.5"
    ], check=True)
    assert os.path.exists(f"outputs/portfolio_{slate}_{contest}.parquet")
    assert os.path.exists(f"outputs/stakes_{slate}_{contest}.csv")
