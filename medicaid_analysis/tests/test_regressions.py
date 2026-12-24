"""Regression tests for audit remediation fixes."""

import logging
import subprocess
import sys
from pathlib import Path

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
