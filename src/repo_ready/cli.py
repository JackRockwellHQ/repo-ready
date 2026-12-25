"""Command-line interface for repo-ready."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .checks import evaluate, render_badge, render_text
from .init_files import init_repo, render_actions
from .release_notes import GitError, generate


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="repo-ready",
        description=(
            "Check whether a repository is ready for open-source contributors, "
            "generate the missing starter files, and draft release notes."
        ),
    )
    parser.add_argument("--version", action="version", version=f"repo-ready {__version__}")
    subparsers = parser.add_subparsers(dest="command", required=True)

    check = subparsers.add_parser(
        "check", help="Score a repository's open-source readiness (out of 100)."
    )
    check.add_argument("path", nargs="?", default=".", help="Repository path (default: .)")
    check.add_argument("--json", action="store_true", help="Print the report as JSON.")
    check.add_argument(
        "--min-score",
        type=int,
        default=0,
        metavar="N",
        help="Exit non-zero if the score is below N (default: 0, never fails).",
    )

    badge = subparsers.add_parser(
        "badge", help="Emit Shields.io endpoint JSON for the readiness score."
    )
    badge.add_argument("path", nargs="?", default=".", help="Repository path (default: .)")

    init = subparsers.add_parser(
        "init", help="Generate missing starter files (never overwrites)."
    )
    init.add_argument("path", nargs="?", default=".", help="Repository path (default: .)")
    init.add_argument(
        "--dry-run",
        action="store_true",
        help="Show what would be created without writing anything.",
    )

    notes = subparsers.add_parser(
        "release-notes", help="Generate Markdown release notes from git history."
    )
    notes.add_argument("path", nargs="?", default=".", help="Repository path (default: .)")
    notes.add_argument(
        "--since",
        metavar="REF",
        default=None,
        help="Only include commits after this tag/ref (default: latest tag, else all).",
    )
    notes.add_argument(
        "--until", metavar="REF", default="HEAD", help="End ref (default: HEAD)."
    )
    notes.add_argument(
        "--output",
        metavar="FILE",
        default=None,
        help="Write notes to FILE instead of stdout.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    if args.command == "check":
        report = evaluate(args.path)
        if args.json:
            print(json.dumps(report.to_dict(), indent=2))
        else:
            print(render_text(report))
        return 0 if report.score >= args.min_score else 1

    if args.command == "badge":
        print(json.dumps(render_badge(evaluate(args.path)), indent=2))
        return 0

    if args.command == "init":
        actions = init_repo(args.path, dry_run=args.dry_run)
        print(render_actions(actions, dry_run=args.dry_run))
        return 0

    if args.command == "release-notes":
        try:
            notes = generate(args.path, since=args.since, until=args.until)
        except GitError as error:
            print(f"error: {error}", file=sys.stderr)
            print(
                "hint: release-notes needs a git repository with at least one commit.",
                file=sys.stderr,
            )
            return 2
        if args.output:
            Path(args.output).write_text(notes, encoding="utf-8")
            print(f"Wrote {args.output}")
        else:
            print(notes, end="")
        return 0

    return 2  # pragma: no cover - argparse enforces a valid subcommand


if __name__ == "__main__":
    raise SystemExit(main())
