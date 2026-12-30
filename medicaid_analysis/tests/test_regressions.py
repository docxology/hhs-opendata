"""Regression tests for audit remediation fixes."""

import logging
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from utils import connect

ANALYSIS_DIR = Path(__file__).resolve().parent.parent

COLUMNS = [
    "BILLING_PROVIDER_NPI_NUM",
    "SERVICING_PROVIDER_NPI_NUM",
    "HCPCS_CODE",
    "CLAIM_FROM_MONTH",
    "TOTAL_UNIQUE_BENEFICIARIES",
    "TOTAL_CLAIMS",
    "TOTAL_PAID",
]


def _write_csv(tmp_path: Path, rows: list[dict]) -> str:
    path = tmp_path / "input.csv"
    pd.DataFrame(rows, columns=COLUMNS).to_csv(path, index=False)
    return str(path)


def _redirect_outputs(tmp_path: Path, monkeypatch) -> Path:
    import utils.io as io_module

    output_dir = tmp_path / "output"
    plots_dir = tmp_path / "plots"
    monkeypatch.setattr(io_module, "OUTPUT_DIR", output_dir)
    monkeypatch.setattr(io_module, "PLOTS_DIR", plots_dir)
    return output_dir


def test_s33_counts_distinct_hcpcs_codes_not_months(tmp_path, monkeypatch):
    from fraud import s33_upcoding_detection

    output_dir = _redirect_outputs(tmp_path, monkeypatch)
    rows = []
    base_providers = [f"P{i:02d}" for i in range(20)]
    for code in ("C001", "C002", "C003"):
        for i, provider in enumerate(base_providers):
            rows.append({
                "BILLING_PROVIDER_NPI_NUM": provider,
                "SERVICING_PROVIDER_NPI_NUM": provider,
                "HCPCS_CODE": code,
                "CLAIM_FROM_MONTH": "2024-01",
                "TOTAL_UNIQUE_BENEFICIARIES": 1,
                "TOTAL_CLAIMS": 1,
                "TOTAL_PAID": 100.0 + i,
            })
    for month in ("2024-01", "2024-02", "2024-03"):
        rows.append({
            "BILLING_PROVIDER_NPI_NUM": "ONE_CODE",
            "SERVICING_PROVIDER_NPI_NUM": "ONE_CODE",
            "HCPCS_CODE": "C001",
            "CLAIM_FROM_MONTH": month,
            "TOTAL_UNIQUE_BENEFICIARIES": 1,
            "TOTAL_CLAIMS": 1,
            "TOTAL_PAID": 100.0,
        })
    for code in ("C001", "C002", "C003"):
        for month in ("2024-01", "2024-02", "2024-03"):
            rows.append({
                "BILLING_PROVIDER_NPI_NUM": "THREE_CODES",
                "SERVICING_PROVIDER_NPI_NUM": "THREE_CODES",
                "HCPCS_CODE": code,
                "CLAIM_FROM_MONTH": month,
                "TOTAL_UNIQUE_BENEFICIARIES": 1,
                "TOTAL_CLAIMS": 1,
                "TOTAL_PAID": 100.0,
            })

    con = connect()
    try:
        s33_upcoding_detection(con, _write_csv(tmp_path, rows))
    finally:
        con.close()

    all_upcoding = pd.read_csv(output_dir / "fraud" / "33_upcoding_all.csv")
    assert "ONE_CODE" not in set(all_upcoding["BILLING_PROVIDER_NPI_NUM"])
    three_codes = all_upcoding[all_upcoding["BILLING_PROVIDER_NPI_NUM"] == "THREE_CODES"].iloc[0]
    assert three_codes["n_codes"] == 3
    assert (all_upcoding["upcode_ratio"] <= 1).all()


