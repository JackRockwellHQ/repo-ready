# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added

- Report optional GitHub sponsorship configuration (`.github/FUNDING.yml`)
  without changing the 100-point readiness score.

## [0.1.0] - 2026-12-23

### Added

- `repo-ready check` — score a repository's open-source readiness out of
  100 (README quality signals, LICENSE, CONTRIBUTING, CODE_OF_CONDUCT,
  SECURITY, issue/PR templates, CI, tests, .gitignore, CHANGELOG), with
  `--json` output and a `--min-score` CI gate.
- `repo-ready init` — generate missing starter files without overwriting
  anything, with `--dry-run` preview.
- `repo-ready release-notes` — draft Markdown release notes from git
  history, grouping Conventional Commits by type.
