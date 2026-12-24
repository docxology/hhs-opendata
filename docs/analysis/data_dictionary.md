# Data Dictionary

## Source Dataset

The default input path is `data/medicaid-provider-spending.csv` at the
repository root. The legacy pipeline expects one aggregate row per billing
provider, servicing provider, HCPCS code, and service month.

The [HHS Medicaid Provider Spending release page](https://opendata.hhs.gov/datasets/medicaid-provider-spending/)
publishes the dataset. The [input compatibility guide](../medicaid_analysis.md#raw-input-compatibility)
records the 2026-02-09 release and explains how its advertised count headers
differ from the legacy headers below. The retained archive covers January 2018
through December 2024. Its exact historical raw release is unverified.

## Column Definitions

These fields describe the legacy CSV expected by the pipeline.
[Annual aggregation](../../medicaid_analysis/eda/trends.py) appends `-01`
to the month text before casting it to a date for calendar calculations.

| Column | Type | Description |
|---|---|---|
| `CLAIM_FROM_MONTH` | `VARCHAR` | Service month in `YYYY-MM` format (e.g., `2018-01`) |
| `BILLING_PROVIDER_NPI_NUM` | `VARCHAR` | National Provider Identifier of the billing entity |
| `SERVICING_PROVIDER_NPI_NUM` | `VARCHAR` | National Provider Identifier of the servicing entity |
| `HCPCS_CODE` | `VARCHAR` | Healthcare Common Procedure Coding System code |
| `TOTAL_PAID` | `FLOAT` | Total Medicaid payment amount (USD) for this row |
| `TOTAL_CLAIMS` | `INTEGER` | Total number of claims for this row |
| `TOTAL_UNIQUE_BENEFICIARIES` | `INTEGER` | Unique beneficiaries within the aggregate row |

The historical release’s suppression policy and encoding for withheld counts
are unverified. Preserve missing or withheld counts as missing. Do not record
them as zero. Count-based ratios require usable denominators. For example,
[cost-efficiency analysis](../../medicaid_analysis/eda/cost_efficiency.py)
selects rows with positive claim and beneficiary counts.

## Full Dataset Statistics

These `FULL_*` values are [repository reference and scaling constants](../../medicaid_analysis/utils/config.py).
The [retained exploratory summary](https://github.com/docxology/hhs-opendata/blob/317c24bbdd823a89a85853982919b3735bcaaefd/medicaid_analysis/output/100pct/01_eda_summary.json)
reports the same row, claim, provider, and code counts. Its paid total is
1,093,562,833,513.2349 USD, distinct from the reference paid constant
listed below. The [archive replay guide](../reproduce.md) describes how
to verify the archived summary and annual table.

| Metric | Value |
|---|---|
| Total Rows | 227,083,361 |
| Total Paid | $1,093,562,833,510.64 |
| Total Claims | 18,825,564,012 |
| Unique Billing NPIs | 617,503 |
| Unique Servicing NPIs | 1,627,362 |
| Unique HCPCS Codes | 10,881 |

## Derived Metrics

These are shorthand descriptions. Follow the [module reference](modules.md)
to the implementation for each section’s filters, aggregation, and output.

| Metric | Formula | Used In |
|---|---|---|
| Cost per Claim | `TOTAL_PAID / TOTAL_CLAIMS` | S05, S06, S17, S33, S37 |
| Cost per Beneficiary | `TOTAL_PAID / TOTAL_UNIQUE_BENEFICIARIES` | S05, S19 |
| Claims per Beneficiary | `TOTAL_CLAIMS / TOTAL_UNIQUE_BENEFICIARIES` | S19 |
| Claims per Beneficiary (S35) | Total claims / average monthly unique beneficiaries | S35 |
| Provider HHI | `Σ(code_share²)` per provider | S27 |
| Gini Coefficient | Lorenz area ratio | S08 |
| Spike Ratio | `monthly_paid / rolling_3mo_mean` | S34 |
| Z-Score | `(value - mean) / std` | S06, S33, S34 |

## HCPCS Code Categories

The table shows selected repository-specific groups in
[`s14_hcpcs_categories`](../../medicaid_analysis/procedures/categories.py).
Codes that match none of the implementation’s rules are grouped under
`Other`. See the [CMS HCPCS resource](https://www.cms.gov/medicare/coding-billing/healthcare-common-procedure-system)
for the official code set.

| Pattern | Repository group |
| --- | --- |
| Starts with `99` | E&M (99xxx) |
| Starts with `T` | State Codes (T) |
| Starts with `S` | Commercial (S) |
| Starts with `J` | Drugs (J) |
| Starts with `H` | Behavioral Health (H) |
| Starts with `G` | Temporary Procedures (G) |
| Starts with `A` | Transport/Supplies (A) |
| Starts with `D` | Dental (D) |
| `10004–69990` | Surgery |
| `70010–79999` | Radiology |
| `80047–89398` | Pathology/Lab |
