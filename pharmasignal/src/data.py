"""Load the collected tables and score drug-event pairs for the dashboard."""

import json

import pandas as pd

from . import config, signals

CLASS = "All seven drugs"


def load_totals() -> dict:
    path = config.PROC_DIR / "totals.json"
    if not path.exists():
        raise FileNotFoundError(
            "No processed data yet. Run: python -m src.collect"
        )
    return json.loads(path.read_text(encoding="utf-8"))


def load_table(name: str) -> pd.DataFrame:
    path = config.PROC_DIR / f"{name}.csv"
    if not path.exists():
        raise FileNotFoundError("No processed data yet. Run: python -m src.collect")
    return pd.read_csv(path)


def scored_pairs(totals: dict, min_cases: int | None = None, min_prr: float | None = None) -> pd.DataFrame:
    """Score all 56 drug-event pairs, or the class-level version of them.

    Thresholds from config are used unless the dashboard passes its own.
    """
    pairs = load_table("pairs")
    df = signals.score_all(
        pairs,
        drug_totals=totals["drug_totals"],
        event_totals=totals["event_totals"],
        n_total=totals["n_total"],
        min_cases=min_cases,
        min_prr=min_prr,
    )

    # Class level: pool the seven medicines into one group.
    class_rows = []
    for event, a in totals["class_events"].items():
        s = signals.score_pair(a, totals["class_total"], totals["event_totals"][event],
                               totals["n_total"], min_cases, min_prr)
        class_rows.append({"drug": CLASS, "event": event, **s})
    cls = pd.DataFrame(class_rows).sort_values(["flag", "prr"], ascending=[False, False])
    return pd.concat([df, cls], ignore_index=True)


def pair_detail(totals: dict, drug: str, event: str,
                min_cases: int | None = None, min_prr: float | None = None) -> dict:
    """The four counts and measures for one selected pair."""
    if drug == CLASS:
        a = totals["class_events"][event]
        drug_total = totals["class_total"]
    else:
        pairs = load_table("pairs")
        row = pairs[(pairs["drug"] == drug) & (pairs["event"] == event)]
        a = int(row["a"].iloc[0]) if len(row) else 0
        drug_total = totals["drug_totals"][drug]
    out = signals.score_pair(a, drug_total, totals["event_totals"][event], totals["n_total"],
                             min_cases, min_prr)
    out.update({
        "drug": drug,
        "event": event,
        "drug_total": drug_total,
        "event_total": totals["event_totals"][event],
        "n_total": totals["n_total"],
    })
    return out
