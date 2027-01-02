"""Repository-standard sanity tests for hhs-opendata."""

import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_required_docs_exist() -> None:
    for rel in (
        "docs/README.md",
        "docs/repository-standard.md",
        "docs/documentation-index.md",
        "docs/verification.md",
        "docs/manuscript/config.yaml",
        "docs/manuscript/references.bib",
        "docs/api/README.md",
    ):
        assert (ROOT / rel).is_file(), rel


def test_manuscript_sections_exist() -> None:
    text = (ROOT / "docs" / "manuscript" / "config.yaml").read_text(encoding="utf-8")
    assert "files:" in text


def test_api_index_links_to_replay_and_analysis_entry_points() -> None:
    index = ROOT / "docs/api/index.md"
    targets = re.findall(r"\]\(([^)]+)\)", index.read_text(encoding="utf-8"))
    local = {target.split("#")[0] for target in targets if "://" not in target}
    assert {
        "../replay_archive.py",
        "../../medicaid_analysis/main.py",
        "../../medicaid_analysis/create_sample.py",
        "../../medicaid_analysis/run_multi_scale.py",
        "../analysis/modules.md",
    } <= local
    for target in local:
        assert (index.parent / target).exists(), target


def test_replay_stops_when_snapshot_is_missing(tmp_path: Path) -> None:
    """Check the documented revision against a checkout with no history."""
    index = (ROOT / "docs/api/index.md").read_text(encoding="utf-8")
    pin = re.search(r"git cat-file -e '([0-9a-f]{40})\^\{commit\}'", index)
    assert pin is not None

    # Keep inherited Git variables from selecting the caller's repository.
    env = {"PATH": os.environ["PATH"], "GIT_CONFIG_GLOBAL": os.devnull}
    subprocess.run(
        ["git", "init", "--quiet", "--template="], cwd=tmp_path, env=env, check=True
    )
    docs = tmp_path / "docs"
    docs.mkdir()
    script = docs / "replay_archive.py"
    shutil.copyfile(ROOT / "docs/replay_archive.py", script)
    result = subprocess.run(
        [sys.executable, str(script)], cwd=tmp_path, env=env, capture_output=True, text=True
    )

    assert result.returncode != 0
    assert pin.group(1) in result.stderr
    assert not (tmp_path / "output").exists()


def test_replay_pin_matches_the_runbooks() -> None:
    script = (ROOT / "docs/replay_archive.py").read_text(encoding="utf-8")
    pin, = re.findall(r'^SNAPSHOT = "([0-9a-f]{40})"$', script, re.MULTILINE)
    assert pin == "19ced1e2c5c41ffaf489622d4f85f988ae9aecd9"
    for path in ("docs/reproduce.md", "docs/api/index.md", "docs/api/README.md"):
        assert pin in (ROOT / path).read_text(encoding="utf-8"), path


def test_replay_from_default_branch_history(tmp_path: Path) -> None:
    """A locally retained object alone does not establish reachability."""
    pin = "19ced1e2c5c41ffaf489622d4f85f988ae9aecd9"
    env = {"PATH": os.environ["PATH"], "GIT_CONFIG_GLOBAL": os.devnull, "GIT_NO_LAZY_FETCH": "1"}

    def git(*args: str) -> str:
        return subprocess.check_output(["git", *args], cwd=ROOT, env=env, text=True).strip()

    if git("rev-parse", "--is-shallow-repository") == "true":
        import pytest

        pytest.skip("The archive replay job requires full history")
    git("merge-base", "--is-ancestor", pin, "HEAD")

    # Keep generated evidence outside the checkout and use its Git history read-only.
    docs = tmp_path / "docs"
    docs.mkdir()
    script = docs / "replay_archive.py"
    shutil.copyfile(ROOT / "docs/replay_archive.py", script)
    env["GIT_DIR"] = git("rev-parse", "--absolute-git-dir")
    subprocess.run([sys.executable, str(script)], cwd=tmp_path, env=env, check=True)
    evidence = json.loads((tmp_path / "output/data/archive-evidence.json").read_text(encoding="utf-8"))
    assert evidence["source_revision"] == pin
    assert set(evidence["inputs"]) == {"yearly", "eda", "plot"}


def test_render_rejects_unsupported_formats_before_writing(tmp_path: Path) -> None:
    output_dir = tmp_path / "rendered"
    result = subprocess.run(
        [
            sys.executable,
            str(ROOT / "scripts/render_manuscript.py"),
            "--formats",
            "md,hmtl",
            "--output-dir",
            str(output_dir),
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 2
    assert "unsupported manuscript formats: hmtl" in result.stderr
    assert not result.stdout
    assert not output_dir.exists()
