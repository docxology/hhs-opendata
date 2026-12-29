# Versioning and releases

Use calendar versions (`YYYY.MM.DD`) for development. The current development
version is `2026.12.29`. Keep package metadata, `CITATION.cff`, CodeMeta,
manuscript metadata and the first numbered changelog entry aligned. A planned
entry identifies work in progress.

The analysis manifest and its local entry in `medicaid_analysis/uv.lock` use the same version. Keep archived data and report dates unchanged.

Before release, regenerate derived documentation, run the tests and add
release notes under `docs/releases/`. Tag only with maintainer authorization.
Preserve existing tags and minted DOIs.
