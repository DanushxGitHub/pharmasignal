"""Collect FAERS counts from the openFDA drug event API.

The API returns the same reports as the FDA quarterly ASCII files, but as
aggregate counts. Each query is saved to data/raw/openfda/ so the numbers can
be rebuilt and checked later.

Run:  python -m src.collect
"""

import hashlib
import json
import time
import urllib.error
import urllib.parse
import urllib.request

import pandas as pd

from . import config

PERIOD = f"receivedate:[{config.PERIOD_START} TO {config.PERIOD_END}]"


def _get(search: str, retries: int = 5) -> int:
    """Return the number of matching reports for one search string."""
    url = config.API_URL + "?search=" + urllib.parse.quote(
        search, safe=':()"[]+<>*'
    ) + "&limit=1"
    for attempt in range(retries):
        try:
            with urllib.request.urlopen(url, timeout=90) as r:
                return int(json.load(r)["meta"]["results"]["total"])
        except urllib.error.HTTPError as e:
            if e.code == 404:  # openFDA: no matches found
                return 0
            if e.code == 429:
                time.sleep(5 * (attempt + 1))
                continue
            raise
        except (urllib.error.URLError, TimeoutError):
            time.sleep(3 * (attempt + 1))
    raise RuntimeError(f"Query failed after {retries} tries: {search}")


def _cached(search: str) -> int:
    """Same as _get, but keep every answer on disk."""
    config.RAW_DIR.mkdir(parents=True, exist_ok=True)
    key = hashlib.sha1(search.encode()).hexdigest()[:16]
    path = config.RAW_DIR / f"{key}.json"
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))["total"]
    time.sleep(config.REQUEST_PAUSE)
    total = _get(search)
    path.write_text(
        json.dumps({"search": search, "total": total,
                    "collected": time.strftime("%Y-%m-%d %H:%M:%S")},
                   indent=1),
        encoding="utf-8",
    )
    return total


def drug_search(generic: str) -> str:
    """Suspect-drug search for one medicine: generic name or any brand name."""
    brands = config.DRUGS[generic]
    parts = [f'patient.drug.openfda.generic_name:"{generic.upper()}"']
    parts += [f'patient.drug.medicinalproduct:"{b}"' for b in brands]
    return "(" + " OR ".join(parts) + ') AND patient.drug.drugcharacterization:"1"'


def class_search() -> str:
    parts = []
    for generic, brands in config.DRUGS.items():
        parts.append(f'patient.drug.openfda.generic_name:"{generic.upper()}"')
        parts += [f'patient.drug.medicinalproduct:"{b}"' for b in brands]
    return "(" + " OR ".join(parts) + ') AND patient.drug.drugcharacterization:"1"'


def event_search(event: str) -> str:
    terms = config.EVENTS[event]
    return "(" + " OR ".join(
        f'patient.reaction.reactionmeddrapt:"{t}"' for t in terms
    ) + ")"


def collect() -> None:
    N = _cached(PERIOD)
    print(f"Eligible reports in period: {N:,}")

    drug_totals = {}
    for generic in config.DRUGS:
        drug_totals[generic] = _cached(f"{drug_search(generic)} AND {PERIOD}")
        print(f"  {generic:<16} {drug_totals[generic]:>8,}")

    event_totals = {}
    for event in config.EVENTS:
        event_totals[event] = _cached(f"{event_search(event)} AND {PERIOD}")
        print(f"  {event:<22} {event_totals[event]:>8,}")

    class_total = _cached(f"{class_search()} AND {PERIOD}")
    class_events = {}
    for event in config.EVENTS:
        class_events[event] = _cached(f"{class_search()} AND {event_search(event)} AND {PERIOD}")
    print(f"  {'all seven drugs':<16} {class_total:>8,}")

    pairs = []
    for generic in config.DRUGS:
        for event in config.EVENTS:
            a = _cached(f"{drug_search(generic)} AND {event_search(event)} AND {PERIOD}")
            pairs.append({"drug": generic, "event": event, "a": a})
    print(f"Drug-event pairs: {len(pairs)}")

    # Trend by year, at class level.
    trends = []
    for event in config.EVENTS:
        for year in config.YEARS:
            win = f"receivedate:[{year}0101 TO {year}1231]"
            c = _cached(f"{class_search()} AND {event_search(event)} AND {win}")
            trends.append({"event": event, "year": year, "count": c})
            allc = _cached(f"{win} AND patient.drug.drugcharacterization:\"1\"")
            trends[-1]["all_reports"] = allc

    # Age and sex profile of each event inside the drug class.
    demos = []
    for event in config.EVENTS:
        for group, (lo, hi) in config.AGE_GROUPS.items():
            c = _cached(
                f'{class_search()} AND {event_search(event)} AND {PERIOD} '
                f"AND patient.patientonsetage:[{lo} TO {hi}]"
            )
            demos.append({"event": event, "dimension": "Age group", "value": group, "count": c})
        for code, label in (("1", "Male"), ("2", "Female")):
            c = _cached(
                f'{class_search()} AND {event_search(event)} AND {PERIOD} '
                f'AND patient.patientsex:"{code}"'
            )
            demos.append({"event": event, "dimension": "Sex", "value": label, "count": c})
        for code, label in (("1", "Serious"), ("2", "Not serious")):
            c = _cached(
                f'{class_search()} AND {event_search(event)} AND {PERIOD} '
                f'AND serious:"{code}"'
            )
            demos.append({"event": event, "dimension": "Seriousness", "value": label, "count": c})

    config.PROC_DIR.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(pairs).to_csv(config.PROC_DIR / "pairs.csv", index=False)
    pd.DataFrame(trends).to_csv(config.PROC_DIR / "trends.csv", index=False)
    pd.DataFrame(demos).to_csv(config.PROC_DIR / "demographics.csv", index=False)
    (config.PROC_DIR / "totals.json").write_text(json.dumps({
        "n_total": N,
        "drug_totals": drug_totals,
        "event_totals": event_totals,
        "class_total": class_total,
        "class_events": class_events,
        "period": [config.PERIOD_START, config.PERIOD_END],
        "collected": time.strftime("%Y-%m-%d %H:%M:%S"),
    }, indent=1), encoding="utf-8")
    print(f"Wrote tables to {config.PROC_DIR}")


def collect_drug_years() -> None:
    """Reports per medicine and for the whole class, per year (suspect drug)."""
    drugs, classes = [], []
    for year in config.YEARS:
        win = f"receivedate:[{year}0101 TO {year}1231]"
        for generic in config.DRUGS:
            c = _cached(f"{drug_search(generic)} AND {win}")
            drugs.append({"drug": generic, "year": year, "reports": c})
        classes.append({"year": year, "reports": _cached(f"{class_search()} AND {win}")})
    config.PROC_DIR.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(drugs).to_csv(config.PROC_DIR / "drug_years.csv", index=False)
    pd.DataFrame(classes).to_csv(config.PROC_DIR / "class_years.csv", index=False)
    print(f"Wrote {len(drugs)} drug-year rows and {len(classes)} class-year rows")


if __name__ == "__main__":
    collect()
    collect_drug_years()
