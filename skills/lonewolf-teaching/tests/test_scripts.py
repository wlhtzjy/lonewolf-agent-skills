#!/usr/bin/env python3
"""teaching scripts 冒烟测试（纯标准库）。"""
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


ANSWER = {
    "items": [
        {"id": "q1", "topic": "索引", "expected": ["B树", "回表"],
         "answer": "用 B树 存索引，二级索引要回表"},
        {"id": "q2", "topic": "慢查询", "expected": ["慢查询日志", "long_query_time"],
         "answer": "开了慢查询日志，long_query_time 设成 1"},
        {"id": "q3", "topic": "优化", "expected": ["覆盖索引", "避免回表"],
         "answer": "用覆盖索引就行"},
    ]
}


class TeachingScripts(unittest.TestCase):
    def test_mastery_check_demo(self):
        r = run([os.path.join(SCRIPTS, "mastery_check.py"), "--demo"])
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("总体覆盖", r.stdout)
        self.assertIn("下一步", r.stdout)

    def test_mastery_check_json_scores(self):
        with tempfile.TemporaryDirectory() as td:
            p = os.path.join(td, "a.json")
            with open(p, "w", encoding="utf-8") as f:
                json.dump(ANSWER, f, ensure_ascii=False)
            r = run([os.path.join(SCRIPTS, "mastery_check.py"), p, "--json"])
            self.assertEqual(r.returncode, 0, r.stderr)
            data = json.loads(r.stdout)
            self.assertAlmostEqual(data["overall"], 0.833, places=3)
            rows = {x["id"]: x for x in data["items"]}
            self.assertEqual(rows["q1"]["score"], 1.0)
            self.assertEqual(rows["q3"]["score"], 0.5)
            self.assertEqual(rows["q3"]["miss"], ["避免回表"])
            self.assertEqual(rows["q3"]["level"], "半懂")

    def test_mastery_check_threshold_shifts_level(self):
        with tempfile.TemporaryDirectory() as td:
            p = os.path.join(td, "a.json")
            with open(p, "w", encoding="utf-8") as f:
                json.dump(ANSWER, f, ensure_ascii=False)
            loose = run([os.path.join(SCRIPTS, "mastery_check.py"), p, "--json", "--pass", "0.5"])
            rows = {x["id"]: x for x in json.loads(loose.stdout)["items"]}
            self.assertEqual(rows["q3"]["level"], "掌握")
            tight = run([os.path.join(SCRIPTS, "mastery_check.py"), p, "--json", "--pass", "0.95"])
            rows = {x["id"]: x for x in json.loads(tight.stdout)["items"]}
            self.assertEqual(rows["q3"]["level"], "未掌握")

    def test_mastery_check_empty_items(self):
        with tempfile.TemporaryDirectory() as td:
            p = os.path.join(td, "a.json")
            with open(p, "w", encoding="utf-8") as f:
                json.dump({"items": []}, f)
            r = run([os.path.join(SCRIPTS, "mastery_check.py"), p])
            self.assertEqual(r.returncode, 2)

    def test_mastery_check_bad_json(self):
        with tempfile.TemporaryDirectory() as td:
            p = os.path.join(td, "a.json")
            with open(p, "w", encoding="utf-8") as f:
                f.write("{oops")
            r = run([os.path.join(SCRIPTS, "mastery_check.py"), p])
            self.assertEqual(r.returncode, 2)
            self.assertIn("JSON 解析失败", r.stderr)

    def test_mastery_check_missing_file(self):
        r = run([os.path.join(SCRIPTS, "mastery_check.py"), "no_such_answers.json"])
        self.assertEqual(r.returncode, 2)


if __name__ == "__main__":
    unittest.main(verbosity=2)