def test_s35_uses_average_monthly_beneficiaries(tmp_path, monkeypatch):
    from fraud import s35_phantom_billing

    output_dir = _redirect_outputs(tmp_path, monkeypatch)
    rows = [
        {
            "BILLING_PROVIDER_NPI_NUM": "PHANTOM",
            "SERVICING_PROVIDER_NPI_NUM": "PHANTOM",
            "HCPCS_CODE": "C001",
            "CLAIM_FROM_MONTH": month,
            "TOTAL_UNIQUE_BENEFICIARIES": 10,
            "TOTAL_CLAIMS": 600,
            "TOTAL_PAID": 6000.0,
        }
        for month in ("2024-01", "2024-02")
    ]

    con = connect()
    try:
        s35_phantom_billing(con, _write_csv(tmp_path, rows))
    finally:
        con.close()

    records = pd.read_csv(output_dir / "fraud" / "35_phantom_records.csv")
    row = records[records["BILLING_PROVIDER_NPI_NUM"] == "PHANTOM"].iloc[0]
    assert row["claims_per_bene"] == pytest.approx(120.0)
    assert row["paid_per_bene"] == pytest.approx(1200.0)


def test_s38_concentration_uses_total_billing_spending(tmp_path, monkeypatch):
    from fraud import s38_billing_servicing_anomalies

    _redirect_outputs(tmp_path, monkeypatch)
    rows = [
        {
            "BILLING_PROVIDER_NPI_NUM": "BILLER_X",
            "SERVICING_PROVIDER_NPI_NUM": "BILLER_X",
            "HCPCS_CODE": "C001",
            "CLAIM_FROM_MONTH": "2024-01",
            "TOTAL_UNIQUE_BENEFICIARIES": 1,
            "TOTAL_CLAIMS": 1,
            "TOTAL_PAID": 910000.0,
        },
        {
            "BILLING_PROVIDER_NPI_NUM": "BILLER_X",
            "SERVICING_PROVIDER_NPI_NUM": "SERVICER_Y",
            "HCPCS_CODE": "C001",
            "CLAIM_FROM_MONTH": "2024-01",
            "TOTAL_UNIQUE_BENEFICIARIES": 1,
            "TOTAL_CLAIMS": 1,
            "TOTAL_PAID": 91000.0,
        },
        {
            "BILLING_PROVIDER_NPI_NUM": "BILLER_Z",
            "SERVICING_PROVIDER_NPI_NUM": "SERVICER_W",
            "HCPCS_CODE": "C001",
            "CLAIM_FROM_MONTH": "2024-01",
            "TOTAL_UNIQUE_BENEFICIARIES": 1,
            "TOTAL_CLAIMS": 1,
            "TOTAL_PAID": 20000.0,
        },
    ]

    con = connect()
    try:
        flagged = s38_billing_servicing_anomalies(con, _write_csv(tmp_path, rows))
    finally:
        con.close()

    pairs = set(zip(flagged["BILLING_PROVIDER_NPI_NUM"], flagged["SERVICING_PROVIDER_NPI_NUM"]))
    assert ("BILLER_X", "SERVICER_Y") not in pairs
    assert ("BILLER_Z", "SERVICER_W") in pairs


def test_s17_normality_failure_is_null_and_warns(tmp_path, monkeypatch, caplog):
    from stats import distribution_tests

    _redirect_outputs(tmp_path, monkeypatch)
    output_dir = tmp_path / "output"
    output_dir.mkdir(parents=True, exist_ok=True)
    monkeypatch.setattr(distribution_tests, "OUTPUT_DIR", output_dir)

    cost_df = pd.DataFrame({
        "TOTAL_PAID": [10.0] * 5,
        "TOTAL_CLAIMS": [1.0] * 5,
        "cost_per_claim": [10.0] * 5,
        "cost_per_beneficiary": [5.0] * 5,
    })
    con = connect()
    try:
        with caplog.at_level(logging.WARNING):
            stats_df = distribution_tests.s17_statistical_tests(con, "unused.csv", cost_df)
    finally:
        con.close()

    assert stats_df["p_normal"].isna().all()
    assert stats_df["is_normal"].isna().all()
    assert "Normality test" in caplog.text
    assert "TOTAL_PAID" in caplog.text
    saved = pd.read_csv(output_dir / "17_statistical_tests.csv")
    assert saved["p_normal"].isna().all()


