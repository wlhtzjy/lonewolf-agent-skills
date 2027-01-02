# -*- coding: utf-8 -*-
"""skill_inventory.py v2.2.0 回归测试（纯标准库 unittest）。"""
import importlib.util
import io
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "skill_inventory.py"
spec = importlib.util.spec_from_file_location("skill_inventory", SCRIPT)
M = importlib.util.module_from_spec(spec)
spec.loader.exec_module(M)

FM = '---\nname: {name}\ndescription: 测试技能，用于回归。\nmetadata:\n  version: "1.0.0"\n  author: 孤狼\n---\n\n# 孤狼测试管家\n\n## 调用播报\n\n首行与末行。\n'


def make_skill(root: Path, name="lonewolf-testskill", fm=None, body=""):
    d = root / name
    d.mkdir(parents=True, exist_ok=True)
    (d / "SKILL.md").write_text(fm if fm is not None else FM.format(name=name), encoding="utf-8")
    if body:
        (d / "extra.md").write_text(body, encoding="utf-8")
    return d


def run_main(args):
    buf = io.StringIO()
    with redirect_stdout(buf):
        rc = M.main(args)
    return rc, buf.getvalue()


class InventoryBase(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)

    def tearDown(self):
        self._tmp.cleanup()

    def codes(self, skill_dir):
        res = M.inventory_skill(skill_dir)
        return [i["code"] for i in res["compliance"]["issues"]], res


class TestCompliance(InventoryBase):
    def test_valid_skill_ok(self):
        d = make_skill(self.root)
        codes, res = self.codes(d)
        self.assertTrue(res["compliance"]["ok"])
        self.assertEqual(codes, [])

    def test_name_dir_mismatch(self):
        d = make_skill(self.root, name="lonewolf-testskill")
        (d / "SKILL.md").write_text(FM.format(name="lonewolf-other"), encoding="utf-8")
        codes, _ = self.codes(d)
        self.assertIn("name_dir_mismatch", codes)

    def test_name_missing(self):
        d = make_skill(self.root, fm='---\ndescription: 测试。\n---\n\n# 标题\n')
        codes, _ = self.codes(d)
        self.assertIn("name_missing", codes)

    def test_name_invalid_uppercase(self):
        d = make_skill(self.root, name="lonewolf-testskill")
        (d / "SKILL.md").write_text(FM.format(name="LoneWolf-Test"), encoding="utf-8")
        codes, _ = self.codes(d)
        self.assertIn("name_invalid", codes)

    def test_description_missing(self):
        d = make_skill(self.root, fm='---\nname: lonewolf-testskill\n---\n\n# 标题\n')
        codes, _ = self.codes(d)
        self.assertIn("description_missing", codes)

    def test_description_empty(self):
        d = make_skill(self.root, fm='---\nname: lonewolf-testskill\ndescription: "  "\n---\n\n# 标题\n')
        codes, _ = self.codes(d)
        self.assertIn("description_empty", codes)

    def test_description_too_long(self):
        d = make_skill(self.root, fm='---\nname: lonewolf-testskill\ndescription: ' + "长" * 1025 + '\n---\n\n# 标题\n')
        codes, _ = self.codes(d)
        self.assertIn("description_too_long", codes)

    def test_compatibility_too_long(self):
        d = make_skill(self.root, fm='---\nname: lonewolf-testskill\ndescription: 测试。\ncompatibility: ' + "x" * 501 + '\n---\n\n# 标题\n')
        codes, _ = self.codes(d)
        self.assertIn("compatibility_invalid", codes)

    def test_metadata_unquoted_number(self):
        d = make_skill(self.root, fm='---\nname: lonewolf-testskill\ndescription: 测试。\nmetadata:\n  version: 3.2\n---\n\n# 标题\n')
        codes, _ = self.codes(d)
        self.assertIn("metadata_value_not_string", codes)

    def test_metadata_unquoted_bool(self):
        d = make_skill(self.root, fm='---\nname: lonewolf-testskill\ndescription: 测试。\nmetadata:\n  flag: true\n---\n\n# 标题\n')
        codes, _ = self.codes(d)
        self.assertIn("metadata_value_not_string", codes)

    def test_frontmatter_missing(self):
        d = make_skill(self.root, fm="# 没有 frontmatter\n")
        codes, _ = self.codes(d)
        self.assertIn("frontmatter_parse", codes)

    def test_over_500_lines_warning(self):
        d = make_skill(self.root, fm=FM.format(name="lonewolf-testskill") + "\n".join(f"行{i}" for i in range(600)))
        codes, _ = self.codes(d)
        self.assertIn("skill_md_over_500_lines", codes)

    def test_token_budget_warning(self):
        d = make_skill(self.root, fm=FM.format(name="lonewolf-testskill") + "字" * 6000)
        res = M.inventory_skill(d, token_budget=100)
        self.assertIn("skill_md_token_budget", [i["code"] for i in res["compliance"]["issues"]])

    def test_banner_missing_warning(self):
        fm = FM.format(name="lonewolf-testskill").replace("## 调用播报", "## 别的节")
        d = make_skill(self.root, fm=fm)
        codes, _ = self.codes(d)
        self.assertIn("invocation_banner_missing", codes)

    def test_version_unregistered_warning(self):
        fm = FM.format(name="lonewolf-testskill").replace('  version: "1.0.0"\n', "")
        d = make_skill(self.root, fm=fm)
        codes, res = self.codes(d)
        self.assertIn("version_unregistered", codes)
        self.assertTrue(res["compliance"]["ok"])  # warning 不阻断

    def test_version_present_no_warning(self):
        d = make_skill(self.root)
        codes, _ = self.codes(d)
        self.assertNotIn("version_unregistered", codes)

    def test_non_lonewolf_author_no_version_warning(self):
        fm = '---\nname: lonewolf-testskill\ndescription: 测试。\nmetadata:\n  author: 别人\n---\n\n# 标题\n'
        d = make_skill(self.root, fm=fm)
        codes, _ = self.codes(d)
        self.assertNotIn("version_unregistered", codes)

    def test_bom_frontmatter_ok(self):
        d = make_skill(self.root, fm="\ufeff" + FM.format(name="lonewolf-testskill"))
        codes, _ = self.codes(d)
        self.assertEqual(codes, [])


