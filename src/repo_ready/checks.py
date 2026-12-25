"""Open-source readiness checks for a local repository.

Everything here is pure filesystem inspection: no network calls, no
third-party dependencies.
"""

from __future__ import annotations

import re
from dataclasses import asdict, dataclass, field
from pathlib import Path


@dataclass
class Check:
    """A single readiness check."""

    id: str
    label: str
    points: int
    passed: bool
    fix: str

    @property
    def earned(self) -> int:
        return self.points if self.passed else 0


@dataclass
class Report:
    """The result of evaluating a repository."""

    path: str
    checks: list[Check] = field(default_factory=list)

    @property
    def score(self) -> int:
        return sum(check.earned for check in self.checks)

    @property
    def max_score(self) -> int:
        return sum(check.points for check in self.checks)

    @property
    def missing(self) -> list[Check]:
        return [check for check in self.checks if not check.passed]

    def to_dict(self) -> dict:
        return {
            "path": self.path,
            "score": self.score,
            "max_score": self.max_score,
            "checks": [
                {**asdict(check), "earned": check.earned} for check in self.checks
            ],
        }


def _root_files(root: Path) -> dict[str, Path]:
    """Map lower-cased file names in the repo root to their paths."""
    found: dict[str, Path] = {}
    if not root.is_dir():
        return found
    for entry in root.iterdir():
        if entry.is_file():
            found.setdefault(entry.name.lower(), entry)
    return found


def _find(root: Path, names: list[str]) -> Path | None:
    """Find the first existing file among candidate relative paths."""
    for name in names:
        candidate = root / name
        if candidate.is_file():
            return candidate
    return None


def _find_prefixed(root_files: dict[str, Path], prefixes: tuple[str, ...]) -> Path | None:
    for name, path in root_files.items():
        if name.startswith(prefixes):
            return path
    return None


def _read_text(path: Path | None) -> str:
    if path is None:
        return ""
    try:
        return path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""


def _has_issue_templates(root: Path) -> bool:
    template_dir = root / ".github" / "ISSUE_TEMPLATE"
    if template_dir.is_dir():
        return any(
            entry.is_file() and entry.suffix.lower() in {".md", ".yml", ".yaml"}
            for entry in template_dir.iterdir()
        )
    return _find(root, [".github/issue_template.md", ".github/ISSUE_TEMPLATE.md"]) is not None


def _has_pr_template(root: Path) -> bool:
    if _find(
        root,
        [
            ".github/pull_request_template.md",
            ".github/PULL_REQUEST_TEMPLATE.md",
            "pull_request_template.md",
            "docs/pull_request_template.md",
        ],
    ):
        return True
    template_dir = root / ".github" / "PULL_REQUEST_TEMPLATE"
    return template_dir.is_dir() and any(entry.is_file() for entry in template_dir.iterdir())


def _has_ci(root: Path) -> bool:
    workflows = root / ".github" / "workflows"
    if workflows.is_dir() and any(
        entry.is_file() and entry.suffix.lower() in {".yml", ".yaml"}
        for entry in workflows.iterdir()
    ):
        return True
    # Common non-GitHub CI configs also count.
    return _find(
        root,
        [".gitlab-ci.yml", ".circleci/config.yml", "azure-pipelines.yml", ".travis.yml"],
    ) is not None


def _has_tests(root: Path) -> bool:
    for name in ("tests", "test", "spec", "__tests__"):
        directory = root / name
        if directory.is_dir() and any(directory.rglob("*")):
            return True
    # Otherwise look for test files, skipping vendored/hidden trees.
    skip = {".git", ".venv", "venv", "node_modules", "__pycache__"}
    for entry in root.rglob("*"):
        if any(part in skip for part in entry.parts):
            continue
        if entry.is_file() and (
            (entry.name.startswith("test_") and entry.suffix == ".py")
            or entry.name.endswith(("_test.py", ".test.js", ".test.ts", "_test.go"))
        ):
            return True
    return False