def test_main_reports_a_failed_section_for_an_existing_incompatible_csv(tmp_path, monkeypatch):
    csv = tmp_path / "incompatible.csv"
    csv.write_text("unrelated_column\n1\n2\n", encoding="utf-8")
    monkeypatch.setenv("MEDICAID_OUTPUT_DIR", str(tmp_path / "output"))
    monkeypatch.setenv("MEDICAID_PLOTS_DIR", str(tmp_path / "plots"))
    result = subprocess.run(
        [sys.executable, "main.py", "--sections", "1", "--csv", str(csv)],
        cwd=ANALYSIS_DIR, capture_output=True, text=True,
    )
    assert result.returncode == 1
    assert "Section 1 FAILED" in result.stderr
    assert "PIPELINE INCOMPLETE" in result.stderr


@pytest.mark.parametrize("scales", [["7"], ["7", "8"]])
def test_run_multi_scale_reports_unknown_scales_without_traceback(scales):
    result = subprocess.run(
        [sys.executable, "run_multi_scale.py", "--scales", *scales],
        capture_output=True, text=True, cwd=str(ANALYSIS_DIR),
    )
    combined = result.stdout + result.stderr
    assert result.returncode == 1
    assert "KeyError" not in combined
    for scale in scales:
        assert f"Unknown scale: {scale}%" in combined
    assert "✗ FAILED" in combined


def test_s22_growth_labels_match_their_year_bars():
    from matplotlib.figure import Figure
    from temporal.yoy import _plot_paid_growth

    # The first year has no baseline. An interior gap also leaves nonconsecutive indices.
    totals = pd.DataFrame({
        "year": [2019, 2020, 2021, 2022, 2023],
        "paid_yoy_change": [np.nan, 25.0, -20.0, np.nan, 0.0],
    })
    ax = Figure().subplots()
    _plot_paid_growth(ax, totals)

    assert [tick.get_text() for tick in ax.get_xticklabels()] == ["2020", "2021", "2023"]
    assert [label.get_text() for label in ax.texts] == ["+25.0%", "-20.0%", "+0.0%"]
    assert len(ax.patches) == 3
    for bar, label in zip(ax.patches, ax.texts, strict=True):
        center = bar.get_x() + bar.get_width() / 2
        assert label.get_position() == pytest.approx((center, bar.get_height()))
        assert label.get_ha() == "center"
        assert label.get_va() == ("top" if bar.get_height() < 0 else "bottom")


def test_s22_single_year_has_no_growth_bars_or_labels():
    from matplotlib.figure import Figure
    from temporal.yoy import _plot_paid_growth

    totals = pd.DataFrame({"year": [2019], "paid_yoy_change": [np.nan]})
    ax = Figure().subplots()
    _plot_paid_growth(ax, totals)

    assert not ax.patches
    assert not ax.texts


