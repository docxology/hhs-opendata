# Configuration Guide

## Environment Setup

### Prerequisites

- Python 3.12+
- [uv](https://docs.astral.sh/uv/) package manager

### Installation

```bash
cd medicaid_analysis
uv sync --locked
```

## Directory Structure

[`utils/config.py`](../../medicaid_analysis/utils/config.py) resolves the
default paths from its location in the source tree. Run the commands in this guide
from `medicaid_analysis/`.

| Path | Purpose | Default |
|---|---|---|
| `BASE_DIR` | Analysis package directory | `medicaid_analysis/`, resolved from `config.py` |
| `DATA_DIR` | Raw CSV directory | `data/` at the repository root |
| `OUTPUT_DIR` | Generated analysis tables and summaries (CSV and JSON) | `medicaid_analysis/output/`, overridden by `MEDICAID_OUTPUT_DIR` |
| `PLOTS_DIR` | Generated plots | `medicaid_analysis/plots/`, overridden by `MEDICAID_PLOTS_DIR` |
| `FULL_CSV` | Full raw dataset | `DATA_DIR / "medicaid-provider-spending.csv"` |
| `SAMPLE_CSV` | Default sample | `DATA_DIR / "sample.csv"` |

Set the environment variables before launch. A relative override is resolved
from the process's working directory. The output and plot overrides do not
change the input directory.

## CLI Options

```
usage: main.py [-h] [--sections [SECTIONS ...]] [--skip-fraud] [--sample] [--csv CSV]

Options:
  --sections N [N ...]  Run specific section numbers (default: all 40)
  --skip-fraud          Skip fraud detection sections 33-40
  --sample              Use sample.csv instead of full dataset
  --csv CSV             Path to a specific CSV file to analyse
```

[`main.py`](../../medicaid_analysis/main.py) uses an explicit `--csv` path
first, then the default sample with `--sample`, then the full CSV. An input
path given to `--csv` is relative to the current directory if it is not
absolute. See the [pipeline overview](../medicaid_analysis.md#raw-input-compatibility)
for the expected count columns and the published release distinction.

### Examples

```bash
# Full pipeline
uv run main.py

# Only EDA sections
uv run main.py --sections 1 2 3 4 5

# Quick test with sample data
uv run main.py --sample --sections 1 5 32

# Everything except fraud
uv run main.py --skip-fraud

# Only fraud detection
uv run main.py --sections 33 34 35 36 37 38 39 40
```

## Logging

Logging is configured via `utils/config.py`:

- **Level**: `INFO`
- **Format**: `HH:MM:SS  LEVEL     message`
- **Logger name**: `medicaid`

Each section logs:

- Section banner (`═══ N. Title ═══`)
- Key metrics and summary statistics
- Output file paths (CSV, JSON, and PNG)
- Timing information

## Output Organization

```
output/
├── 01_summary_statistics.csv       # + 01_numeric_summary.csv, 01_eda_summary.json
├── 02_monthly_trends.csv
├── ...
└── fraud/
    ├── 33_upcoding_flagged.csv
    ├── 34_velocity_anomalies.csv
    └── ...

plots/
├── 01_monthly_dashboard.png
├── 02_yearly_spending.png
├── ...
├── 32_executive_summary.png
└── fraud/
    ├── 33_upcoding.png
    ├── 34_velocity_anomalies.png
    └── ...
```

## Creating a Sample Dataset

```bash
uv run create_sample.py
uv run create_sample.py --pct 1 10
```

[`create_sample.py`](../../medicaid_analysis/create_sample.py) uses DuckDB
Bernoulli sampling of the full CSV. `--pct` accepts one or more percentages and
defaults to 1. The 1% output is `data/sample.csv` at the repository root.
Other percentages produce `data/sample_<label>pct.csv`, for example
`data/sample_10pct.csv` or `data/sample_0_1pct.csv`. Use `--csv` to select a
non-default sample. The script supplies no fixed seed, so repeated samples
can differ even with locked dependencies.
