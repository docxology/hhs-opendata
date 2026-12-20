# Medicaid Provider Spending — Pipeline Overview

## What It Does

The pipeline provides 40 analysis sections for a compatible Medicaid provider
spending CSV. The [retained snapshot](https://github.com/docxology/hhs-opendata/tree/317c24bbdd823a89a85853982919b3735bcaaefd/medicaid_analysis)
records 227,083,361 input rows from January 2018 through December 2024. Its
tracked `output/100pct/` and `plots/100pct/` directories contain 57 CSVs and
43 PNGs, respectively, including subdirectories. These counts describe the
retained snapshot. The files produced by a new run also depend on section
selection and settings.

## Pipeline Architecture

```
medicaid_analysis/
├── main.py                 # CLI orchestrator
├── utils/                  # Config, formatting, I/O, DB (4 modules)
├── eda/                    # Exploratory data analysis (5 modules)
├── stats/                  # Statistical tests & models (6 modules)
├── providers/              # Provider behavior (7 modules)
├── procedures/             # HCPCS code analysis (4 modules)
├── temporal/               # Time-series analysis (5 modules)
├── visualization/          # Deep-dive charts (3 modules)
└── fraud/                  # Fraud detection (8 modules)
```

**Total: 42 implementation modules across 8 packages**, excluding package
initializers and top-level scripts.

## Raw input compatibility

The pipeline expects `data/medicaid-provider-spending.csv` at the repository
root by default. Its SQL uses the legacy count headers `TOTAL_CLAIMS` and
`TOTAL_UNIQUE_BENEFICIARIES`, plus the other fields in the
[data dictionary](analysis/data_dictionary.md). `CLAIM_FROM_MONTH` is a
`YYYY-MM` field in the input contract.

The [HHS Medicaid Provider Spending by HCPCS release page](https://opendata.hhs.gov/datasets/medicaid-provider-spending/)
currently lists release `2026-02-09`. Its [versioned release metadata](https://opendata.hhs.gov/data/page-exports/medicaid-provider-spending/2026-02-09/page.md)
defines `TOTAL_CLAIM_LINES` as a count of claim lines and `TOTAL_PATIENTS` as
the unique-beneficiary count within the published aggregate row. One claim
can contribute multiple lines. Renaming `TOTAL_CLAIM_LINES` to `TOTAL_CLAIMS`
would leave the denominator measured in claim lines. The pipeline has no
automatic column mapping. Verify the count definitions before treating a
download as compatible with the legacy input contract. HHS publishes separate
SHA-256 digests for the CSV and ZIP. Verify the exact
downloaded file against its corresponding digest, and record the release
identifier, retrieval date, and checksum of the compatible CSV actually
passed to the pipeline. The [archive replay](reproduce.md) verifies retained
output digests. The current publisher metadata applies to the currently
advertised release. The exact historical input and its checksum remain
unverified for the archived run.

## Quick Start

```bash
cd medicaid_analysis
uv sync --locked

# Full pipeline (all 40 sections)
uv run main.py

# Quick test with sample data
uv run main.py --sample

# Specific sections
uv run main.py --sections 1 5 32

# Skip fraud detection
uv run main.py --skip-fraud

# Use a separately identified compatible CSV
uv run main.py --csv /path/to/compatible.csv
```

See the [configuration guide](analysis/configuration.md#cli-options) for input
precedence, sampling, and output locations.

## Sections Overview

| Range | Package | Focus |
|---|---|---|
| S01–S05, S12 | `eda/` | Row counts, trends, top entities, cost efficiency |
| S06, S08–S09, S15, S17–S18, S31 | `stats/` | Anomalies, concentration, correlations, power law, Benford's |
| S07, S10, S13, S16, S24, S27, S29 | `providers/` | Billing patterns, diversity, growth, networks, specialization |
| S14, S23, S26, S30 | `procedures/` | HCPCS categories, co-occurrence, size, lifecycle |
| S11, S19, S21–S22, S25 | `temporal/` | Seasonality, intensity, rolling, YoY, velocity |
| S20, S28, S32 | `visualization/` | Distributions, outlier profiles, executive dashboard |
| S33–S40 | `fraud/` | Upcoding, velocity, phantom, clustering, cost outliers, relationships, temporal, composite scoring |

## Anomaly indicators

The package contains seven independent indicators and a composite scorer.
These are statistical screening signals. Review the data, denominators
and methodology before interpreting a flagged record.

1. **Upcoding** — Z-score deviation from peer pricing
2. **Velocity** — Sudden billing volume spikes
3. **Phantom** — Impossible claims/beneficiary ratios
4. **Clustering** — K-Means behavioral profiling
5. **Cost Outliers** — Within-HCPCS IQR outliers
6. **Relationships** — Concentrated billing-servicing pairs
7. **Temporal** — Low-entropy / high-CV patterns
8. **Composite** — Multi-signal risk scoring (Clean/Low/Medium/High)

The [archive replay](reproduce.md) verifies the bundled aggregate results
and stages manuscript inputs without processing the full raw CSV.

## Dependencies

The [project manifest](../medicaid_analysis/pyproject.toml) requires Python 3.12
or newer. It declares `duckdb`,
`matplotlib`, `numpy`, `pandas`, `polars`, `pytest`, `requests`,
`scikit-learn`, `scipy`, `seaborn`, and `tqdm` as direct dependencies.
`pytest` is the test runner. Use the [lockfile](../medicaid_analysis/uv.lock)
with `uv sync --locked` to install the pinned versions.
