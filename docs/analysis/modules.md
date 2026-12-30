# Module Reference

The linked modules own the section functions and shared helpers. See the
[section catalog](sections.md) for selected outputs and the
[dispatcher behavior](architecture.md#section-selection-and-failure) for
section prerequisites and partial runs.

## `utils/` — Shared Utilities

| Module | Functions | Purpose |
|---|---|---|
| [`config.py`](../../medicaid_analysis/utils/config.py) | `log`, paths, constants | Logging, repository and package paths, reference dataset statistics, and [output environment overrides](configuration.md) |
| [`formatting.py`](../../medicaid_analysis/utils/formatting.py) | `usd_fmt`, `usd`, `num_fmt`, `pct_fmt` | Number/currency formatters |
| [`io.py`](../../medicaid_analysis/utils/io.py) | `savefig`, `save_csv`, `banner` | File I/O, section banners |
| [`db.py`](../../medicaid_analysis/utils/db.py) | `connect`, `query` | `connect` opens in-memory DuckDB. `query` returns a pandas DataFrame. |

---

## `eda/` — Exploratory Data Analysis

| Module | Function | Section | Description |
|---|---|---|---|
| [`summary.py`](../../medicaid_analysis/eda/summary.py) | `s01_eda` | S01 | Row counts, date range, unique entities, numeric summaries |
| [`trends.py`](../../medicaid_analysis/eda/trends.py) | `s02_monthly_trends` | S02 | Monthly & yearly spending dashboards |
| [`top_entities.py`](../../medicaid_analysis/eda/top_entities.py) | `s03_top_procedures` | S03 | Top HCPCS codes by spending/claims |
| [`top_entities.py`](../../medicaid_analysis/eda/top_entities.py) | `s04_top_providers` | S04 | Top providers by spending/claims |
| [`cost_efficiency.py`](../../medicaid_analysis/eda/cost_efficiency.py) | `s05_cost_efficiency` | S05 | Cost-per-claim, cost-per-beneficiary metrics |
| [`high_value.py`](../../medicaid_analysis/eda/high_value.py) | `s12_high_value_claims` | S12 | Highest-value individual records |

---

## `stats/` — Statistical Analysis

| Module | Function | Section | Description |
|---|---|---|---|
| [`anomaly.py`](../../medicaid_analysis/stats/anomaly.py) | `s06_anomaly_detection` | S06 | Within-code cost-per-beneficiary z-scores and Isolation Forest on provider aggregates |
| [`concentration.py`](../../medicaid_analysis/stats/concentration.py) | `s08_concentration` | S08 | Gini, Lorenz curve, and top-N share analysis |
| [`concentration.py`](../../medicaid_analysis/stats/concentration.py) | `s18_spending_deciles` | S18 | Provider spending decile breakdown |
| [`correlations.py`](../../medicaid_analysis/stats/correlations.py) | `s09_correlations` | S09 | Correlation matrices (paid/claims/bene) |
| [`power_law.py`](../../medicaid_analysis/stats/power_law.py) | `s15_power_law` | S15 | Power-law distribution fitting |
| [`distribution_tests.py`](../../medicaid_analysis/stats/distribution_tests.py) | `s17_statistical_tests` | S17 | Skewness/kurtosis and D'Agostino K² normality tests |
| [`benfords_law.py`](../../medicaid_analysis/stats/benfords_law.py) | `s31_benfords_law` | S31 | Benford's law conformance testing |

---

## `providers/` — Provider Behavior

| Module | Function | Section | Description |
|---|---|---|---|
| [`billing.py`](../../medicaid_analysis/providers/billing.py) | `s07_billing_vs_servicing` | S07 | Billing vs servicing NPI analysis |
| [`diversity.py`](../../medicaid_analysis/providers/diversity.py) | `s10_procedure_diversity` | S10 | Procedure breadth per provider |
| [`growth.py`](../../medicaid_analysis/providers/growth.py) | `s13_provider_growth` | S13 | Growth trajectories (early vs late half) |
| [`network.py`](../../medicaid_analysis/providers/network.py) | `s16_provider_network` | S16 | Billing ↔ servicing relationships |
| [`tenure.py`](../../medicaid_analysis/providers/tenure.py) | `s24_provider_tenure` | S24 | Provider longevity & activity rate |
| [`specialization.py`](../../medicaid_analysis/providers/specialization.py) | `s27_provider_specialization` | S27 | HHI-based specialization index |
| [`market_share.py`](../../medicaid_analysis/providers/market_share.py) | `s29_market_share_dynamics` | S29 | Top-provider market share over time |

---

## `procedures/` — Procedure Analysis

| Module | Function | Section | Description |
|---|---|---|---|
| [`categories.py`](../../medicaid_analysis/procedures/categories.py) | `s14_hcpcs_categories` | S14 | HCPCS code prefix category breakdown |
| [`cooccurrence.py`](../../medicaid_analysis/procedures/cooccurrence.py) | `s23_procedure_cooccurrence` | S23 | Procedure pair co-occurrence analysis |
| [`claims_size.py`](../../medicaid_analysis/procedures/claims_size.py) | `s26_claims_size_distribution` | S26 | Claims size stratification (micro→mega) |
| [`lifecycle.py`](../../medicaid_analysis/procedures/lifecycle.py) | `s30_hcpcs_lifecycle` | S30 | Code entry/exit timeline & longevity |

---

## `temporal/` — Temporal Analysis

| Module | Function | Section | Description |
|---|---|---|---|
| [`patterns.py`](../../medicaid_analysis/temporal/patterns.py) | `s11_temporal_patterns` | S11 | Monthly/quarterly seasonality indices |
| [`intensity.py`](../../medicaid_analysis/temporal/intensity.py) | `s19_beneficiary_intensity` | S19 | Claims-per-beneficiary utilization |
| [`rolling.py`](../../medicaid_analysis/temporal/rolling.py) | `s21_rolling_cumulative` | S21 | 3/6/12-month rolling averages & cumulative |
| [`yoy.py`](../../medicaid_analysis/temporal/yoy.py) | `s22_yoy_comparison` | S22 | Year-over-year spending and claims. Growth labels follow the plotted bars. See the [archived figure caveat](sections.md#s22--year-over-year-comparison). |
| [`velocity.py`](../../medicaid_analysis/temporal/velocity.py) | `s25_spending_velocity` | S25 | Monthly velocity & acceleration curves |

---

## `visualization/` — Advanced Visualization

| Module | Function | Section | Description |
|---|---|---|---|
| [`distributions.py`](../../medicaid_analysis/visualization/distributions.py) | `s20_distribution_deep_dive` | S20 | Box/violin plots by top procedure codes |
| [`outliers.py`](../../medicaid_analysis/visualization/outliers.py) | `s28_outlier_profiles` | S28 | Multi-dimensional outlier profiling |
| [`executive.py`](../../medicaid_analysis/visualization/executive.py) | `s32_executive_summary` | S32 | KPI dashboard with sparklines |

---

## `fraud/` — Fraud Detection

| Module | Function | Section | Description |
|---|---|---|---|
| [`upcoding.py`](../../medicaid_analysis/fraud/upcoding.py) | `s33_upcoding_detection` | S33 | Z-score deviation from peer pricing |
| [`velocity.py`](../../medicaid_analysis/fraud/velocity.py) | `s34_billing_velocity_anomalies` | S34 | Sudden billing volume spikes |
| [`phantom.py`](../../medicaid_analysis/fraud/phantom.py) | `s35_phantom_billing` | S35 | Impossible claims/beneficiary ratios |
| [`clustering.py`](../../medicaid_analysis/fraud/clustering.py) | `s36_provider_clustering` | S36 | K-Means behavioral profiling |
| [`cost_outliers.py`](../../medicaid_analysis/fraud/cost_outliers.py) | `s37_cost_outliers_by_procedure` | S37 | Within-HCPCS IQR cost outliers |
| [`relationships.py`](../../medicaid_analysis/fraud/relationships.py) | `s38_billing_servicing_anomalies` | S38 | Concentrated billing relationships |
| [`temporal.py`](../../medicaid_analysis/fraud/temporal.py) | `s39_temporal_anomalies` | S39 | Low-entropy / high-CV temporal flags |
| [`composite.py`](../../medicaid_analysis/fraud/composite.py) | `s40_composite_fraud_score` | S40 | Composite of six section results, with an empty DataFrame supplied for each unavailable input |
