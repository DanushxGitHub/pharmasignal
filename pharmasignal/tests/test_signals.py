"""Checks for the contingency table, the ratios and the flag rule."""

import math

import pandas as pd
import pytest

from src import config, signals


def test_worked_example_from_the_guide():
    """The example in the beginner's guide: a=100, b=900, c=200, d=9800."""
    t = signals.cont_table(a=100, drug_total=1000, event_total=300, n_total=11000)
    assert t == {"a": 100, "b": 900, "c": 200, "d": 9800}
    assert signals.prr(**t) == pytest.approx(5.0)
    assert signals.ror(**t) == pytest.approx(5.444, abs=1e-3)


def test_confidence_interval_contains_the_ratio():
    t = signals.cont_table(a=100, drug_total=1000, event_total=300, n_total=11000)
    lo, hi = signals.ror_ci(**t)
    assert lo < signals.ror(**t) < hi
    assert lo == pytest.approx(4.24, abs=0.02)


def test_reconciliation_counts_every_report_once():
    d = signals.score_pair(100, 1000, 300, 11000)
    assert d["reconciles"] is True
    assert d["a"] + d["b"] + d["c"] + d["d"] == 11000


def test_zero_cell_gives_unavailable_interval():
    d = signals.score_pair(0, 500, 200, 11000)
    assert d["ror"] == 0
    assert d["ci_low"] != d["ci_low"]  # nan: the interval needs a non-zero cell
    assert d["flag"] is False


def test_flag_needs_count_and_thresholds():
    strong = signals.score_pair(100, 1000, 300, 11000)
    assert strong["flag"] is True
    small = signals.score_pair(4, 1000, 300, 11000)
    assert small["flag"] is False, "a below the minimum must not be flagged"
    weak = signals.score_pair(100, 20000, 300, 80000)
    assert weak["prr"] < config.MIN_PRR
    assert weak["flag"] is False


def test_negative_cell_is_rejected():
    with pytest.raises(ValueError):
        signals.cont_table(a=100, drug_total=50, event_total=300, n_total=20000)


def test_ranking_puts_flagged_pairs_first():
    pairs = pd.DataFrame({
        "drug": ["A", "B"],
        "event": ["E1", "E2"],
        "a": [100, 5],
    })
    out = signals.score_all(pairs, {"A": 1100, "B": 1100}, {"E1": 400, "E2": 300}, 20000)
    assert out.iloc[0]["drug"] == "A"
    assert bool(out.iloc[0]["flag"]) is True
