#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""prompt_lint 回归（纯标准库 unittest）：
    python3 -m unittest discover -s tests -v
"""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import prompt_lint  # noqa: E402

GOOD = """总时长：15s ｜ 画幅：9:16
主体：三十岁男性，短发，左眉有疤，深灰工装外套
动作：推门进来，抬手挡光
环境：旧照相馆，午后，木质柜台、玻璃柜、挂历
光线与质感：左侧窗光，硬光，暖偏黄，可见灰尘颗粒
镜头与画幅：中景，35mm 感，9:16
排除项：文字、商标、多余人物
0.0–4.0s  中景 固定 推门
4.0–9.5s  近景 缓推 停住
9.5–15.0s 全景 横移 转身
"""


def run(text: str) -> dict:
    with tempfile.TemporaryDirectory() as td:
        p = Path(td) / "draft.md"
        p.write_text(text, encoding="utf-8")
        return prompt_lint.lint(p)


class TestPromptLint(unittest.TestCase):
    def test_good_draft_passes(self):
        r = run(GOOD)
        self.assertEqual(r["verdict"], "pass")
        self.assertEqual(r["error"], 0)

    def test_missing_block_is_error(self):
        text = GOOD.replace("排除项：文字、商标、多余人物\n", "")
        r = run(text)
        self.assertEqual(r["verdict"], "fail")
        self.assertTrue(any(i["code"] == "block_missing" for i in r["issues"]))

    def test_total_mismatch(self):
        text = GOOD.replace("总时长：15s", "总时长：12s")
        r = run(text)
        self.assertTrue(any(i["code"] == "total_mismatch" for i in r["issues"]))

    def test_shot_gap(self):
        text = GOOD.replace("4.0–9.5s", "5.0–9.5s")
        r = run(text)
        self.assertTrue(any(i["code"] == "shot_gap" for i in r["issues"]))

    def test_shot_not_from_zero(self):
        text = GOOD.replace("0.0–4.0s", "0.5–4.0s")
        r = run(text)
        self.assertTrue(any(i["code"] == "shot_not_from_zero" for i in r["issues"]))

    def test_banned_word_warns(self):
        text = GOOD + "\n补充：masterpiece, 8K, best quality\n"
        r = run(text)
        self.assertEqual(r["error"], 0)
        self.assertEqual(r["verdict"], "pass_with_warning")
        self.assertTrue(any(i["code"] == "banned_word" for i in r["issues"]))

    def test_double_negative_warns(self):
        text = GOOD + "\n备注：不要没有人的街\n"
        r = run(text)
        self.assertTrue(any(i["code"] == "double_negative" for i in r["issues"]))

    def test_anchor_missing_field(self):
        text = GOOD + "\n锚点：主体、风格、场景、构图、动作\n"
        r = run(text)
        self.assertTrue(any(i["code"] == "anchor_field_missing" for i in r["issues"]))

    def test_cli_exit_codes(self):
        with tempfile.TemporaryDirectory() as td:
            good = Path(td) / "g.md"
            good.write_text(GOOD, encoding="utf-8")
            self.assertEqual(prompt_lint.main([str(good)]), 0)
            bad = Path(td) / "b.md"
            bad.write_text(GOOD.replace("总时长：15s", "总时长：9s"), encoding="utf-8")
            self.assertEqual(prompt_lint.main([str(bad)]), 1)
            self.assertEqual(prompt_lint.main([str(Path(td) / "nope.md")]), 2)


if __name__ == "__main__":
    unittest.main()
