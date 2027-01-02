#!/usr/bin/env python3
"""web-frontend scripts 冒烟测试（纯标准库）。"""
import json
import os
import subprocess
import sys
import tempfile
import unittest


PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(PKG, "scripts")


def run(args, timeout=30):
    merged = dict(os.environ)
    merged["PYTHONUTF8"] = "1"
    merged["PYTHONIOENCODING"] = "utf-8"
    return subprocess.run(
        [sys.executable] + args, capture_output=True, text=True, timeout=timeout, env=merged
    )


BAD_HTML = """<!DOCTYPE html>
<html><head><style>.bad{color:#999999;background:#ffffff}</style></head>
<body><h1>t</h1><h3>skip</h3><img src="a.png">
<input type="text" name="email"><a href="#"></a>
<button tabindex="3">b</button><div id="dup">1</div><span id="dup">2</span>
<p class="bad">x</p></body></html>
"""


class WebFrontendScripts(unittest.TestCase):
    def test_a11y_lint_catches_planted_issues(self):
        with tempfile.TemporaryDirectory() as td:
            p = os.path.join(td, "probe.html")
            with open(p, "w", encoding="utf-8") as f:
                f.write(BAD_HTML)
            r = run([os.path.join(SCRIPTS, "a11y_lint.py"), p])
            self.assertEqual(r.returncode, 1, r.stderr)
            for kw in ("缺 lang", "标题层级跳跃", "图片缺 alt", "缺 label", "无可访问名", "id 重复", "对比度"):
                self.assertIn(kw, r.stdout)

    def test_a11y_lint_json_shape(self):
        with tempfile.TemporaryDirectory() as td:
            p = os.path.join(td, "probe.html")
            with open(p, "w", encoding="utf-8") as f:
                f.write(BAD_HTML)
            r = run([os.path.join(SCRIPTS, "a11y_lint.py"), p, "--json"])
            data = json.loads(r.stdout)
            self.assertIn("errors", data)
            self.assertIn("warnings", data)
            self.assertGreaterEqual(len(data["errors"]), 5)

    def test_a11y_lint_clean_file_passes(self):
        with tempfile.TemporaryDirectory() as td:
            p = os.path.join(td, "ok.html")
            with open(p, "w", encoding="utf-8") as f:
                f.write('<!DOCTYPE html>\n<html lang="zh-CN"><head><title>t</title></head>'
                        '<body><h1>a</h1><p>正文</p><img src="a.png" alt="描述"></body></html>')
            r = run([os.path.join(SCRIPTS, "a11y_lint.py"), p])
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_a11y_lint_pair_threshold(self):
        ok = run([os.path.join(SCRIPTS, "a11y_lint.py"), "--pair", "#000000,#ffffff"])
        self.assertEqual(ok.returncode, 0, ok.stdout)
        bad = run([os.path.join(SCRIPTS, "a11y_lint.py"), "--pair", "#999999,#ffffff"])
        self.assertEqual(bad.returncode, 1)

    def test_a11y_lint_missing_file(self):
        r = run([os.path.join(SCRIPTS, "a11y_lint.py"), "no_such_file_xyz.html"])
        self.assertEqual(r.returncode, 2)

    def test_design_tokens_json(self):
        r = run([os.path.join(SCRIPTS, "design_tokens.py"), "--brand", "#2563eb", "--json"])
        self.assertEqual(r.returncode, 0, r.stderr)
        data = json.loads(r.stdout)
        scale = data["colors"]
        self.assertEqual(len(scale), 10)
        self.assertIn("--brand-500", scale)
        self.assertTrue(scale["--brand-600"]["use_as_text_on_white"])
        self.assertLess(scale["--brand-50"]["contrast_on_white"], 1.5)
        self.assertGreater(len(data["type"]), 3)
        self.assertIn("--text-base", data["type"])
        self.assertIn("--space-4", data["space"])

    def test_design_tokens_out_file(self):
        with tempfile.TemporaryDirectory() as td:
            out = os.path.join(td, "tokens.css")
            r = run([os.path.join(SCRIPTS, "design_tokens.py"), "--out", out])
            self.assertEqual(r.returncode, 0, r.stderr)
            with open(out, encoding="utf-8") as f:
                css = f.read()
            self.assertIn(":root", css)
            self.assertIn("--brand-500", css)
            self.assertIn("--space-4", css)

    def test_design_tokens_bad_color(self):
        r = run([os.path.join(SCRIPTS, "design_tokens.py"), "--brand", "notacolor"])
        self.assertEqual(r.returncode, 2)


if __name__ == "__main__":
    unittest.main(verbosity=2)
