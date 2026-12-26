# Getting started

This repository analyzes the public HHS Medicaid Provider Spending data. The pipeline reads the raw CSV with DuckDB and publishes aggregate tables, exploratory statistics, and figures.

## Run the local checks

```bash
python -m pytest -q
```

Inspect [../verification.md](../verification.md) for what each check proves and
[../repository-standard.md](../repository-standard.md) for the repository
contract.
