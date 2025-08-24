"""Utility helpers for DFS pipeline."""
from __future__ import annotations
from pathlib import Path
from typing import List


def ensure_dir(path: str) -> Path:
    """Ensure a directory exists and return its Path."""
    p = Path(path)
    p.mkdir(parents=True, exist_ok=True)
    return p


SLOTS = ["PG", "SG", "SF", "PF", "C", "G", "F", "UTIL"]


def parse_positions(pos: str) -> List[str]:
    return pos.split("/")


def eligible(slot: str, pos_list: List[str]) -> bool:
    if slot == "G":
        return any(p in ["PG", "SG"] for p in pos_list)
    if slot == "F":
        return any(p in ["SF", "PF"] for p in pos_list)
    if slot == "UTIL":
        return True
    return slot in pos_list
