# Medicaid spending API and commands

Use archive replay to verify the published aggregates. Use the analysis
commands to compute new results from a compatible local CSV.

## Replay the archive

The [replay command](../replay_archive.py) takes no options. It requires
Python, Git and the pinned snapshot in local history. From the repository
root, check for the snapshot before starting replay.

```sh
git cat-file -e '19ced1e2c5c41ffaf489622d4f85f988ae9aecd9^{commit}' &&
  python3 docs/replay_archive.py
```

If the check fails, use a full checkout of the default branch. The
[reproduction guide](../reproduce.md) explains why replay reads the
original aggregate commit instead of the later historical snapshot.
The script checks three blob digests and reconciles annual and overall totals before
writing `output/data/archive-evidence.json`, `output/figures/archived-yearly-spending.png`
and `output/figures/figure_registry.json`. Check the exit status before using
existing outputs. The [replay contract](README.md) and [reproduction guide](../reproduce.md)
describe these checks and the separate manuscript build.

Replay uses archived tables and a figure. It cannot establish the identity
or suppression rules of the historical raw CSV.

## Run a new analysis

Start at the repository root with Python 3.12 or newer, uv and a compatible
CSV. Check the [data dictionary](../analysis/data_dictionary.md) and
[legacy input definitions](../medicaid_analysis.md#raw-input-compatibility).
A claim may contain several lines. Renaming a claim-line column alone cannot recover a claim count.

```sh
cd medicaid_analysis
uv sync --locked
out="$(mktemp -d)"
MEDICAID_OUTPUT_DIR="$out/output" MEDICAID_PLOTS_DIR="$out/plots" \
  uv run --locked python main.py --csv ../data/medicaid-provider-spending.csv --sections 22
```

A relative `--csv` argument is resolved from the working directory. Here
`../data/` points to the repository’s `data/` directory. The built-in full
and sample paths always use that directory. This example writes
`22_yoy_monthly.csv` and `22_yoy_totals.csv` under `$out/output` and
`22_yoy_comparison.png` under `$out/plots`.

| Entry point from `medicaid_analysis/` | Input and behavior | Outputs |
| --- | --- | --- |
| [`main.py`](../../medicaid_analysis/main.py) | `--csv PATH` takes priority over `--sample` (`data/sample.csv`), then the full CSV at `data/medicaid-provider-spending.csv`. Choose `--sections 1 22 32` or omit the flag for all 40 sections. `--skip-fraud` excludes 33–40. | Defaults to `output/` and `plots/` in the analysis directory. A section exception is logged and makes the final status 1. |
| [`create_sample.py`](../../medicaid_analysis/create_sample.py) | `uv run --locked python create_sample.py --pct 1 10` samples the full CSV with DuckDB Bernoulli sampling. The default is 1%. No fixed seed is set. | Creates `data/sample.csv` and `data/sample_10pct.csv` for this example. Check that the input exists before sampling. |
| [`run_multi_scale.py`](../../medicaid_analysis/run_multi_scale.py) | `uv run --locked python run_multi_scale.py --scales 1 10 --skip-fraud` runs selected scales. Defaults are 1, 10, 50 and 100. Missing smaller samples are generated from the full file. | Each child uses `output/<scale>pct/` and `plots/<scale>pct/` under the analysis directory, overriding inherited output paths. Unknown or failed scales yield status 1. |

The default destinations include tracked historical artifacts. Use fresh
output directories for a single run and a disposable checkout for multi-scale
runs. See [configuration](../analysis/configuration.md) for details.

## Section modules

[Section dependencies and outputs](../analysis/sections.md),
[function reference](../analysis/modules.md) and
[registered call signatures](../../medicaid_analysis/tests/test_imports.py)
cover the complete section set. Selecting a section does not automatically
select its prerequisites. For example, S17 needs the cost frame from S05.
S32 requires S01 and can use the annual totals returned by
[`s22_yoy_comparison(con, csv)`](../../medicaid_analysis/temporal/yoy.py).

| Package | Responsibility |
| --- | --- |
| [`utils`](../../medicaid_analysis/utils/) | `connect()` opens in-memory DuckDB. `query(con, sql)` returns a pandas DataFrame. Also supplies paths, formatters and file writers. |
| [`eda`](../../medicaid_analysis/eda/) | Overview, monthly totals, top entities and per-unit costs |
| [`stats`](../../medicaid_analysis/stats/) | Concentration, distributions, correlation and anomaly measures |
| [`providers`](../../medicaid_analysis/providers/) | Billing relationships, provider activity and tenure |
| [`procedures`](../../medicaid_analysis/procedures/) | HCPCS categories, co-occurrence and lifecycle |
| [`temporal`](../../medicaid_analysis/temporal/) | Seasonality, moving totals and year-over-year changes |
| [`visualization`](../../medicaid_analysis/visualization/) | Distributions, outlier profiles and executive summary |
| [`fraud`](../../medicaid_analysis/fraud/) | Exploratory indicators for review. These scores cannot establish fraud. |
