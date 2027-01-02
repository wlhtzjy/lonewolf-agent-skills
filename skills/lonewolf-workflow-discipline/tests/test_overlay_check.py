"""Negative-control tests for scripts/overlay_check.py (standard library only)."""
import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "scripts"))
import overlay_check as oc  # noqa: E402

FROZEN = "# 题目\n\n第一层判断。\n\n第二层判断。\n"
GOOD = (
    "# 题目\n\n第一层判断。（[甲理论](#note-1)）\n\n第二层判断。（[乙理论](#note-2)）\n\n"
    "## 理论注释\n\n<a id=\"note-1\"></a>\n### 甲理论\n\n<a id=\"note-2\"></a>\n### 乙理论\n"
    "\n## 可独立展开的选题\n\n1. 问题（R002）\n\n## 取舍说明\n\n本次没有需要说明的取舍\n"
)


class OverlayCheckTests(unittest.TestCase):
    def test_self_test(self):
        self.assertEqual(oc.self_test(), 0)

    def test_good_passes(self):
        oc.check(FROZEN, GOOD)

    def test_crlf_tolerated(self):
        oc.check(FROZEN.replace("\n", "\r\n"), GOOD.replace("\n", "\r\n"))

    def test_body_edit_fails(self):
        with self.assertRaises(oc.CheckError):
            oc.check(FROZEN, GOOD.replace("第一层判断。", "第一层判断更强。"))

    def test_order_mismatch_fails(self):
        swapped = GOOD.replace('id="note-1"', 'id="TMP"').replace('id="note-2"', 'id="note-1"').replace('id="TMP"', 'id="note-2"')
        with self.assertRaises(oc.CheckError):
            oc.check(FROZEN, swapped)

    def test_missing_note_fails(self):
        with self.assertRaises(oc.CheckError):
            oc.check(FROZEN, GOOD.replace('<a id="note-2"></a>\n### 乙理论\n', ""))

    def test_appendix_order_fails(self):
        bad = GOOD.replace("## 可独立展开的选题", "## TMPX").replace("## 取舍说明", "## 可独立展开的选题").replace("## TMPX", "## 取舍说明")
        with self.assertRaises(oc.CheckError):
            oc.check(FROZEN, bad)

    def test_notes_after_appendix_fails(self):
        with self.assertRaises(oc.CheckError):
            oc.check(FROZEN, FROZEN + "\n## 取舍说明\n\n无\n\n## 理论注释\n")

    def test_cli_exit_codes(self):
        with tempfile.TemporaryDirectory() as d:
            b, f = os.path.join(d, "b.md"), os.path.join(d, "f.md")
            with open(b, "w", encoding="utf-8") as baseline_file:
                baseline_file.write(FROZEN)
            with open(f, "w", encoding="utf-8") as final_file:
                final_file.write(GOOD)
            self.assertEqual(oc.main(["--baseline", b, "--final", f]), 0)
            with open(f, "w", encoding="utf-8") as final_file:
                final_file.write(GOOD.replace("第二层", "第三层"))
            self.assertEqual(oc.main(["--baseline", b, "--final", f]), 1)
            self.assertEqual(oc.main(["--baseline", b]), 2)


if __name__ == "__main__":
    unittest.main()