def test_s24_tenure_months_are_inclusive_calendar_months(tmp_path, monkeypatch):
    from providers import s24_provider_tenure
    from providers import tenure as tenure_module

    output_dir = _redirect_outputs(tmp_path, monkeypatch)
    monkeypatch.setattr(tenure_module, "OUTPUT_DIR", output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    def provider_row(provider: str, month: str) -> dict:
        return {
            "BILLING_PROVIDER_NPI_NUM": provider,
            "SERVICING_PROVIDER_NPI_NUM": provider,
            "HCPCS_CODE": "C001",
            "CLAIM_FROM_MONTH": month,
            "TOTAL_UNIQUE_BENEFICIARIES": 1,
            "TOTAL_CLAIMS": 1,
            "TOTAL_PAID": 10.0,
        }

    rows = [
        provider_row("ONE_MONTH", "2024-01"),
        provider_row("TWO_MONTH", "2024-01"),
        provider_row("TWO_MONTH", "2024-02"),
    ]

    con = connect()
    try:
        s24_provider_tenure(con, _write_csv(tmp_path, rows))
    finally:
        con.close()

    tenure = pd.read_csv(output_dir / "24_provider_tenure.csv")
    cohort = pd.read_csv(output_dir / "24_cohort_summary.csv")
    one_month = tenure[tenure["BILLING_PROVIDER_NPI_NUM"] == "ONE_MONTH"].iloc[0]
    two_month = tenure[tenure["BILLING_PROVIDER_NPI_NUM"] == "TWO_MONTH"].iloc[0]

    assert one_month["tenure_months"] == 1
    assert one_month["activity_rate"] == pytest.approx(1.0)
    assert one_month["cohort"] == "<6mo"
    assert two_month["tenure_months"] == 2
    assert two_month["activity_rate"] == pytest.approx(1.0)
    assert (tenure["activity_rate"] <= 1).all()
    assert cohort["provider_count"].sum() == len(tenure)


def test_s32_executive_summary_uses_cost_per_claim(tmp_path, monkeypatch):
    from visualization import s32_executive_summary

    _redirect_outputs(tmp_path, monkeypatch)
    rows = [
        {
            "BILLING_PROVIDER_NPI_NUM": provider,
            "SERVICING_PROVIDER_NPI_NUM": provider,
            "HCPCS_CODE": "C001",
            "CLAIM_FROM_MONTH": "2024-01",
            "TOTAL_UNIQUE_BENEFICIARIES": 1,
            "TOTAL_CLAIMS": 10,
            "TOTAL_PAID": 100.0,
        }
        for provider in ("P1", "P2")
    ]
    eda = {
        "row_count": 2,
        "total_paid": 200.0,
        "total_claims": 20,
        "billing_npis": 2,
        "hcpcs_codes": 1,
    }

    con = connect()
    try:
        kpis = s32_executive_summary(con, _write_csv(tmp_path, rows), eda, None)
    finally:
        con.close()

    assert kpis["Avg Cost/Claim"] == "$10.00"
    assert kpis["Median Cost/Claim"] == "$10.00"


def test_s37_cost_outliers_aggregate_to_provider_hcpcs_grain(tmp_path, monkeypatch):
    from fraud import s37_cost_outliers_by_procedure

    output_dir = _redirect_outputs(tmp_path, monkeypatch)

    def row(provider: str, code: str, month: str, paid: float) -> dict:
        return {
            "BILLING_PROVIDER_NPI_NUM": provider,
            "SERVICING_PROVIDER_NPI_NUM": provider,
            "HCPCS_CODE": code,
            "CLAIM_FROM_MONTH": month,
            "TOTAL_UNIQUE_BENEFICIARIES": 1,
            "TOTAL_CLAIMS": 1,
            "TOTAL_PAID": paid,
        }

    rows = []
    for index in range(30):
        peer = f"PEER_{index:02d}"
        for code in ("C001", "C002", "C003", "C004"):
            rows.append(row(peer, code, "2024-01", 100.0))
        rows.append(row(peer, "C005", "2024-01", 0.0))

    for month in ("2024-01", "2024-02", "2024-03"):
        rows.append(row("ONE_CODE", "C001", month, 1000.0))
        for code in ("C002", "C003", "C004"):
            rows.append(row("THREE_CODES", code, month, 1000.0))
        rows.append(row("ZERO_MED", "C005", month, 1000.0))

    con = connect()
    try:
        provider_agg = s37_cost_outliers_by_procedure(con, _write_csv(tmp_path, rows))
    finally:
        con.close()

    providers = provider_agg.set_index("BILLING_PROVIDER_NPI_NUM")
    assert providers.loc["ONE_CODE", "flagged_codes"] == 1
    assert providers.loc["THREE_CODES", "flagged_codes"] == 3
    assert "ZERO_MED" not in providers.index
    assert (provider_agg["flagged_codes"] <= 3).all()

    records = pd.read_csv(output_dir / "fraud" / "37_cost_outlier_records.csv")
    one_code_records = records[records["BILLING_PROVIDER_NPI_NUM"] == "ONE_CODE"]
    assert len(one_code_records) == 1
    assert records["excess_ratio"].notna().all()
    assert np.isfinite(records["excess_ratio"]).all()
