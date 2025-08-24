"""LangGraph wiring."""
from __future__ import annotations
from langgraph.graph import Graph, END
from .planner import plan_slate
from .compliance import ensure_compliance
from .harvester import DataHarvester
from .processor import ProcessorConfig, run_processor
from .simulator import simulate
from .portfolio_manager import manage_portfolio
from .evaluator import evaluate
from .schemas import DatasetRefs


def build_graph() -> Graph:
    g = Graph()

    def planner_node(state):
        plan = plan_slate(state["slate_id"], state["contests"], state["K"],
                          state["target_pct"], state["budget"], state["kelly"])
        state["plan"] = plan
        return state

    def compliance_node(state):
        ensure_compliance("harvest")
        return state

    def harvest_node(state):
        refs = DatasetRefs(**state["datasets"])
        harvester = DataHarvester(refs)
        state["data"] = harvester.load()
        return state

    def processor_node(state):
        cfg = ProcessorConfig(state["plan"].slate_id, ["outcomes", "ownership", "optimize"],
                              DatasetRefs(**state["datasets"]))
        run_processor(cfg)
        state["candidates_path"] = f"working/candidates_{state['plan'].slate_id}.parquet"
        return state

    def simulate_node(state):
        contest = state["plan"].contests[0]
        state["sims_path"] = simulate(state["plan"].slate_id, contest, 1000,
                                       state["candidates_path"], state["datasets"]["payouts"])
        return state

    def portfolio_node(state):
        contest = state["plan"].contests[0]
        p_path, s_path = manage_portfolio(state["plan"].slate_id, contest,
                                          state["plan"].K, state["plan"].budget_usd,
                                          state["plan"].kelly_fraction, state["sims_path"])
        state["portfolio_path"] = p_path
        state["stakes_path"] = s_path
        return state

    def evaluator_node(state):
        contest = state["plan"].contests[0]
        state["report_path"] = evaluate(state["plan"].slate_id, contest,
                                          state["sims_path"], state["portfolio_path"],
                                          state["stakes_path"])
        return END

    g.add_node("planner", planner_node)
    g.add_node("compliance", compliance_node)
    g.add_node("harvester", harvest_node)
    g.add_node("processor", processor_node)
    g.add_node("simulator", simulate_node)
    g.add_node("portfolio", portfolio_node)
    g.add_node("evaluator", evaluator_node)

    g.add_edge("planner", "compliance")
    g.add_edge("compliance", "harvester")
    g.add_edge("harvester", "processor")
    g.add_edge("processor", "simulator")
    g.add_edge("simulator", "portfolio")
    g.add_edge("portfolio", "evaluator")

    g.set_entry_point("planner")
    return g
