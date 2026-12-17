# Data notes

## Source

- **System:** FDA Adverse Event Reporting System (FAERS).
- **Access:** openFDA drug event API, `https://api.fda.gov/drug/event.json`.
  The API serves the same reports as the FDA quarterly ASCII files.
- **Why the API:** the quarterly zip files downloaded at about 30 KB/s from
  `fis.fda.gov` (about 40 minutes per quarter). The API returns the same counts
  in seconds and answers can be stored and re-checked.
- **Period:** receivedate 2015-01-01 to 2026-12-31.
- **Collected:** see `data/processed/totals.json` field `collected`.
- **Raw answers:** `data/raw/openfda/*.json`. Each file stores the exact search
  string, the count and the time of the call. The file name is a hash of the
  search string.

## What one number means

Each count is a number of **reports**, not patients. One patient can send more
than one report, and one report can list many medicines and many events.

## Queries run

| Group | Query | Count |
|---|---|---|
| Eligible reports | `receivedate:[20150101 TO 20261231]` | see totals.json |
| Medicine totals | generic name OR brand names, suspect-drug filter | 7 |
| Event totals | fixed MedDRA term list per event | 8 |
| Drug-event pairs | medicine AND event AND period | 56 |
| Class totals | all seven medicines together | 9 |
| Trend | class AND event AND year | 8 x 12 |
| Profile | class AND event AND age group / sex / seriousness | 8 x 9 |
| Medicine by year | medicine AND year (suspect drug) | 7 x 12 |
| Class by year | all seven medicines AND year (suspect drug) | 12 |

The last two groups are written to `processed/drug_years.csv` and
`processed/class_years.csv`. The Home page uses them for the year selector.

Rebuild everything with:

```bash
python -m src.collect
```

Answers are cached, so a second run makes no new calls.

## Limits of this data route

- The API filters the **report**, not the drug row. A suspect-drug filter on a
  report can still match a report where a different drug is the main suspect.
- FAERS applies its own case-version handling in the API data. This project
  does not re-run de-duplication.
- Age and sex are missing in many reports. Unknown values are not filled in.
