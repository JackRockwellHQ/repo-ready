import io
import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

from repo_ready.checks import Check, Report, render_badge
from repo_ready.cli import main


def run_cli(*args: str) -> tuple[int, str]:
    buffer = io.StringIO()
    with redirect_stdout(buffer), redirect_stderr(io.StringIO()):
        code = main(list(args))
    return code, buffer.getvalue()


class TestCli(unittest.TestCase):
    def test_check_json_and_min_score_exit_code(self):
        with tempfile.TemporaryDirectory() as tmp:
            code, output = run_cli("check", tmp, "--json")
            self.assertEqual(code, 0)
            self.assertEqual(json.loads(output)["score"], 0)

            code, _ = run_cli("check", tmp, "--min-score", "50")
            self.assertEqual(code, 1)

    def test_badge_emits_shields_endpoint_json(self):
        with tempfile.TemporaryDirectory() as tmp:
            code, output = run_cli("badge", tmp)
            self.assertEqual(code, 0)
            self.assertEqual(json.loads(output), {
                "schemaVersion": 1,
                "label": "repo readiness",
                "message": "0/100",
                "color": "red",
            })

    def test_badge_uses_same_score_as_check(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "README.md").write_text(
                "# Demo\n\nInstallation, usage and license.\n", encoding="utf-8"
            )
            (root / "LICENSE").write_text("MIT", encoding="utf-8")
            code, report = run_cli("check", tmp, "--json")
            self.assertEqual(code, 0)
            score = json.loads(report)
            code, output = run_cli("badge", tmp)
            self.assertEqual(code, 0)
            badge = json.loads(output)
            self.assertEqual(badge["message"], f"{score['score']}/{score['max_score']}")
            self.assertEqual(badge["color"], "yellow")

    def test_badge_color_boundaries(self):
        for score, color in [
            (39, "red"), (40, "yellow"), (69, "yellow"),
            (70, "green"), (89, "green"), (90, "brightgreen"),
            (100, "brightgreen"),
        ]:
            with self.subTest(score=score):
                report = Report(".", [
                    Check("passed", "Passed", score, True, ""),
                    Check("missing", "Missing", 100 - score, False, ""),
                ])
                self.assertEqual(render_badge(report)["color"], color)
        self.assertEqual(render_badge(Report("."))["color"], "red")

    def test_init_dry_run_via_cli(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "demo"
            code, output = run_cli("init", str(target), "--dry-run")
            self.assertEqual(code, 0)
            self.assertIn("would create", output)
            self.assertFalse(target.exists())

    def test_release_notes_without_git_fails_cleanly(self):
        with tempfile.TemporaryDirectory() as tmp:
            code, _ = run_cli("release-notes", tmp)
            self.assertEqual(code, 2)


if __name__ == "__main__":
    unittest.main()
