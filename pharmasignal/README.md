# PharmaSignal — ADR signal detection dashboard

MCA data science project. The tool reads public FDA adverse event reports,
counts how often a drug-event pair is reported, scores each pair, and ranks
possible safety signals for review.

**Case study:** immune checkpoint inhibitors (cancer immunotherapy drugs):
ipilimumab, nivolumab, pembrolizumab, atezolizumab, durvalumab, avelumab,
cemiplimab, against eight immune-related events: rash, colitis, pneumonitis,
thyroid problems, liver injury, hypophysitis, adrenal insufficiency and
new-onset diabetes.

The events belong to the drug mechanism, not to the cancer. Tumour growth,
metastasis and death are not scored, so the disease itself cannot create a
signal.

**Research tool only.** It does not diagnose patients and it does not prove
that a drug caused an event.

## Quick start

Run every command from the repo root.

```bash
pip install -r requirements.txt
python -m src.collect          # download the counts (cached in data/raw/openfda)
streamlit run streamlit_app.py # open http://127.0.0.1:8501
pytest -q                      # checks for the ratios and the flag rule
```

The processed tables in `data/processed/` are already in the repo, so the
site starts without running `collect`. Run `collect` only to rebuild the
tables or to refresh the data.

## Deploy on Streamlit Community Cloud

1. Push this folder to a GitHub repository.
2. On share.streamlit.io, pick the repository.
3. Set the main file to `streamlit_app.py`.
4. Click Deploy. `requirements.txt` installs the packages. The theme comes
   from `.streamlit/config.toml`.

## What it does

1. Collects FAERS counts from the openFDA drug event API for the seven
   medicines and eight events, with a fixed period.
2. Builds the 2×2 table for each pair and calculates PRR, ROR, the ROR 95%
   confidence interval and Pearson chi-square.
3. Flags and ranks pairs with adjustable thresholds
   (a ≥ 5, PRR ≥ 2, ROR lower bound > 1 by default).
4. Shows the result in a dashboard with trends, a reporting profile, a year
   view and CSV/PNG export.

The site has three pages:

1. **Home** — what the tool does, the data, the method and the limits. The
   year selector shows reports per medicine for one year, or a line for all
   years. Each view has an Expand/Collapse panel and a Plotly chart with
   download.
2. **Inputs** — the values fixed before counting (source, period, suspect
   filter, event terms), then the medicine, the event and the flag rule.
3. **Visualisation** — the four counts, the ratios, the ranking, the charts,
   the trend and the reporting profile.

## Folder

```
pharmasignal/
|-- README.md               this file
|-- requirements.txt        package list
|-- streamlit_app.py        entry point for Streamlit Cloud (runs src/app.py)
|-- .gitignore
|-- .streamlit/config.toml  dark theme and server settings
|-- src/
|   |-- config.py           medicine list, event terms, period, thresholds, rules
|   |-- collect.py          calls the openFDA API, caches answers, writes tables
|   |-- signals.py          2x2 table, PRR, ROR, interval, chi-square, ranking
|   |-- data.py             loads the tables and scores the pairs
|   `-- app.py              the three-page website
|-- tests/test_signals.py   worked example, zero cells, flag rule, ranking
|-- data/
|   |-- README.md           source, queries and data limits
|   `-- processed/
|       |-- pairs.csv             drug-event counts (a)
|       |-- totals.json           totals for the period
|       |-- trends.csv            reports per event per year
|       |-- demographics.csv      age, sex and seriousness profile per event
|       |-- drug_years.csv        reports per medicine per year
|       `-- class_years.csv       reports for all seven medicines per year
|-- scripts/make_pdf.py     builds docs/PharmaSignal_Data_Path.pdf
`-- docs/                   the guide, handbook, focus note, data path, notes
```

`data/raw/` is not in the repo. `python -m src.collect` fills it with one
saved openFDA answer per query (357 files) and makes no new API calls on a
second run.

## Method

| Rule | Setting | Defect it removes |
|---|---|---|
| Period | 2015-01-01 to 2026-12-31 | Two different windows |
| Suspect drug | Medicine listed as suspect | Co-medication bias |
| Drug names | Generic name plus brand names | Free-text drug spelling |
| Comparison group | All other eligible reports | Hand-picked groups |
| Event terms | Fixed MedDRA term list per event | One event under many names |
| Counting | One report counts once per pair | Repeated mentions |
| Flag | a ≥ 5, PRR ≥ 2, CI lower > 1 | Unstable ratios from tiny counts |

Formulas:

- PRR = [a/(a+b)] / [c/(c+d)]
- ROR = (a·d)/(b·c)
- CI = exp(log ROR ± 1.96·sqrt(1/a + 1/b + 1/c + 1/d))
- chi-square = N(ad−bc)² / [(a+b)(c+d)(a+c)(b+d)]

Every table shows a, b, c, d and the check a + b + c + d = eligible reports.

## Results from the collected data

All seven medicines pooled, 2015-01-01 to 2026-12-31, suspect-drug filter.
277,199 reports name a checkpoint inhibitor and 16,063,555 reports are eligible
in total.

| Event | a | PRR | ROR | ROR 95% CI | Flag |
|---|---|---|---|---|---|
| Hypophysitis | 3,142 | 219.8 | 222.3 | 205.8–240.2 | review |
| Adrenal insufficiency | 5,506 | 36.8 | 37.5 | 36.2–38.8 | review |
| Thyroid problems | 13,419 | 17.6 | 18.5 | 18.1–18.8 | review |
| Pneumonitis | 13,251 | 14.7 | 15.4 | 15.1–15.7 | review |
| Colitis | 11,798 | 7.6 | 7.9 | 7.8–8.1 | review |
| Liver injury | 13,459 | 4.5 | 4.7 | 4.6–4.8 | review |
| New-onset diabetes | 5,322 | 2.9 | 2.9 | 2.8–3.0 | review |
| Rash | 16,577 | 1.2 | 1.2 | 1.2–1.2 | not flagged |

Seven events are flagged, which matches the immune-related reactions on the
drug labels. Rash is **not** flagged even though it is reported very often:
rashes are common across almost all medicines, so the ratio is close to 1.
That is the result the method should give, and the dashboard shows it instead
of hiding it.

Example pair: pembrolizumab with colitis, a = 4,088, b = 103,755,
c = 95,720, d = 15,859,992. PRR = 6.32, ROR = 6.53 (95% CI 6.32–6.74),
chi-square = 17,662. a + b + c + d equals the eligible report count.

## Limitations

1. Reports are not rates: there is no denominator of treated patients.
2. Under-reporting: a missing signal is not proof of safety.
3. Stimulated reporting: news and label changes raise counts.
4. Many medicines at once: cancer patients take several drugs.
5. The comparison group contains other cancer drugs, which weakens real signals.
6. Class pooling hides within-class differences (anti-CTLA-4 against anti-PD-1).
7. Thresholds are project choices, not regulatory standards.
8. The API applies the suspect filter to the report, not to one drug row.

## Machine learning

Not included. A model needs reference labels from outside FAERS. Without them
an accuracy figure would be invented, so the statistical ranking is the
finished scope and machine learning is future work. The plan: label-listed
reactions as labels, train on earlier years, test on the latest year, compare
with the PRR/ROR baseline on precision, recall, F1 and AUPRC.

## Data

See `data/README.md` for the source, the query list and the data limits.

## References

- openFDA drug adverse event API and documentation
- FDA FAERS quarterly data and data dictionary
- Schreier et al. (2024), machine learning-based ADR detection
- WHO pharmacovigilance overview
