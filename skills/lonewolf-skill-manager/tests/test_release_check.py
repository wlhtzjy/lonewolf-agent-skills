# -*- coding: utf-8 -*-
"""release_check.py 发行结构门回归测试（纯标准库 unittest）。"""
import importlib.util
import io
import tempfile
import unittest
import zipfile
from contextlib import redirect_stdout
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "release_check.py"
spec = importlib.util.spec_from_file_location("release_check", SCRIPT)
M = importlib.util.module_from_spec(spec)
spec.loader.exec_module(M)

FM = '---\nname: lonewolf-testskill\ndescription: 测试技能。\nmetadata:\n  version: "1.0.0"\n  author: 孤狼\n---\n\n# 孤狼测试管家\n'
GOOD_TS = (2026, 12, 3, 12, 0, 0)


def build_zip(path: Path, entries, ts=GOOD_TS):
    """entries: list of (arcname, content_str)."""
    with zipfile.ZipFile(path, "w") as zf:
        for arc, content in entries:
            info = zipfile.ZipInfo(arc, date_time=ts)
            zf.writestr(info, content)
    return path


def run_main(args):
    buf = io.StringIO()
    with redirect_stdout(buf):
        rc = M.main(args)
    return rc, buf.getvalue()


class TestReleaseCheck(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)

    def tearDown(self):
        self._tmp.cleanup()

    def good_zip(self, name="lonewolf-testskill-v1.0.0.zip"):
        return build_zip(self.root / name, [
            ("lonewolf-testskill/SKILL.md", FM),
            ("lonewolf-testskill/README.md", "# readme\n"),
            ("lonewolf-testskill/CHANGELOG.md", "# changelog\n"),
        ])

    def test_valid_zip_passes(self):
        r = M.check_zip(self.good_zip())
        self.assertTrue(r["ok"], r["findings"])

    def test_flat_zip_fails(self):
        p = build_zip(self.root / "lonewolf-testskill-v1.0.0.zip", [("SKILL.md", FM)])
        r = M.check_zip(p)
        self.assertFalse(r["ok"])
        self.assertIn("R2", [f["code"] for f in r["findings"] if not f["ok"]])

    def test_wrong_top_dir_fails(self):
        p = build_zip(self.root / "lonewolf-testskill-v1.0.0.zip", [("wrong-name/SKILL.md", FM)])
        r = M.check_zip(p)
        self.assertFalse(r["ok"])

    def test_filename_version_mismatch_fails(self):
        p = build_zip(self.root / "lonewolf-testskill-v9.9.9.zip", [("lonewolf-testskill/SKILL.md", FM)])
        r = M.check_zip(p)
        self.assertFalse(r["ok"])
        self.assertIn("R5", [f["code"] for f in r["findings"] if not f["ok"]])

    def test_dos_default_mtime_fails(self):
        p = build_zip(self.root / "lonewolf-testskill-v1.0.0.zip",
                      [("lonewolf-testskill/SKILL.md", FM)], ts=(1980, 1, 1, 0, 0, 0))
        r = M.check_zip(p)
        self.assertFalse(r["ok"])
        self.assertIn("R6", [f["code"] for f in r["findings"] if not f["ok"]])

    def test_junk_entries_fail(self):
        p = build_zip(self.root / "lonewolf-testskill-v1.0.0.zip", [
            ("lonewolf-testskill/SKILL.md", FM),
            ("__MACOSX/lonewolf-testskill/._SKILL.md", "junk"),
        ])
        r = M.check_zip(p)
        self.assertFalse(r["ok"])
        self.assertIn("R3", [f["code"] for f in r["findings"] if not f["ok"]])

    def test_missing_skill_md_fails(self):
        p = build_zip(self.root / "lonewolf-testskill-v1.0.0.zip", [("lonewolf-testskill/README.md", "x")])
        r = M.check_zip(p)
        self.assertFalse(r["ok"])

    def test_missing_version_fails(self):
        fm = FM.replace('  version: "1.0.0"\n', "")
        p = build_zip(self.root / "lonewolf-testskill-v1.0.0.zip", [("lonewolf-testskill/SKILL.md", fm)])
        r = M.check_zip(p)
        self.assertFalse(r["ok"])
        self.assertIn("R4", [f["code"] for f in r["findings"] if not f["ok"]])

    def test_traversal_path_fails(self):
        p = build_zip(self.root / "lonewolf-testskill-v1.0.0.zip", [
            ("lonewolf-testskill/SKILL.md", FM),
            ("lonewolf-testskill/../evil.md", "x"),
        ])
        r = M.check_zip(p)
        self.assertFalse(r["ok"])

    def test_missing_file_fails(self):
        r = M.check_zip(self.root / "nope.zip")
        self.assertFalse(r["ok"])

    def test_main_mixed_exit1(self):
        good = self.good_zip()
        bad = build_zip(self.root / "bad-v1.0.0.zip", [("SKILL.md", FM)])
        rc, out = run_main([str(good), str(bad)])
        self.assertEqual(rc, 1)
        self.assertIn("不通过 1", out)

    def test_main_all_good_exit0(self):
        rc, out = run_main([str(self.good_zip())])
        self.assertEqual(rc, 0)
        self.assertIn("通过 1", out)

    def test_help_exit0(self):
        with self.assertRaises(SystemExit) as cm:
            run_main(["--help"])
        self.assertEqual(cm.exception.code, 0)


if __name__ == "__main__":
    unittest.main()
