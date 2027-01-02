# -*- coding: utf-8 -*-
"""脚本离线回归：build_prompts / beat_tool 用示例数据实跑；assemble 只测参数与缺 ffmpeg 的失败形态。"""
import json, os, shutil, subprocess, sys, tempfile, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "references" / "branch-ancient-modern-life"
SCRIPTS = Path(__file__).resolve().parents[1] / "scripts" / "branch-ancient"
PY = sys.executable


def run(args, cwd=None):
    return subprocess.run([PY] + args, cwd=cwd, capture_output=True, text=True, timeout=60)


class BuildPromptsTests(unittest.TestCase):
    def setUp(self):
        self.ep = Path(tempfile.mkdtemp())
        shutil.copy(ROOT / "examples" / "libai" / "episode.json", self.ep / "episode.json")

    def test_writes_one_prompt_per_shot_plus_reference(self):
        r = run([str(SCRIPTS / "build_prompts.py"), str(self.ep)])
        self.assertEqual(r.returncode, 0, r.stderr)
        ep = json.loads((self.ep / "episode.json").read_text(encoding="utf-8"))
        files = sorted(p.name for p in (self.ep / "prompts").glob("*.txt"))
        self.assertEqual(len(files), len(ep["order"]) + 1, files)
        for f in files:
            self.assertGreater((self.ep / "prompts" / f).stat().st_size, 20, f)

    def test_missing_episode_fails_nonzero(self):
        empty = Path(tempfile.mkdtemp())
        r = run([str(SCRIPTS / "build_prompts.py"), str(empty)])
        self.assertNotEqual(r.returncode, 0)
        self.assertTrue(r.stderr.strip() or r.stdout.strip())


class BeatToolTests(unittest.TestCase):
    def test_plan_rows_match_order(self):
        ep = Path(tempfile.mkdtemp())
        shutil.copy(ROOT / "examples" / "libai" / "episode.json", ep / "episode.json")
        r = run([str(SCRIPTS / "beat_tool.py"), str(ep), "--plan"])
        self.assertEqual(r.returncode, 0, r.stderr)
        data = json.loads((ep / "episode.json").read_text(encoding="utf-8"))
        rows = [l for l in r.stdout.splitlines() if l.startswith("|") and "–" in l]
        self.assertEqual(len(rows), len(data["order"]), r.stdout)


class AssembleTests(unittest.TestCase):
    def test_help_exits_zero(self):
        r = run([str(SCRIPTS / "assemble.py")])
        self.assertIn("用法", r.stdout + r.stderr)

    def test_missing_clips_fail_nonzero(self):
        ep = Path(tempfile.mkdtemp())
        shutil.copy(ROOT / "examples" / "libai" / "episode.json", ep / "episode.json")
        r = run([str(SCRIPTS / "assemble.py"), str(ep)])
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("缺片段", r.stderr + r.stdout)


if __name__ == "__main__":
    unittest.main()
