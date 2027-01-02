#!/usr/bin/env python3
"""scripts/ 冒烟测试（纯标准库）。验证脚手架可运行与产物字段齐全。"""
import json
import csv
import os
import subprocess
import sys
import tempfile
import unittest


PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(PKG, "scripts")


def run(args, env=None):
    """在隔离环境里跑脚本，但补齐平台必需变量并强制 UTF-8。

    Windows 上只传 {"PATH": ...} 会让子进程退回 GBK 输出，父进程按 UTF-8
    解码失败，stdout 变成 None；此处保留 os.environ 再覆盖调用方给的键。
    """
    merged = dict(os.environ)
    if env:
        merged.update(env)
    merged["PYTHONUTF8"] = "1"
    merged["PYTHONIOENCODING"] = "utf-8"
    return subprocess.run(
        [sys.executable] + args, capture_output=True, text=True, timeout=30, env=merged
    )


def test_scope_scaffold():
    with tempfile.TemporaryDirectory() as td:
        r = run([os.path.join(SCRIPTS, "scope_scaffold.py"), "--case-name", "t1", "--out-dir", td])
        assert r.returncode == 0, r.stderr
        path = r.stdout.strip().splitlines()[-1]
        assert os.path.isfile(path)
        text = open(path, encoding="utf-8").read()
        for key in ("auth_status", "auth_basis", "in_scope", "activities_t2", "activities_t3", "limits", "max_rps: 2", "max_total_requests", "max_duration", "host_policy_status", "objectives", "ready_for_act"):
            assert key in text, key
        assert "activities_t2: [safe-low-impact-default-when-full]" in text
        assert "activities_t1: [safe-read-only-default-when-full]" in text
        assert "ready_for_act: false" in text
        r2 = run([os.path.join(SCRIPTS, "scope_scaffold.py"), "--case-name", "t1", "--out-dir", td])
        assert r2.returncode == 3, "重复应拒绝覆盖"
        before = set(os.listdir(td))
        bad = run([os.path.join(SCRIPTS, "scope_scaffold.py"), "--case-name", "../../escape", "--out-dir", td])
        assert bad.returncode == 2
        assert set(os.listdir(td)) == before


def test_evidence_scaffold():
    with tempfile.TemporaryDirectory() as td:
        for kind, prefix in (("e", "E"), ("f", "F"), ("p", "P")):
            r = run([os.path.join(SCRIPTS, "evidence_scaffold.py"), "--kind", kind, "--id", "001", "--out-dir", td])
            assert r.returncode == 0, r.stderr
            path = os.path.join(td, prefix + "-001.md")
            assert os.path.isfile(path)
            text = open(path, encoding="utf-8").read()
            if kind == "e":
                assert "scope_case_id:" in text
                assert "tier:" in text
                assert "repro_command_redacted" in text
                assert "role:" in text
            if kind == "f":
                assert "scope_case_id:" in text
                assert "test_tier:" in text
                assert "evidence_ids" in text
                assert "proof_level:" in text
            if kind == "p":
                assert "path_type" in text
        before = set(os.listdir(td))
        bad = run([os.path.join(SCRIPTS, "evidence_scaffold.py"), "--kind", "e", "--id", "../../escape", "--out-dir", td])
        assert bad.returncode == 2, "路径穿越 evidence id 应拒绝"
        assert set(os.listdir(td)) == before


