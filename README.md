# repo-ready

**Is your repository ready for open-source contributors?**

Publishing code is easy. Making a repository that strangers can actually
contribute to is not: a clear README, a license, contribution guidelines,
issue templates, CI, tests... `repo-ready` checks a local repository for
all of these, scores it out of 100, tells you exactly what to fix, and can
generate the missing starter files for you.

- Zero dependencies — Python 3.10+ standard library only
- No network calls; everything is local filesystem and `git log` inspection
- Works on any repository, not just Python projects

## Installation

Install from source (PyPI release planned):

```bash
git clone https://github.com/JackRockwellHQ/repo-ready.git
cd repo-ready
pip install .
```

Or run it without installing:

```bash
PYTHONPATH=src python -m repo_ready --help
```

## Usage

### `check` — score a repository

```bash
repo-ready check [path] [--json] [--min-score N]
```

Example output:

```text
$ repo-ready check .
repo-ready check: /home/you/my-project

  [PASS] README present (10/10)
  [PASS] README has a title heading (5/5)
  [MISS] README explains installation (0/5)
  [PASS] README shows usage / examples (5/5)
  [MISS] README mentions the license (0/5)
  [PASS] LICENSE file present (10/10)
  [MISS] CONTRIBUTING guide present (0/10)
  [MISS] CODE_OF_CONDUCT present (0/5)
  [MISS] SECURITY policy present (0/5)
  [MISS] Issue templates present (0/10)
  [MISS] Pull request template present (0/5)
  [PASS] CI workflow present (10/10)
  [PASS] Tests present (10/10)
  [PASS] .gitignore present (3/3)
  [MISS] CHANGELOG present (0/2)

Score: 53/100  [###########---------]

Fixes, highest value first:
  - (+10) Add CONTRIBUTING.md: how to set up, run tests, and open a pull request.
  - (+10) Add .github/ISSUE_TEMPLATE/bug_report.md and feature_request.md.
  ...
```

Use `--json` for machine-readable output, and `--min-score N` in CI to fail
the build when readiness drops below `N` (for example, this project's own
CI requires a score of 100).

### `badge` — output a Shields.io endpoint payload

```bash
repo-ready badge [path]
repo-ready badge . > readiness.json
```

This uses the same score as `check` and emits only a JSON object with
`schemaVersion`, `label`, `message` (score / maximum), and `color`.
The colors are red below 40%, yellow from 40%, green from 70%, and
brightgreen from 90%.

Publish `readiness.json` to a publicly reachable HTTPS URL, then use a
[Shields.io endpoint badge](https://shields.io/badges/endpoint-badge) with
that URL. Run the command again in CI to refresh the published JSON as
the repository changes. The command itself requires no network access.

### `init` — generate the missing starter files

```bash
repo-ready init [path] [--dry-run]
```

Creates `README.md`, `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`, `SECURITY.md`,
`CHANGELOG.md`, issue templates, and a pull request template — only where
they are missing. Existing files are never overwritten; an existing
`.gitignore` is only appended to. A `LICENSE` is deliberately not
generated: choosing a license is the project owner's decision.
Use `--dry-run` to preview first.

### `release-notes` — draft notes from git history

```bash
repo-ready release-notes [path] [--since REF] [--until REF] [--output FILE]
```

Groups commits since a tag/ref (default: latest tag) by
[Conventional Commits](https://www.conventionalcommits.org/) type:

```markdown
# Release notes since v0.1.0

## Features

- **cli:** add --json output

## Bug fixes

- handle repositories without a README
```

## What gets checked

| Area | Points |
| --- | ---: |
| README present, title, installation, usage, license section | 30 |
| LICENSE file | 10 |
| CONTRIBUTING guide | 10 |
| CODE_OF_CONDUCT | 5 |
| SECURITY policy | 5 |
| Issue templates | 10 |
| Pull request template | 5 |
| CI workflow | 10 |
| Tests | 10 |
| .gitignore | 3 |
| CHANGELOG | 2 |
| **Total** | **100** |

## Roadmap

- [ ] Publish to PyPI
- [ ] Config file (`.repo-ready.toml`) to enable/disable checks and reweight scores
- [ ] More checks: README badges, examples directory, `pyproject.toml` metadata,
      funding file, code owners
- [ ] `init --license MIT` to generate a license with your name and year
- [ ] Check a remote GitHub repository by URL (opt-in, via the GitHub API)

## Contributing

Contributions are welcome — see [CONTRIBUTING.md](CONTRIBUTING.md).
Good first issues are labelled
[`good first issue`](https://github.com/JackRockwellHQ/repo-ready/labels/good%20first%20issue).

## License

MIT — see [LICENSE](LICENSE).
