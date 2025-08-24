"""Command line interface for DFS pipeline."""
from __future__ import annotations
import json
from pathlib import Path
from typing import List
import typer
import yaml
from .schemas import DatasetRefs
from .planner import plan_slate
from .processor import ProcessorConfig, run_processor
from .simulator import simulate
from .portfolio_manager import manage_portfolio
from .late_swap import late_swap
from .evaluator import evaluate

app = typer.Typer()
planner_app = typer.Typer()
processor_app = typer.Typer()
sim_app = typer.Typer()
portfolio_app = typer.Typer()
late_app = typer.Typer()
eval_app = typer.Typer()

app.add_typer(planner_app, name="planner")
app.add_typer(processor_app, name="processor")
app.add_typer(sim_app, name="simulate")
app.add_typer(portfolio_app, name="portfolio")
app.add_typer(late_app, name="late-swap")
app.add_typer(eval_app, name="eval")


@planner_app.command("run")
def planner_run(slate: str, contests: List[str], K: int, budget: float, kelly: float, target_pct: float):
    plan = plan_slate(slate, contests, K, target_pct, budget, kelly)
    typer.echo(plan.json())


@processor_app.command("run")
def processor_run(slate: str, modes: List[str], config: str = "config/config.yaml",
                  opt_m: int = 20, opt_hamming_min: int = 1):
    cfg_yaml = yaml.safe_load(Path(config).read_text())
    refs = DatasetRefs(
        players=f"data/raw/slates/{slate}/players.csv",
        payouts=f"data/raw/contests/contest_123_payouts.csv",
        hist="data/raw/historical/player_game_stats.parquet",
    )
    cfg = ProcessorConfig(slate, modes, refs, opt_M=opt_m, hamming_min=opt_hamming_min,
                          seed=cfg_yaml.get("default_seed", 0))
    run_processor(cfg)


@sim_app.command("run")
def simulate_run(slate: str, contest: str, draws: int = 1000):
    candidates_path = f"working/candidates_{slate}.parquet"
    payouts_path = f"data/raw/contests/{contest}_payouts.csv"
    simulate(slate, contest, draws, candidates_path, payouts_path)


@portfolio_app.command("manage")
def portfolio_manage(slate: str, contest: str, K: int, budget: float, kelly: float,
                     target_pct: float = 0.99):
    sims_path = f"working/sims_{slate}_{contest}.parquet"
    manage_portfolio(slate, contest, K, budget, kelly, sims_path)


@late_app.command("run")
def late_swap_run(slate: str, lockfile: str):
    late_swap(slate, lockfile)


@eval_app.command("report")
def eval_report(slate: str, contest: str):
    sims_path = f"working/sims_{slate}_{contest}.parquet"
    portfolio_path = f"outputs/portfolio_{slate}_{contest}.parquet"
    stakes_path = f"outputs/stakes_{slate}_{contest}.csv"
    path = evaluate(slate, contest, sims_path, portfolio_path, stakes_path)
    typer.echo(Path(path).read_text())


if __name__ == "__main__":
    app()
