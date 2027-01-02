"""Tests for the main.py orchestrator module."""

import pytest
import subprocess
from pathlib import Path
import sys


@pytest.mark.parametrize(
    ("percentage", "name"),
    [
        (1.0, "sample.csv"),
        (10.0, "sample_10pct.csv"),
        (0.1, "sample_0_1pct.csv"),
        (0.13, "sample_0_13pct.csv"),
        (0.14, "sample_0_14pct.csv"),
    ],
)
def test_sampler_filename_preserves_the_percentage(percentage, name):
    from create_sample import _sample_filename

    assert _sample_filename(percentage) == name


@pytest.mark.parametrize(
    ("percentage", "error_type"),
    [(float("nan"), ValueError), (float("inf"), OverflowError)],
)
def test_sampler_filename_rejects_nonfinite_percentages(percentage, error_type):
    from create_sample import _sample_filename

    with pytest.raises(error_type):
        _sample_filename(percentage)


class TestOrchestrator:
    """Test main.py CLI behavior."""

    def test_help_flag(self):
        result = subprocess.run(
            [sys.executable, "main.py", "--help"],
            capture_output=True, text=True, cwd=Path(__file__).resolve().parents[1]
        )
        assert result.returncode == 0
        assert "--sections" in result.stdout
        assert "--skip-fraud" in result.stdout
        assert "--sample" in result.stdout

    def test_sampler_missing_source_exits_unsuccessfully(self, tmp_path):
        source = Path(__file__).resolve().parents[1] / "create_sample.py"
        script = tmp_path / "medicaid_analysis" / source.name
        script.parent.mkdir()
        script.write_bytes(source.read_bytes())

        result = subprocess.run(
            [sys.executable, str(script), "--pct", "1"],
            cwd=tmp_path,
            capture_output=True,
            text=True,
            check=False,
        )

        assert result.returncode == 1
        assert "Full dataset not found" in result.stderr
        assert "medicaid-provider-spending.csv" in result.stderr
        assert not (tmp_path / "data").exists()

    def test_parse_args_defaults(self):
        from main import parse_args
        import sys
        old_argv = sys.argv
        sys.argv = ["main.py"]
        args = parse_args()
        sys.argv = old_argv
        assert args.sections is None
        assert args.skip_fraud is False
        assert args.sample is False

    def test_should_run_all(self):
        from main import should_run
        import argparse
        args = argparse.Namespace(sections=None, skip_fraud=False)
        for i in range(1, 41):
            assert should_run(i, args) is True

    def test_should_run_skip_fraud(self):
        from main import should_run
        import argparse
        args = argparse.Namespace(sections=None, skip_fraud=True)
        assert should_run(1, args) is True
        assert should_run(32, args) is True
        assert should_run(33, args) is False
        assert should_run(40, args) is False

    def test_should_run_specific_sections(self):
        from main import should_run
        import argparse
        args = argparse.Namespace(sections=[1, 5, 32], skip_fraud=False)
        assert should_run(1, args) is True
        assert should_run(5, args) is True
        assert should_run(32, args) is True
        assert should_run(2, args) is False
        assert should_run(33, args) is False

    def test_run_section_error_handling(self):
        from main import run_section

        def failing_func(*args):
            raise ValueError("Test error")

        result = run_section(99, failing_func, "a", "b")
        assert result is None  # Should catch error and return None