def evaluate(path: str | Path) -> Report:
    """Score the repository at *path* out of 100."""
    root = Path(path).expanduser().resolve()
    root_files = _root_files(root)

    readme = _find_prefixed(root_files, ("readme",))
    readme_text = _read_text(readme)
    readme_lower = readme_text.lower()

    checks = [
        Check(
            "readme_exists",
            "README present",
            10,
            readme is not None,
            "Add a README.md explaining what the project is and who it is for.",
        ),
        Check(
            "readme_title",
            "README has a title heading",
            5,
            bool(re.search(r"^#\s+\S", readme_text, flags=re.MULTILINE)),
            "Start README.md with a '# Project name' heading.",
        ),
        Check(
            "readme_install",
            "README explains installation",
            5,
            "install" in readme_lower,
            "Add an 'Installation' section with the exact install command.",
        ),
        Check(
            "readme_usage",
            "README shows usage / examples",
            5,
            any(word in readme_lower for word in ("usage", "example", "quickstart", "getting started")),
            "Add a 'Usage' section with a copy-pasteable example.",
        ),
        Check(
            "readme_license",
            "README mentions the license",
            5,
            "license" in readme_lower,
            "Add a short 'License' section to README.md pointing at LICENSE.",
        ),
        Check(
            "license_exists",
            "LICENSE file present",
            10,
            _find_prefixed(root_files, ("license", "licence", "copying")) is not None,
            "Add a LICENSE file (e.g. MIT) so people know they may use your code.",
        ),
        Check(
            "contributing",
            "CONTRIBUTING guide present",
            10,
            _find(root, ["CONTRIBUTING.md", ".github/CONTRIBUTING.md", "docs/CONTRIBUTING.md"]) is not None,
            "Add CONTRIBUTING.md: how to set up, run tests, and open a pull request.",
        ),
        Check(
            "code_of_conduct",
            "CODE_OF_CONDUCT present",
            5,
            _find(root, ["CODE_OF_CONDUCT.md", ".github/CODE_OF_CONDUCT.md", "docs/CODE_OF_CONDUCT.md"]) is not None,
            "Add a short CODE_OF_CONDUCT.md so contributors know the ground rules.",
        ),
        Check(
            "security",
            "SECURITY policy present",
            5,
            _find(root, ["SECURITY.md", ".github/SECURITY.md", "docs/SECURITY.md"]) is not None,
            "Add SECURITY.md explaining how to report vulnerabilities privately.",
        ),
        Check(
            "issue_templates",
            "Issue templates present",
            10,
            _has_issue_templates(root),
            "Add .github/ISSUE_TEMPLATE/bug_report.md and feature_request.md.",
        ),
        Check(
            "pr_template",
            "Pull request template present",
            5,
            _has_pr_template(root),
            "Add .github/pull_request_template.md with a small checklist.",
        ),
        Check(
            "ci_workflow",
            "CI workflow present",
            10,
            _has_ci(root),
            "Add .github/workflows/ci.yml that runs your tests on push and PRs.",
        ),
        Check(
            "tests",
            "Tests present",
            10,
            _has_tests(root),
            "Add a tests/ directory; even a few tests build contributor trust.",
        ),
        Check(
            "gitignore",
            ".gitignore present",
            3,
            (root / ".gitignore").is_file(),
            "Add a .gitignore for build artifacts, caches, and local env files.",
        ),
        Check(
            "changelog",
            "CHANGELOG present",
            2,
            _find_prefixed(root_files, ("changelog",)) is not None,
            "Add CHANGELOG.md and note user-visible changes per release.",
        ),
    ]
    return Report(path=str(root), checks=checks)


def render_badge(report: Report) -> dict:
    """Return the Shields.io endpoint JSON for this report's score."""
    percentage = 100 * report.score / report.max_score if report.max_score else 0
    if percentage >= 90:
        color = "brightgreen"
    elif percentage >= 70:
        color = "green"
    elif percentage >= 40:
        color = "yellow"
    else:
        color = "red"
    return {
        "schemaVersion": 1,
        "label": "repo readiness",
        "message": f"{report.score}/{report.max_score}",
        "color": color,
    }


def render_text(report: Report) -> str:
    """Render a human-readable report."""
    lines: list[str] = []
    lines.append(f"repo-ready check: {report.path}")
    lines.append("")
    for check in report.checks:
        mark = "PASS" if check.passed else "MISS"
        lines.append(f"  [{mark}] {check.label} ({check.earned}/{check.points})")
    lines.append("")
    filled = round(report.score / report.max_score * 20) if report.max_score else 0
    bar = "#" * filled + "-" * (20 - filled)
    lines.append(f"Score: {report.score}/{report.max_score}  [{bar}]")
    if report.missing:
        lines.append("")
        lines.append("Fixes, highest value first:")
        for check in sorted(report.missing, key=lambda c: -c.points):
            lines.append(f"  - (+{check.points}) {check.fix}")
        lines.append("")
        lines.append("Tip: run `repo-ready init` to generate the missing starter files.")
    else:
        lines.append("")
        lines.append("All checks passed. This repo looks ready for contributors.")
    return "\n".join(lines)
