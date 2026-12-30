# TODO

## Workflowz review — 2026-11-10

- [x] **WF-01** (P1) Completed 2026-12-03 in `869d793`.
  [The orchestrator](medicaid_analysis/main.py) records failed sections,
  logs the incomplete run and exits with status 1. The multi-scale runner
  uses that status when reporting each scale.
- [x] **WF-02** (P2) Completed 2026-12-23 in `c0d02aa`.
  [The multi-scale summary](medicaid_analysis/run_multi_scale.py) uses
  `unknown` for an unsupported scale and reports failure without a lookup error.
- [x] **WF-03** (P2) Completed 2026-12-23 in `c0d02aa`.
  [Section 17](medicaid_analysis/stats/distribution_tests.py) logs a warning
  when the normality test fails or returns NaN. The p-value and normality
  decision remain missing.

[Regression checks](medicaid_analysis/tests/test_regressions.py) cover all three cases.