class TestUrlHeuristic(InventoryBase):
    def _codes_with_url(self, url):
        d = make_skill(self.root, body=f"示例见 {url} 。")
        codes, _ = self.codes(d)
        return codes

    def test_example_tld_no_warning(self):
        self.assertNotIn("source_record_in_skill", self._codes_with_url("https://app.example/manifest.webmanifest"))

    def test_example_com_no_warning(self):
        self.assertNotIn("source_record_in_skill", self._codes_with_url("https://api.example.com/x"))

    def test_localhost_no_warning(self):
        self.assertNotIn("source_record_in_skill", self._codes_with_url("http://localhost:8080/api"))

    def test_private_ip_no_warning(self):
        self.assertNotIn("source_record_in_skill", self._codes_with_url("http://192.168.1.100:8080/api/status"))

    def test_ellipsis_placeholder_no_warning(self):
        self.assertNotIn("source_record_in_skill", self._codes_with_url("https://…"))

    def test_single_label_host_no_warning(self):
        self.assertNotIn("source_record_in_skill", self._codes_with_url("https://partner"))

    def test_real_url_warns(self):
        self.assertIn("source_record_in_skill", self._codes_with_url("https://github.com/some/repo"))

    def test_is_example_url_unit(self):
        for u in ("https://app.example", "https://a.example.com", "http://localhost", "http://127.0.0.1",
                  "https://…", "https://<主机>", "https://iframe域", "https://partner", "http://10.0.0.1"):
            self.assertTrue(M.is_example_url(u), u)
        for u in ("https://github.com/a/b", "https://developer.mozilla.org/en-US/docs/Web", "https://web.dev/baseline"):
            self.assertFalse(M.is_example_url(u), u)


class TestRefsAndStructure(InventoryBase):
    def test_lineage_in_produced_skill_error(self):
        d = make_skill(self.root)
        (d / "lineage").mkdir()
        codes, _ = self.codes(d)
        self.assertIn("source_record_in_skill", codes)

    def test_cross_skill_ref_error(self):
        d = make_skill(self.root, body="参考 lonewolf-other-skill 的做法。")
        codes, _ = self.codes(d)
        self.assertIn("cross_skill_ref", codes)

    def test_dangling_ref_error(self):
        d = make_skill(self.root, body="见 references/missing.md 。")
        codes, _ = self.codes(d)
        self.assertIn("dangling_ref", codes)

    def test_outside_ref_error(self):
        d = make_skill(self.root, body="路径 C:\\Users\\x\\file.txt 。")
        codes, _ = self.codes(d)
        self.assertIn("outside_ref", codes)

    def test_expect_skill_missing_exit1(self):
        empty = self.root / "empty"
        empty.mkdir()
        rc, _ = run_main([str(empty), "--expect-skill"])
        self.assertEqual(rc, 1)

    def test_out_inside_skill_exit2(self):
        d = make_skill(self.root)
        rc, _ = run_main([str(d), "--expect-skill", "--out", str(d / "result.json")])
        self.assertEqual(rc, 2)

    def test_negative_budget_exit2(self):
        d = make_skill(self.root)
        rc, _ = run_main([str(d), "--token-budget", "-1"])
        self.assertEqual(rc, 2)

    def test_quiet_summary_includes_warning_count(self):
        fm = FM.format(name="lonewolf-testskill").replace('  version: "1.0.0"\n', "")
        d = make_skill(self.root, fm=fm)
        rc, out = run_main([str(d), "--expect-skill", "--quiet"])
        self.assertEqual(rc, 0)
        self.assertIn("warning 1", out)
        self.assertIn("error 级发现 0", out)

    def test_drift_added_removed_changed(self):
        old = {"skills": [{"name": "a", "files": [{"path": "SKILL.md", "sha256": "1"}], "compliance": {"ok": True}}]}
        new = {"skills": [{"name": "a", "files": [{"path": "SKILL.md", "sha256": "2"}, {"path": "n.md", "sha256": "3"}], "compliance": {"ok": True}}]}
        drift = M.compute_drift(old, new)
        self.assertIn("a/n.md", drift["added"])
        self.assertIn("a/SKILL.md", drift["changed"])


if __name__ == "__main__":
    unittest.main()
