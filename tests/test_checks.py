import tempfile
import unittest
from pathlib import Path

from repo_ready.checks import evaluate, render_text


def make_full_repo(root: Path) -> None:
    (root / "README.md").write_text(
        "# Demo\n\n## Installation\n\npip install demo\n\n"
        "## Usage\n\ndemo run\n\n## License\n\nMIT\n",
        encoding="utf-8",
    )
    for name in ("LICENSE", "CONTRIBUTING.md", "CODE_OF_CONDUCT.md",
                 "SECURITY.md", "CHANGELOG.md", ".gitignore"):
        (root / name).write_text("placeholder\n", encoding="utf-8")
    templates = root / ".github" / "ISSUE_TEMPLATE"
    templates.mkdir(parents=True)
    (templates / "bug_report.md").write_text("bug\n", encoding="utf-8")
    (root / ".github" / "pull_request_template.md").write_text("pr\n", encoding="utf-8")
    workflows = root / ".github" / "workflows"
    workflows.mkdir(parents=True)
    (workflows / "ci.yml").write_text("name: CI\n", encoding="utf-8")
    tests = root / "tests"
    tests.mkdir()
    (tests / "test_demo.py").write_text("def test_ok():\n    assert True\n", encoding="utf-8")


class TestEvaluate(unittest.TestCase):
    def test_empty_directory_scores_zero(self):
        with tempfile.TemporaryDirectory() as tmp:
            report = evaluate(tmp)
            self.assertEqual(report.score, 0)
            self.assertEqual(report.max_score, 100)
            self.assertEqual(len(report.missing), sum(check.points > 0 for check in report.checks))

    def test_full_repo_scores_100(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            make_full_repo(root)
            report = evaluate(root)
            self.assertEqual(report.score, 100, report.to_dict())
            self.assertEqual(report.missing, [])

    def test_readme_signals_are_scored_separately(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "README.md").write_text("# Only a title\n", encoding="utf-8")
            report = evaluate(root)
            by_id = {check.id: check for check in report.checks}
            self.assertTrue(by_id["readme_exists"].passed)
            self.assertTrue(by_id["readme_title"].passed)
            self.assertFalse(by_id["readme_install"].passed)
            self.assertFalse(by_id["readme_usage"].passed)
            self.assertEqual(report.score, 15)

    def test_funding_file_optional(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            make_full_repo(root)
            report = evaluate(root)
            funding = next(check for check in report.checks if check.id == "funding")
            self.assertFalse(funding.passed)
            self.assertEqual(funding.points, 0)
            self.assertNotIn(funding, report.missing)
            self.assertEqual(report.score, 100)
            self.assertIn("FUNDING.yml not present (optional)", render_text(report))

            funding_path = root / ".github" / "FUNDING.yml"
            funding_path.mkdir()
            self.assertFalse(next(check for check in evaluate(root).checks
                                  if check.id == "funding").passed)
            funding_path.rmdir()
            funding_path.write_text("github: demo\n", encoding="utf-8")
            report = evaluate(root)
            self.assertTrue(next(check for check in report.checks
                                 if check.id == "funding").passed)
            self.assertEqual(report.score, 100)
            self.assertEqual(report.max_score, 100)
            self.assertIn("FUNDING.yml present (optional)", render_text(report))

    def test_report_dict_is_json_friendly(self):
        with tempfile.TemporaryDirectory() as tmp:
            data = evaluate(tmp).to_dict()
            self.assertEqual(data["max_score"], 100)
            self.assertTrue(all("earned" in check for check in data["checks"]))


if __name__ == "__main__":
    unittest.main()
