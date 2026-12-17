"""Contingency table, disproportionality measures and ranking.

Every number here is a ratio of reporting, never a risk to a patient.
"""

import math

import pandas as pd

from . import config


def cont_table(a: int, drug_total: int, event_total: int, n_total: int) -> dict:
    """Build the 2x2 table from four counts.

    a = drug and event, b = drug without event,
    c = event without drug, d = neither.
    """
    a = int(a)
    b = int(drug_total) - a
    c = int(event_total) - a
    d = int(n_total) - a - b - c
    if min(a, b, c, d) < 0:
        raise ValueError(f"Negative cell: a={a} b={b} c={c} d={d}")
    return {"a": a, "b": b, "c": c, "d": d}


def prr(a: int, b: int, c: int, d: int) -> float:
    """Proportional reporting ratio."""
    if (a + b) == 0 or (c + d) == 0 or c == 0:
        return float("nan")
    return (a / (a + b)) / (c / (c + d))


def ror(a: int, b: int, c: int, d: int) -> float:
    """Reporting odds ratio."""
    if b == 0 or c == 0:
        return float("nan")
    return (a * d) / (b * c)


def ror_ci(a: int, b: int, c: int, d: int, z: float = 1.96) -> tuple[float, float]:
    """95% confidence interval of the ROR. Zero cells give (nan, nan)."""
    if min(a, b, c, d) == 0:
        return float("nan"), float("nan")
    lr = math.log((a * d) / (b * c))
    se = math.sqrt(1 / a + 1 / b + 1 / c + 1 / d)
    return math.exp(lr - z * se), math.exp(lr + z * se)


def chi_square(a: int, b: int, c: int, d: int) -> float:
    """Pearson chi-square without continuity correction."""
    n = a + b + c + d
    denom = (a + b) * (c + d) * (a + c) * (b + d)
    if denom == 0:
        return float("nan")
    return n * (a * d - b * c) ** 2 / denom


def score_pair(a, drug_total, event_total, n_total,
               min_cases: int | None = None, min_prr: float | None = None,
               min_ci_lower: float | None = None) -> dict:
    """All measures for one drug-event pair.

    Thresholds default to the values in config, and stay local to the call.
    """
    if min_cases is None:
        min_cases = config.MIN_CASES
    if min_prr is None:
        min_prr = config.MIN_PRR
    if min_ci_lower is None:
        min_ci_lower = config.MIN_CI_LOWER
    t = cont_table(a, drug_total, event_total, n_total)
    a, b, c, d = t["a"], t["b"], t["c"], t["d"]
    lo, hi = ror_ci(a, b, c, d)
    out = {
        **t,
        "prr": prr(a, b, c, d),
        "ror": ror(a, b, c, d),
        "ci_low": lo,
        "ci_high": hi,
        "chi2": chi_square(a, b, c, d),
    }
    out["flag"] = bool(
        a >= min_cases
        and out["prr"] == out["prr"] and out["prr"] >= min_prr
        and lo == lo and lo > min_ci_lower
    )
    out["reconciles"] = (a + b + c + d) == int(n_total)
    return out


def score_all(pairs: pd.DataFrame, drug_totals: dict, event_totals: dict, n_total: int,
              min_cases: int | None = None, min_prr: float | None = None) -> pd.DataFrame:
    """Score every row of a drug-event table.

    pairs needs the columns: drug, event, a.
    """
    rows = []
    for r in pairs.itertuples(index=False):
        s = score_pair(r.a, drug_totals[r.drug], event_totals[r.event], n_total,
                       min_cases, min_prr)
        rows.append({"drug": r.drug, "event": r.event, **s})
    df = pd.DataFrame(rows)
    df["flag"] = df["flag"].astype(bool)
    df["reconciles"] = df["reconciles"].astype(bool)
    return df.sort_values(["flag", "prr"], ascending=[False, False]).reset_index(drop=True)
