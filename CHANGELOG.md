# Changelog

All notable changes to `hhs-opendata` are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and
[Calendar Versioning](https://calver.org/).

## [Unreleased]

### Fixed

- Reject stale manuscript renders when the configuration or bibliography changes.
- Report malformed render manifests and missing source or output digest maps.

- Read the three archived artifacts from their original commit on the
  default branch history so fresh clones can replay them (#39).
- Center each S22 spending growth label on its year’s bar after filtering
  missing changes (#41). The annual totals and archived figures are unchanged.
- Document the replay and raw-data interfaces and record the completed
  workflow fixes (#39, #40).

## [2026.12.29] (planned)

### Changed

- Use calendar versions for development. Keep earlier release identifiers unchanged.
- Align the CodeMeta license field with `LICENSE` and `CITATION.cff` (MIT).
- Run the CLI help regression from its module directory so the root and analysis test commands both work.

## [0.1.0] - 2026-12-26

### Added

- Docxology public-repository standard surfaces: `docs/`, `docs/manuscript/`,
  `docs/api/`, `docs/guides/`, verification notes, citation metadata, tests/CI
  baseline, and version alignment.
