# Section Catalog

This catalog lists the 40 analysis sections, their source owners, selected
outputs, and prerequisites. The [CLI dispatcher](../../medicaid_analysis/main.py)
supplies the DuckDB connection and selected input. See
[section selection and failure](architecture.md#section-selection-and-failure)
for how dependencies and partial runs are handled. The [data dictionary's
source overview](data_dictionary.md#source-dataset) gives the common input
row grain. Its [column definitions](data_dictionary.md#column-definitions)
and [derived metrics](data_dictionary.md#derived-metrics) describe shared fields.

## EDA Sections (S01–S05, S12)

### S01 — Exploratory Data Analysis

- **Module**: [`eda/summary.py`](../../medicaid_analysis/eda/summary.py)
- **Outputs**: `01_summary_statistics.csv`, `01_numeric_summary.csv`, `01_eda_summary.json`
- **Description**: Row counts, date range, unique providers/codes, numeric distribution summaries
- **Returns**: Summary dictionary. S32 requires `row_count`, `total_paid`, `total_claims`, `billing_npis`, and `hcpcs_codes`.

### S02 — Monthly & Yearly Spending Trends

- **Module**: [`eda/trends.py`](../../medicaid_analysis/eda/trends.py)
- **Outputs**: `02_monthly_trends.csv`, `02_yearly_summary.csv`, `01_monthly_dashboard.png`, `02_yearly_spending.png`
- **Description**: Multi-metric monthly dashboard (paid, claims, providers, avg cost)

### S03 — Top Procedures

- **Module**: [`eda/top_entities.py`](../../medicaid_analysis/eda/top_entities.py)
- **Outputs**: `03_top_procedures.csv`, `03_top_procedures.png`

### S04 — Top Providers

- **Module**: [`eda/top_entities.py`](../../medicaid_analysis/eda/top_entities.py)
- **Outputs**: `04_top_providers.csv`, `04_top_providers.png`

### S05 — Cost Efficiency Metrics

- **Module**: [`eda/cost_efficiency.py`](../../medicaid_analysis/eda/cost_efficiency.py)
- **Outputs**: `05_cost_efficiency_percentiles.csv`, `05_cost_distributions.png`
- **Returns**: pandas `cost_df` DataFrame. The CLI requires this result before dispatching S06, S09, S17, S20, or S28.

| Consumer | Fields read from `cost_df` |
| --- | --- |
| S09 | `TOTAL_PAID`, `TOTAL_CLAIMS`, `TOTAL_UNIQUE_BENEFICIARIES`, `cost_per_claim`, `cost_per_beneficiary` |
| S17 | `TOTAL_PAID`, `TOTAL_CLAIMS`, `cost_per_claim`, `cost_per_beneficiary` |
| S20 | `HCPCS_CODE`, `TOTAL_PAID`, `cost_per_claim` |
| S06 and S28 | No fields. Both functions query the input through DuckDB and retain the CLI prerequisite on the S05 result. |

### S12 — Highest-Value Records

- **Module**: [`eda/high_value.py`](../../medicaid_analysis/eda/high_value.py)
- **Outputs**: `12_highest_value_records.csv`, `12_high_value_hcpcs.png`

---

## Statistics Sections (S06, S08–S09, S15, S17–S18, S31)

### S06 — Anomaly Detection

- **Module**: [`stats/anomaly.py`](../../medicaid_analysis/stats/anomaly.py)
- **CLI prerequisite**: S05 (`cost_df`)
- **Method**: Within-code z-scores of cost per beneficiary and Isolation Forest on provider aggregates
- **Outputs**: `06a_anomalies_zscore.csv`, `06b_anomalies_isolation_forest.csv`, and `06_anomaly_scatter.png`
- **Conditional output**: `06_zscore_by_procedure.png` is generated when the z-score results are nonempty.
- **Returns**: A tuple of two pandas DataFrames, in z-score and Isolation Forest order

### S08 — Concentration Analysis

- **Module**: [`stats/concentration.py`](../../medicaid_analysis/stats/concentration.py)
- **Method**: Provider and procedure Gini coefficients, Lorenz curves, and top-10/top-100 provider shares (provider HHI is computed in S27)
- **Outputs**: `08_concentration_metrics.csv`, `08_lorenz_curves.png`

### S09 — Correlations

- **Module**: [`stats/correlations.py`](../../medicaid_analysis/stats/correlations.py)
- **CLI prerequisite**: S05 (`cost_df`)
- **Method**: Pearson/Spearman correlation matrices for key metrics
- **Outputs**: `09_correlation_pearson.csv`, `09_correlation_spearman.csv`, `09_correlations.png`, `09_pairplot.png`
- **Returns**: A tuple of two pandas DataFrames, in Pearson and Spearman order

### S15 — Power-Law Distribution

- **Module**: [`stats/power_law.py`](../../medicaid_analysis/stats/power_law.py)
- **Method**: Log-log regression, Pareto tail fitting
- **Outputs**: `15_pareto_stats.csv`, `15_power_law.png`

### S17 — Statistical Tests

- **Module**: [`stats/distribution_tests.py`](../../medicaid_analysis/stats/distribution_tests.py)
- **CLI prerequisite**: S05 (`cost_df`)
- **Method**: D'Agostino's K² normality test (`scipy.stats.normaltest`, capped at 50,000 samples), skewness/kurtosis, log-transformed Q-Q plots
- **Outputs**: `17_statistical_tests.csv`, `17_qq_plots.png`
- **Returns**: pandas DataFrame of test statistics

### S18 — Spending Deciles

- **Module**: [`stats/concentration.py`](../../medicaid_analysis/stats/concentration.py)
- **Method**: Provider spending stratified into 10 deciles
- **Outputs**: `18_spending_deciles.csv`, `18_spending_deciles.png`

### S31 — Benford's Law

- **Module**: [`stats/benfords_law.py`](../../medicaid_analysis/stats/benfords_law.py)
- **Method**: First-digit conformance testing with chi-squared statistic
- **Outputs**: `31_benfords_law.csv`, `31_benford_stats.csv`, `31_benfords_law.png`

---

## Provider Sections (S07, S10, S13, S16, S24, S27, S29)

### S07 — Billing vs Servicing

- **Module**: [`providers/billing.py`](../../medicaid_analysis/providers/billing.py)
- **Description**: Same-entity vs third-party billing split
- **Outputs**: `07_billing_vs_servicing.csv`, `07_billing_analysis.png`

### S10 — Procedure Diversity

- **Module**: [`providers/diversity.py`](../../medicaid_analysis/providers/diversity.py)
- **Description**: How many HCPCS codes each provider bills
- **Outputs**: `10_procedure_diversity.csv`, `10_procedure_diversity.png`

### S13 — Provider Growth

- **Module**: [`providers/growth.py`](../../medicaid_analysis/providers/growth.py)
- **Description**: Early vs late half spending growth trajectories
- **Outputs**: `13_provider_growth.csv`, `13_provider_growth.png`

### S16 — Provider Network

- **Module**: [`providers/network.py`](../../medicaid_analysis/providers/network.py)
- **Description**: Billing ↔ servicing NPI relationship graphs
- **Outputs**: `16_billing_to_servicing.csv`, `16_provider_network.png`

### S24 — Provider Tenure

- **Module**: [`providers/tenure.py`](../../medicaid_analysis/providers/tenure.py)
- **Description**: Longevity, activity rate, tenure cohort analysis
- **Outputs**: `24_provider_tenure.csv`, `24_cohort_summary.csv`, `24_provider_tenure.png`

### S27 — Provider Specialization (HHI)

- **Module**: [`providers/specialization.py`](../../medicaid_analysis/providers/specialization.py)
- **Description**: Herfindahl-Hirschman Index for procedure concentration
- **Outputs**: `27_provider_hhi.csv`, `27_specialization.png`

### S29 — Market Share Dynamics

- **Module**: [`providers/market_share.py`](../../medicaid_analysis/providers/market_share.py)
- **Description**: Top-10 providers' share over time
- **Outputs**: `29_market_share_dynamics.csv`, `29_market_share.png`

---

## Procedure Sections (S14, S23, S26, S30)

### S14 — HCPCS Categories

- **Module**: [`procedures/categories.py`](../../medicaid_analysis/procedures/categories.py)
- **Description**: Spending breakdowns by HCPCS code prefix group
- **Outputs**: `14_hcpcs_categories.csv`, `14_hcpcs_categories.png`

### S23 — Procedure Co-occurrence

- **Module**: [`procedures/cooccurrence.py`](../../medicaid_analysis/procedures/cooccurrence.py)
- **Description**: Which procedures are billed together by the same providers
- **Outputs**: `23_procedure_cooccurrence.csv`, `23_cooccurrence.png`

### S26 — Claims Size Distribution

- **Module**: [`procedures/claims_size.py`](../../medicaid_analysis/procedures/claims_size.py)
- **Description**: Stratification into micro/small/medium/large/mega buckets
- **Outputs**: `26_claims_size_buckets.csv`, `26_claims_size.png`

### S30 — HCPCS Lifecycle

- **Module**: [`procedures/lifecycle.py`](../../medicaid_analysis/procedures/lifecycle.py)
- **Description**: When codes appear, disappear, and how long they last
- **Outputs**: `30_hcpcs_lifecycle.csv`, `30_hcpcs_lifecycle.png`

---

## Temporal Sections (S11, S19, S21–S22, S25)

### S11 — Temporal Patterns

- **Module**: [`temporal/patterns.py`](../../medicaid_analysis/temporal/patterns.py)
- **Description**: Monthly/quarterly seasonal indices and provider counts
- **Outputs**: `11_seasonal_patterns.csv`, `11_temporal_patterns.png`

### S19 — Beneficiary Intensity

- **Module**: [`temporal/intensity.py`](../../medicaid_analysis/temporal/intensity.py)
- **Description**: Claims-per-beneficiary utilization analysis
- **Outputs**: `19_beneficiary_intensity.csv`, `19_beneficiary_intensity.png`

### S21 — Rolling & Cumulative

- **Module**: [`temporal/rolling.py`](../../medicaid_analysis/temporal/rolling.py)
- **Description**: 3/6/12-mo rolling averages, cumulative spending, volatility
- **Outputs**: `21_rolling_cumulative.csv`, `21_rolling_cumulative.png`

### S22 — Year-over-Year Comparison

- **Module**: [`temporal/yoy.py`](../../medicaid_analysis/temporal/yoy.py)
- **Description**: Annual spending/claims overlays and YoY growth rates
- **Outputs**: `22_yoy_monthly.csv`, `22_yoy_totals.csv`, `22_yoy_comparison.png`
- **Archived figures**: The growth labels in the archived PNGs can appear one bar to the right. Use the `year` and `paid_yoy_change` columns of the matching `22_yoy_totals.csv` for historical values. [New S22 plots](../api/index.md#run-a-new-analysis) center each label on its bar.
- **Returns**: pandas `yoy_totals` DataFrame, an optional input to S32. The year-over-year panel uses `year` to label bars and non-null `paid_yoy_change` values for their heights.

### S25 — Spending Velocity

- **Module**: [`temporal/velocity.py`](../../medicaid_analysis/temporal/velocity.py)
- **Description**: Month-over-month velocity (Δ$) and acceleration (ΔΔ$)
- **Outputs**: `25_spending_velocity.csv`, `25_spending_velocity.png`

---

## Visualization Sections (S20, S28, S32)

### S20 — Distribution Deep-Dive

- **Module**: [`visualization/distributions.py`](../../medicaid_analysis/visualization/distributions.py)
- **CLI prerequisite**: S05 (`cost_df`)
- **Outputs**: `20_procedure_percentiles.csv`, `20_box_violin.png`
- **Returns**: pandas DataFrame subset used for the distribution plots

### S28 — Outlier Profiles

- **Module**: [`visualization/outliers.py`](../../medicaid_analysis/visualization/outliers.py)
- **CLI prerequisite**: S05 (`cost_df`)
- **Outputs**: `28_multi_dim_outliers.csv`, `28_outlier_profiles.png`
- **Returns**: pandas DataFrame behind the outlier-profile output table

### S32 — Executive Summary Dashboard

- **Module**: [`visualization/executive.py`](../../medicaid_analysis/visualization/executive.py)
- **CLI prerequisite**: S01 (`eda_result`). The year-over-year panel draws bars only when S22 (`yoy_totals`) supplies usable values.
- **Outputs**: `32_executive_summary.png`
- **KPIs**: `Avg Cost/Claim` is `total_paid / total_claims`; `Median Cost/Claim` is the median of per-record `TOTAL_PAID / TOTAL_CLAIMS`
- **Returns**: Dictionary of dashboard summary measures

---

## Fraud Sections (S33–S40)

### S33 — Upcoding Detection

- **Module**: [`fraud/upcoding.py`](../../medicaid_analysis/fraud/upcoding.py)
- **Method**: Per-provider z-score deviation from peer cost-per-claim at the provider-HCPCS grain
- **Flags**: avg_z > 1.5 or upcode ratio > 50%
- **Outputs**: `fraud/33_upcoding_all.csv`, `fraud/33_upcoding_flagged.csv`, `fraud/33_upcoding.png`

### S34 — Billing Velocity Anomalies

- **Module**: [`fraud/velocity.py`](../../medicaid_analysis/fraud/velocity.py)
- **Method**: Rolling 3-month mean; spike if >5x or z>4
- **Outputs**: `fraud/34_velocity_anomalies.csv`, `fraud/34_velocity_anomalies.png`

### S35 — Phantom Billing

- **Module**: [`fraud/phantom.py`](../../medicaid_analysis/fraud/phantom.py)
- **Method**: Claims / average monthly beneficiary vs peer P95; flag if >3x or >50 absolute
- **Outputs**: `fraud/35_phantom_records.csv`, `fraud/35_phantom_providers.csv`, `fraud/35_phantom_billing.png`

### S36 — Provider Clustering

- **Module**: [`fraud/clustering.py`](../../medicaid_analysis/fraud/clustering.py)
- **Method**: K-Means (k=6) on log-scaled behavioral features
- **Outputs**: `fraud/36_provider_clusters.csv`, `fraud/36_provider_clusters.png`

### S37 — Cost Outliers by Procedure

- **Module**: [`fraud/cost_outliers.py`](../../medicaid_analysis/fraud/cost_outliers.py)
- **Method**: Provider-HCPCS cost-per-claim aggregation, IQR fence (Q3 + 3×IQR) + excess ratio >3x median
- **Outputs**: `fraud/37_cost_outlier_records.csv`, `fraud/37_cost_outlier_providers.csv`, `fraud/37_cost_outliers.png`

### S38 — Billing-Servicing Anomalies

- **Module**: [`fraud/relationships.py`](../../medicaid_analysis/fraud/relationships.py)
- **Method**: Concentration >90% of total billing + high volume, or broad code sharing
- **Outputs**: `fraud/38_billing_servicing_anomalies.csv`, `fraud/38_billing_servicing.png`

### S39 — Temporal Anomalies

- **Module**: [`fraud/temporal.py`](../../medicaid_analysis/fraud/temporal.py)
- **Method**: Shannon entropy (P5) + coefficient of variation (>2)
- **Outputs**: `fraud/39_temporal_profiles.csv`, `fraud/39_temporal_flagged.csv`, `fraud/39_temporal_anomalies.png`

### S40 — Composite Fraud Risk Score

- **Module**: [`fraud/composite.py`](../../medicaid_analysis/fraud/composite.py)
- **Inputs**: DataFrames from S33, S34, S35, S37, S38, and S39 when available. The CLI supplies an empty DataFrame for each missing result. S36 runs separately from the composite.
- **Partial runs**: A generated composite can reflect only the inputs available in that invocation. Consult the section log for which inputs completed.
- **Method**: Sum of 6 binary risk signals → Clean/Low/Medium/High tiers
- **Outputs**: `fraud/40_fraud_risk_scores.csv`, `fraud/40_fraud_risk_scores.png`
