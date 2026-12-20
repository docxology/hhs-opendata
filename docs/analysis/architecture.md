# Architecture Guide

## Design Principles

1. **Modular Subpackages** — Each analysis domain groups its section functions in a subpackage
2. **Shared Utilities** — Common config, formatting, I/O, and DB helpers in `utils/`
3. **Section Selection** — The orchestrator selects sections and passes results between the sections that depend on them
4. **CLI Orchestration** — [`main.py`](../../medicaid_analysis/main.py) dispatches sections in pipeline order and records timing and failures
5. **DuckDB Queries** — Section queries read the CSV in DuckDB before pandas transforms or plotting

## Package Layout

```
main.py (orchestrator)
  ├── medicaid_analysis/utils/
  ├── medicaid_analysis/eda/
  ├── medicaid_analysis/stats/
  ├── medicaid_analysis/providers/
  ├── medicaid_analysis/procedures/
  ├── medicaid_analysis/temporal/
  ├── medicaid_analysis/visualization/
  └── medicaid_analysis/fraud/
```

## Data Flow

```
CSV file (DuckDB reads directly)
    ↓
DuckDB SQL queries (via utils.db.query)
    ↓
pandas DataFrames (analysis/transforms)
    ↓
Analysis tables and summaries (CSV/JSON → output/)
Visualization (utils.savefig → plots/)
```

[`utils.db.query`](../../medicaid_analysis/utils/db.py) executes SQL on the
in-memory DuckDB connection and calls `fetchdf()` to return a pandas DataFrame.
This is the query-to-analysis boundary used by the orchestrated sections.

## Module Organization

The dispatcher passes the connection and CSV to each section function. It
passes earlier results as additional arguments where the function signature
requires them. Sections can write tables and figures using the shared
configuration and I/O helpers. The [module reference](modules.md) links each
function to its defining module.

## Section selection and failure

The [CLI dispatcher](../../medicaid_analysis/main.py) runs selected sections in
pipeline order, regardless of the order supplied to `--sections`. Omitting
`--sections` selects all sections. An explicit empty `--sections` selects
none. `--skip-fraud` excludes S33–S40 even if their numbers are selected.
Selection does not automatically add upstream sections.

| Selected section | Earlier result | Behavior if the result is unavailable |
| --- | --- | --- |
| S06, S09, S17, S20, S28 | S05 `cost_df` | Each selected consumer logs a skip when `cost_df` is `None`. |
| S32 | S01 `eda_result` | Logs a skip when `eda_result` is `None`. |
| S32 | Optional S22 `yoy_totals` | The executive summary can still run after S01. Its year-over-year panel has no bars without usable S22 values. |
| S40 | S33, S34, S35, S37, S38, S39 | The dispatcher substitutes an empty DataFrame for each unavailable input, so S40 can produce a partial composite. S36 is separate. |

The dispatcher passes results in memory during the same invocation. A
prerequisite omitted from the selection behaves like an unavailable result.
The [section catalog](sections.md) links the consumers and their outputs.

`run_section()` logs execution time on success and returns the section's
result. When an executed section raises an exception, it logs and records
the failure, returns `None`, and lets dispatch continue. The CLI exits with
status `1` if any executed section failed. A missing selected CSV also exits
with status `1`, before dispatch. A prerequisite skip alone does not
increment the failure count, so exit `0` does not attest completion of every
requested section. Outputs written before a failure may remain. Check the
section log and expected files for the run.

## Configuration

[`utils/config.py`](../../medicaid_analysis/utils/config.py) sets `BASE_DIR`
to `medicaid_analysis/` and `DATA_DIR` to `data/` at the repository root.
The [configuration guide](configuration.md#directory-structure) lists the
input defaults, output directories, and environment overrides.
