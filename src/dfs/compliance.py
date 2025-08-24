"""Compliance gate."""
from __future__ import annotations

def ensure_compliance(task: str) -> None:
    if "scrape" in task.lower():
        raise ValueError("Scraping prohibited")