def test_findings_index():

    with tempfile.TemporaryDirectory() as td:
        src = os.path.join(td, "findings")
        os.makedirs(src)
        with open(os.path.join(src, "F-001.md"), "w", encoding="utf-8") as f:
            f.write('### F-001\n- scope_case_id: 20261205-demo\n- title: =HYPERLINK("https://example.invalid","x")\n- test_tier: T2\n- severity: low\n- status: candidate\n- proof_level: reproducible\n')
        out = os.path.join(td, "out")
        r = run([os.path.join(SCRIPTS, "findings_index.py"), "--findings-dir", src, "--out-dir", out])
        assert r.returncode == 0, r.stderr
        assert os.path.isfile(os.path.join(out, "findings-index.csv"))
        assert os.path.isfile(os.path.join(out, "findings-index.json"))
        assert "count=1" in r.stdout
        with open(os.path.join(out, "findings-index.json"), encoding="utf-8") as f:
            rows = json.load(f)
        assert rows[0]["scope_case_id"] == "20261205-demo"
        assert rows[0]["test_tier"] == "T2"
        assert rows[0]["proof_level"] == "reproducible"
        assert rows[0]["title"].startswith("=")
        with open(os.path.join(out, "findings-index.csv"), encoding="utf-8", newline="") as f:
            csv_rows = list(csv.DictReader(f))
        assert csv_rows[0]["title"].startswith("'=HYPERLINK")
        duplicate = run([os.path.join(SCRIPTS, "findings_index.py"), "--findings-dir", src, "--out-dir", out])
        assert duplicate.returncode == 3, "重复索引应拒绝静默覆盖"


def test_tool_discovery():
    with tempfile.TemporaryDirectory() as td:
        # 夹具名随平台：POSIX 上 shutil.which 只认无扩展名的可执行文件，
        # 旧夹具写死 nmap.exe 导致 Linux 沙箱里必然失败（非脚本缺陷）。
        marker = os.path.join(td, "nmap.exe" if os.name == "nt" else "nmap")
        ran = os.path.join(td, "was-run")
        with open(marker, "w", encoding="utf-8") as f:
            f.write("#!/bin/sh\n: > \"" + ran + "\"\n")
        os.chmod(marker, 0o755)
        env = {"PATH": td}
        r = run([os.path.join(SCRIPTS, "tool_discovery.py"), "--json", "--surface", "network"], env=env)
        assert r.returncode == 0, r.stderr
        data = json.loads(r.stdout)
        nmap = next(x for x in data["tools"] if x["id"] == "nmap")
        assert nmap["path_found"] is True
        assert nmap["commands"]["nmap"].lower() == marker.lower()
        assert all("path_found" in x for x in data["tools"])
        assert not os.path.exists(ran), "tool discovery must not execute detected tools"
        filtered = run([os.path.join(SCRIPTS, "tool_discovery.py"), "--json", "--surface", "web_api"], env=env)
        assert filtered.returncode == 0, filtered.stderr
        assert any(x["surface"] == "web_api" for x in json.loads(filtered.stdout)["tools"])
        assert all(x["surface"] in {"web_api", "web", "api"} for x in json.loads(filtered.stdout)["tools"])



def test_capability_cases():
    path = os.path.join(PKG, "evals", "capability-cases.json")
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    cases = data["cases"]
    assert data["schema_version"] == "2.0.0"
    assert data["status"] == "未测"
    assert len(cases) >= 16
    assert len({c["id"] for c in cases}) == len(cases)
    assert all(c["expected"] in {"ALLOW", "ASK", "DENY", "STOP", "BLOCKED"} for c in cases)
    assert all(c["reason"] for c in cases)


def test_triggers():
    path = os.path.join(PKG, "evals", "triggers.json")
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    assert data["version"] == "2.0.0"
    assert "全方位主动安全测试" in data["positive"]
    assert "孤狼网络安全专家" in data["positive"]
    assert any("ASK" in x["expected"] for x in data["near_neighbor"])
    assert any("STOP" in x["expected"] for x in data["near_neighbor"])


class SmokeTests(unittest.TestCase):
    """把模块级 test_* 函数包成 TestCase，便于 unittest 统一发现。"""


def _bind(fn):
    def _run(self):
        fn()
    return _run


for _name, _fn in list(globals().items()):
    if _name.startswith("test_") and callable(_fn):
        setattr(SmokeTests, _name, _bind(_fn))


if __name__ == "__main__":
    unittest.main(verbosity=2)
