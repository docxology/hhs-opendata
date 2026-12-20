# AGENTS.md — AI Agent Guidelines

## Project Context

This repository analyses the **Medicaid Provider Spending** dataset from HHS Open Data.

- **Dataset URL:** <https://opendata.hhs.gov/datasets/medicaid-provider-spending/>
- **Default input path:** `data/medicaid-provider-spending.csv` at the repository root (git-ignored)
- **Analysis code:** `medicaid_analysis/`

## Legacy Pipeline Input Schema

The pipeline expects one aggregate row per billing provider, servicing provider,
HCPCS code, and service month. See the [data dictionary](docs/analysis/data_dictionary.md#column-definitions)
and the [input compatibility guide](docs/medicaid_analysis.md#raw-input-compatibility)
for the distinction between the expected headers and those advertised by HHS.
The [archive replay](docs/reproduce.md) verifies retained aggregate outputs for
January 2018 through December 2024. The exact historical raw input and its
suppression behavior are unverified.

| Column | Type | Notes |
|---|---|---|
| `BILLING_PROVIDER_NPI_NUM` | string | 10-digit NPI; may differ from servicing provider |
| `SERVICING_PROVIDER_NPI_NUM` | string | 10-digit NPI of the provider who delivered the service |
| `HCPCS_CODE` | string | Procedure code — look up at <https://www.cms.gov/medicare/coding-billing/healthcare-common-procedure-system> |
| `CLAIM_FROM_MONTH` | string | Service month in `YYYY-MM` format |
| `TOTAL_UNIQUE_BENEFICIARIES` | integer | Unique beneficiary count for the aggregate row |
| `TOTAL_CLAIMS` | integer | Aggregated claim count |
| `TOTAL_PAID` | float | USD; represents Medicaid reimbursement, not patient cost |

## Environment

- **Package manager:** Install locked analysis dependencies with `uv sync --locked` from `medicaid_analysis/`, then use `uv run` for analysis commands.
- **Python:** ≥ 3.12
- **Primary query engine:** DuckDB (SQL queries against the CSV directly)
- **Key libraries:** polars, pandas, matplotlib, seaborn, scikit-learn

## Conventions

1. **Analysis inputs** — The pipeline uses a compatible CSV or a sample derived from it. Integration tests that require the sample skip if it is absent. The archive replay reads retained aggregate outputs.
2. **DuckDB queries** — Pipeline SQL reads the CSV in DuckDB. The shared query helper returns pandas DataFrames.
3. **Output directories:**
   - `medicaid_analysis/plots/` — PNG visualisations. Set `MEDICAID_PLOTS_DIR` to override it.
   - `medicaid_analysis/output/` — generated CSV and JSON tables and summaries. Set `MEDICAID_OUTPUT_DIR` to override it.
   - See the [configuration guide](docs/analysis/configuration.md#directory-structure) for path resolution. These overrides apply to outputs only.
4. **Logging** — all scripts should log progress to stdout with timestamps.
5. **Reproducibility** — `medicaid_analysis/uv.lock` pins dependencies. The sample generator has no fixed seed, so repeated samples can differ.

## Key Analysis Questions

- What are the monthly and yearly spending trends?
- Which HCPCS codes account for the most Medicaid spending?
- Which providers (NPIs) bill the most, and do billing patterns vary by procedure?
- Are there statistical outliers (z-score > 3) in cost-per-beneficiary within specific procedure codes?
- How prevalent is third-party billing (billing NPI ≠ servicing NPI)?

## Working with the Data

```sql
-- Example: DuckDB query against the raw CSV
SELECT HCPCS_CODE, SUM(TOTAL_PAID) as total
FROM 'data/medicaid-provider-spending.csv'
GROUP BY HCPCS_CODE
ORDER BY total DESC
LIMIT 10;
```

```python
# Example: Polars lazy scan
import polars as pl
lf = pl.scan_csv("data/medicaid-provider-spending.csv")
top = lf.group_by("HCPCS_CODE").agg(pl.col("TOTAL_PAID").sum()).sort("TOTAL_PAID", descending=True).head(10).collect()
```

## File Responsibilities

| File | Purpose |
|---|---|
| `docs/README.md` | Maintained documentation and quick start |
| `AGENTS.md` | This file — AI agent context |
| `medicaid_analysis/main.py` | CLI orchestrator — all 40 sections (`--sections`, `--skip-fraud`, `--sample`, `--csv`) |
| `medicaid_analysis/run_multi_scale.py` | Runs the pipeline at 1/10/50/100% scales → `output/{1pct..100pct}/` |
| [`medicaid_analysis/create_sample.py`](medicaid_analysis/create_sample.py) | Uses DuckDB Bernoulli sampling. `--pct` accepts one or more percentages and defaults to 1, which writes `data/sample.csv`. See the [sampling guide](docs/analysis/configuration.md#creating-a-sample-dataset) for other output names. |
| `medicaid_analysis/pyproject.toml` | Dependencies and project metadata |
