#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""budget_board 回归（纯标准库 unittest）：
    python3 -m unittest discover -s tests -v
"""
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import budget_board  # noqa: E402

GOOD_ENTRY = textwrap.dedent(
    """\
    ---
    name: demo-skill
    description: 演示用
    metadata:
      version: "0.1.0"
      author: 孤狼
    ---

    # 演示

    细则见 `references/a.md`。
    """
)


def make_skill(root: Path, dirname: str, name: str, version: str, extra: str = "") -> Path:
    d = root / dirname
    (d / "references").mkdir(parents=True)
    (d / "references" / "a.md").write_text("# a\n", encoding="utf-8")
    entry = GOOD_ENTRY.replace("demo-skill", name).replace('"0.1.0"', f'"{version}"') + extra
    (d / "SKILL.md").write_text(entry, encoding="utf-8")
    (d / "CHANGELOG.md").write_text(f"# CHANGELOG\n\n## {version}（2026-12-22）\n\n- 首版。\n",
                                    encoding="utf-8")
    return d


class TestBudgetBoard(unittest.TestCase):
    def test_clean_skill_passes(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            make_skill(root, "demo-skill", "demo-skill", "0.1.0")
            recs = budget_board.collect(root, 120, 500)
            self.assertEqual(len(recs), 1)
            self.assertEqual(recs[0]["issues"], [])
            self.assertEqual(recs[0]["refs"], 1)

    def test_name_dir_mismatch(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            make_skill(root, "wrong-dir", "demo-skill", "0.1.0")
            recs = budget_board.collect(root, 120, 500)
            self.assertTrue(any(i["code"] == "name_dir_mismatch" for i in recs[0]["issues"]))

    def test_ref_link_missing(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            d = make_skill(root, "demo-skill", "demo-skill", "0.1.0")
            (d / "references" / "a.md").unlink()
            recs = budget_board.collect(root, 120, 500)
            self.assertTrue(any(i["code"] == "ref_link_missing" for i in recs[0]["issues"]))

    def test_entry_over_hard_limit(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            make_skill(root, "demo-skill", "demo-skill", "0.1.0", extra="\n填充\n" * 600)
            recs = budget_board.collect(root, 120, 500)
            self.assertTrue(any(i["code"] == "entry_over_hard" for i in recs[0]["issues"]))

    def test_entry_over_budget_is_deviation(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            make_skill(root, "demo-skill", "demo-skill", "0.1.0", extra="填充\n" * 200)
            recs = budget_board.collect(root, 120, 500)
            self.assertTrue(any(i["code"] == "entry_over_budget" for i in recs[0]["issues"]))
            self.assertEqual(budget_board.verdict(recs)[0], "有偏差")

    def test_version_changelog_mismatch(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            d = make_skill(root, "demo-skill", "demo-skill", "0.2.0")
            (d / "CHANGELOG.md").write_text("# CHANGELOG\n\n## 0.1.0\n\n- 旧。\n", encoding="utf-8")
            recs = budget_board.collect(root, 120, 500)
            self.assertTrue(any(i["code"] == "version_changelog_mismatch" for i in recs[0]["issues"]))

    def test_network_import_detected(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            d = make_skill(root, "demo-skill", "demo-skill", "0.1.0")
            (d / "scripts").mkdir()
            (d / "scripts" / "fetch.py").write_text(
                "import urllib.request as u\n\n\ndef get(url):\n    return u.urlopen(url)\n",
                encoding="utf-8")
            recs = budget_board.collect(root, 120, 500)
            self.assertTrue(any(i["code"] == "network_call" for i in recs[0]["issues"]))

    def test_network_word_in_docstring_not_flagged(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            d = make_skill(root, "demo-skill", "demo-skill", "0.1.0")
            (d / "scripts").mkdir()
            (d / "scripts" / "doc.py").write_text(
                '"""说明：不要 import requests。"""\nimport json\nprint(json.dumps({}))\n',
                encoding="utf-8")
            recs = budget_board.collect(root, 120, 500)
            self.assertFalse(any(i["code"] == "network_call" for i in recs[0]["issues"]))

    def test_token_est_positive(self):
        self.assertGreater(budget_board.token_est("中文混排 abc"), 0)

    def test_cli_exit_codes(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            make_skill(root, "demo-skill", "demo-skill", "0.1.0")
            self.assertEqual(budget_board.main([str(root)]), 0)
            self.assertEqual(budget_board.main([str(Path(td) / "missing")]), 2)


if __name__ == "__main__":
    unittest.main()
