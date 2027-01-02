# -*- coding: utf-8 -*-
"""算力管家三脚本回归测试（纯标准库，subprocess 隔离运行）。"""
import hashlib
import importlib.util
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent.parent / "scripts"
PY = sys.executable


def run(script, *args, cwd=None):
    return subprocess.run([PY, str(SCRIPTS / script), *args],
                          capture_output=True, text=True, encoding="utf-8", cwd=cwd)


def load_compact_module():
    spec = importlib.util.spec_from_file_location("compact_session_for_test", SCRIPTS / "compact_session.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def big_session(n_tools=8, size=2048):
    msgs = [{"i": 0, "role": "user", "kind": "text", "text": "请处理这批数据"}]
    for k in range(n_tools):
        msgs.append({"i": k + 1, "role": "tool", "kind": "tool",
                     "call": "read_file chunk_%d" % k,
                     "text": json.dumps({"chunk": k, "value": "x" * size}, ensure_ascii=False, separators=(",", ":"))})
    msgs.append({"i": n_tools + 1, "role": "assistant", "kind": "text", "text": "处理完成"})
    return {"session_id": "t", "messages": msgs}


class CompactTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.src = self.root / "session.json"
        self.ledger = self.root / "ledger"
        self.out = self.root / "out.json"

    def tearDown(self):
        self.tmp.cleanup()

    def write_src(self, data):
        self.src.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")

    def test_help_exit0(self):
        r = run("compact_session.py", "--help")
        self.assertEqual(r.returncode, 0)

    def test_no_args_exit2(self):
        r = run("compact_session.py")
        self.assertEqual(r.returncode, 2)

    def test_compress_large_tool_output(self):
        self.write_src(big_session())
        r = run("compact_session.py", str(self.src), str(self.ledger), str(self.out))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        art = json.loads(self.out.read_text(encoding="utf-8"))
        self.assertGreaterEqual(art["reduction_pct"], 25)
        self.assertTrue(any(m.get("ref") for m in art["messages"]))

    def test_determinism_same_bytes(self):
        self.write_src(big_session())
        out2 = self.root / "out2.json"
        r1 = run("compact_session.py", str(self.src), str(self.ledger), str(self.out))
        r2 = run("compact_session.py", str(self.src), str(self.ledger), str(out2))
        self.assertEqual(r1.returncode, 0)
        self.assertEqual(r2.returncode, 0)
        self.assertEqual(self.out.read_bytes(), out2.read_bytes())

    def test_chinese_error_retained(self):
        data = big_session()
        data["messages"].insert(2, {"i": 99, "role": "tool", "kind": "tool",
                                    "text": "调用失败：连接超时，请检查网络"})
        self.write_src(data)
        r = run("compact_session.py", str(self.src), str(self.ledger), str(self.out))
        self.assertEqual(r.returncode, 0, r.stdout)
        art = json.loads(self.out.read_text(encoding="utf-8"))
        kept_texts = [m.get("text", "") for m in art["messages"]]
        self.assertIn("调用失败：连接超时，请检查网络", kept_texts)

    def test_english_error_retained(self):
        data = big_session()
        data["messages"].insert(2, {"i": 98, "role": "tool", "kind": "tool",
                                    "text": "Exception: connection refused"})
        self.write_src(data)
        r = run("compact_session.py", str(self.src), str(self.ledger), str(self.out))
        self.assertEqual(r.returncode, 0)
        art = json.loads(self.out.read_text(encoding="utf-8"))
        self.assertIn("Exception: connection refused", [m.get("text", "") for m in art["messages"]])

    def test_is_error_flag_retained(self):
        data = big_session()
        data["messages"].insert(2, {"i": 97, "role": "tool", "kind": "tool",
                                    "is_error": True, "text": "plain output without keywords"})
        self.write_src(data)
        r = run("compact_session.py", str(self.src), str(self.ledger), str(self.out))
        self.assertEqual(r.returncode, 0)
        art = json.loads(self.out.read_text(encoding="utf-8"))
        self.assertIn("plain output without keywords", [m.get("text", "") for m in art["messages"]])

    def test_user_text_retained(self):
        self.write_src(big_session())
        r = run("compact_session.py", str(self.src), str(self.ledger), str(self.out))
        self.assertEqual(r.returncode, 0)
        art = json.loads(self.out.read_text(encoding="utf-8"))
        self.assertIn("请处理这批数据", [m.get("text", "") for m in art["messages"]])

    def test_low_reduction_exit3(self):
        msgs = [{"i": 0, "role": "user", "kind": "text", "text": "hi"}]
        for k in range(8):
            msgs.append({"i": k + 1, "role": "tool", "kind": "tool", "text": "ok"})
        msgs.append({"i": 9, "role": "assistant", "kind": "text", "text": "done"})
        self.write_src({"messages": msgs})
        r = run("compact_session.py", str(self.src), str(self.ledger), str(self.out))
        self.assertEqual(r.returncode, 3)
        self.assertFalse(self.out.exists())

    def test_empty_payload_exit3(self):
        self.write_src({"messages": [{"i": 0, "role": "user", "kind": "text", "text": ""}]})
        r = run("compact_session.py", str(self.src), str(self.ledger), str(self.out))
        self.assertEqual(r.returncode, 3)
        self.assertIn("空载荷", r.stdout)
        self.assertFalse(self.out.exists())

    def test_verify_ok_exit0(self):
        self.write_src(big_session())
        run("compact_session.py", str(self.src), str(self.ledger), str(self.out))
        art = json.loads(self.out.read_text(encoding="utf-8"))
        self.assertTrue(all(re.fullmatch(r"[0-9a-f]{64}", h) for h in art["restore"]["refs"]))
        r = run("compact_session.py", "--verify", str(self.out))
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("通过", r.stdout)

    def test_verify_legacy_16_hex_ref_accepted(self):
        self.write_src(big_session())
        run("compact_session.py", str(self.src), str(self.ledger), str(self.out))
        art = json.loads(self.out.read_text(encoding="utf-8"))
        refs = art["restore"]["refs"]
        full_ref = next(iter(refs))
        legacy_ref = full_ref[:16]
        (self.ledger / f"{full_ref}.txt").rename(self.ledger / f"{legacy_ref}.txt")
        refs[legacy_ref] = refs.pop(full_ref)
        for message in art["messages"]:
            if message.get("ref") == full_ref:
                message["ref"] = legacy_ref
        self.out.write_text(json.dumps(art, ensure_ascii=False), encoding="utf-8")
        r = run("compact_session.py", "--verify", str(self.out))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("通过", r.stdout)

    def test_verify_missing_ledger_exit5(self):
        self.write_src(big_session())
        run("compact_session.py", str(self.src), str(self.ledger), str(self.out))
        for f in self.ledger.glob("*.txt"):
            f.unlink()
        r = run("compact_session.py", "--verify", str(self.out))
        self.assertEqual(r.returncode, 5)

    def test_verify_legacy_16_hex_ref_exit0(self):
        self.write_src(big_session())
        r = run("compact_session.py", str(self.src), str(self.ledger), str(self.out))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        art = json.loads(self.out.read_text(encoding="utf-8"))
        refs = art["restore"]["refs"]
        full_ref = next(iter(refs))
        legacy_ref = full_ref[:16]
        self.assertNotIn(legacy_ref, refs)
        (self.ledger / f"{full_ref}.txt").rename(self.ledger / f"{legacy_ref}.txt")
        refs[legacy_ref] = refs.pop(full_ref)
        for message in art["messages"]:
            if message.get("ref") == full_ref:
                message["ref"] = legacy_ref
        self.out.write_text(json.dumps(art, ensure_ascii=False), encoding="utf-8")
        r = run("compact_session.py", "--verify", str(self.out))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("通过", r.stdout)

    def test_verify_invalid_utf8_artifact_exit5(self):
        self.out.write_bytes(bytes([255, 254]))
        r = run("compact_session.py", "--verify", str(self.out))
        self.assertEqual(r.returncode, 5)
        self.assertIn("压缩件缺失、不可读或格式无效", r.stdout)
        self.assertNotIn("Traceback", r.stderr)
        self.assertNotIn("fail-open", r.stdout)

    def test_verify_invalid_utf8_ref_exit5(self):
        self.write_src(big_session())
        r = run("compact_session.py", str(self.src), str(self.ledger), str(self.out))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        art = json.loads(self.out.read_text(encoding="utf-8"))
        refs = art["restore"]["refs"]
        old_ref = next(iter(refs))
        invalid = bytes([255, 254])
        ref = hashlib.sha256(invalid).hexdigest()[:16]
        refs.pop(old_ref)
        refs[ref] = len(invalid)
        for message in art["messages"]:
            if message.get("ref") == old_ref:
                message["ref"] = ref
        self.out.write_text(json.dumps(art, ensure_ascii=False), encoding="utf-8")
        (self.ledger / f"{ref}.txt").write_bytes(invalid)
        r = run("compact_session.py", "--verify", str(self.out))
        self.assertEqual(r.returncode, 5)
        self.assertIn("恢复文件缺失或不可读", r.stdout)
        self.assertNotIn("Traceback", r.stderr)

    def test_verify_manifest_mismatch_nonnegative(self):
        self.write_src(big_session())
        run("compact_session.py", str(self.src), str(self.ledger), str(self.out))
        art = json.loads(self.out.read_text(encoding="utf-8"))
        art["restore"]["refs"]["deadbeefdeadbeef"] = 10
        self.out.write_text(json.dumps(art, ensure_ascii=False), encoding="utf-8")
        r = run("compact_session.py", "--verify", str(self.out))
        self.assertEqual(r.returncode, 5)
        self.assertIn("清单不一致", r.stdout)
        # 通过数不为负：格式 X/Y，X>=0
        import re
        m = re.search(r"取回冒烟: (\d+)/(\d+) 通过", r.stdout)
        self.assertIsNotNone(m)
        self.assertGreaterEqual(int(m.group(1)), 0)

    def test_relative_ledger_root(self):
        self.write_src(big_session())
        r = run("compact_session.py", "session.json", "ledger", "out.json", cwd=str(self.root))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        art = json.loads(self.out.read_text(encoding="utf-8"))
        self.assertEqual(art["restore"]["ledger_root"], "ledger")
        v = run("compact_session.py", "--verify", "out.json", cwd=str(self.root))
        self.assertEqual(v.returncode, 0, v.stdout)

    def test_ledger_root_override(self):
        self.write_src(big_session())
        run("compact_session.py", str(self.src), str(self.ledger), str(self.out))
        moved = self.root / "moved"
        self.ledger.rename(moved)
        r = run("compact_session.py", "--verify", str(self.out), "--ledger-root", str(moved))
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_existing_output_rejected_without_overwrite(self):
        self.write_src(big_session())
        existing = b"keep this existing output"
        self.out.write_bytes(existing)
        r = run("compact_session.py", str(self.src), str(self.ledger), str(self.out))
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertEqual(self.out.read_bytes(), existing)
        self.assertFalse(self.ledger.exists())

    def test_same_path_rejected_without_overwrite(self):
        self.write_src(big_session())
        original = self.src.read_bytes()
        r = run("compact_session.py", str(self.src), str(self.ledger), str(self.src))
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertEqual(self.src.read_bytes(), original)
        self.assertFalse(self.ledger.exists())

    def test_verify_rejects_path_traversal_before_read(self):
        outside = self.root / "outside.txt"
        outside.write_text("synthetic outside file", encoding="utf-8")
        artifact = self.root / "forged.json"
        artifact.write_text(json.dumps({
            "restore": {"ledger_root": str(self.ledger), "refs": {"../outside": 22}},
            "messages": [{"ref": "../outside"}],
        }), encoding="utf-8")
        r = run("compact_session.py", "--verify", str(artifact))
        self.assertEqual(r.returncode, 5)
        self.assertIn("非法 ref", r.stdout)
        self.assertNotIn("哈希不符", r.stdout)

    def test_hardlink_output_rejected_without_overwrite(self):
        self.write_src(big_session())
        alias = self.root / "hardlink.json"
        try:
            os.link(self.src, alias)
        except (OSError, NotImplementedError):
            self.skipTest("hard links unavailable")
        original = self.src.read_bytes()
        r = run("compact_session.py", str(self.src), str(self.ledger), str(alias))
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertEqual(self.src.read_bytes(), original)
        self.assertFalse(self.ledger.exists())

    def test_verify_rejects_symlink_ref(self):
        outside = self.root / "outside.txt"
        outside.write_text("synthetic outside file", encoding="utf-8")
        self.ledger.mkdir()
        ref = "0123456789abcdef"
        try:
            (self.ledger / (ref + ".txt")).symlink_to(outside)
        except (OSError, NotImplementedError) as exc:
            self.skipTest(f"平台不支持创建符号链接：{exc}")
        artifact = self.root / "forged-symlink.json"
        artifact.write_text(json.dumps({
            "restore": {"ledger_root": str(self.ledger), "refs": {ref: 22}},
            "messages": [{"ref": ref}],
        }), encoding="utf-8")
        r = run("compact_session.py", "--verify", str(artifact))
        self.assertEqual(r.returncode, 5)
        self.assertIn("非法 ref", r.stdout)
        self.assertNotIn("哈希不符", r.stdout)

    def test_network_diagnostic_signature_retained(self):
        diagnostic = "gateway transport\nECONNRESET socket hang up\nTraceback (most recent call last):\n  frame 1"
        data = big_session()
        data["messages"].insert(2, {"i": 96, "role": "tool", "kind": "tool", "text": diagnostic})
        self.write_src(data)
        r = run("compact_session.py", str(self.src), str(self.ledger), str(self.out))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        art = json.loads(self.out.read_text(encoding="utf-8"))
        self.assertIn(diagnostic, [m.get("text", "") for m in art["messages"]])

    def test_connection_reset_short_error_preserved(self):
        diagnostic = "upstream connection reset after 30s"
        data = big_session()
        data["messages"].insert(2, {"i": 95, "role": "tool", "kind": "tool", "text": diagnostic})
        self.write_src(data)
        r = run("compact_session.py", str(self.src), str(self.ledger), str(self.out))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        art = json.loads(self.out.read_text(encoding="utf-8"))
        self.assertIn(diagnostic, [m.get("text", "") for m in art["messages"]])

    def test_long_single_line_diagnostic_retained_without_truncation(self):
        diagnostic = "ECONNRESET " + "upstream connection reset " * 20
        data = big_session()
        data["messages"].insert(2, {"i": 94, "role": "tool", "kind": "tool", "text": diagnostic})
        self.write_src(data)
        r = run("compact_session.py", str(self.src), str(self.ledger), str(self.out))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        art = json.loads(self.out.read_text(encoding="utf-8"))
        self.assertIn(diagnostic, [m.get("text", "") for m in art["messages"]])

    def test_structured_error_flag_preserves_unrecognized_text(self):
        diagnostic = "vendor-state QX-57 phase=3"
        data = big_session()
        data["messages"].insert(2, {"i": 93, "role": "tool", "kind": "tool", "is_error": True, "text": diagnostic})
        self.write_src(data)
        r = run("compact_session.py", str(self.src), str(self.ledger), str(self.out))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        art = json.loads(self.out.read_text(encoding="utf-8"))
        self.assertIn(diagnostic, [m.get("text", "") for m in art["messages"]])

    def test_long_call_preview_marks_truncation(self):
        data = big_session()
        message = data["messages"][2]
        message["call"] = "x" * 240
        self.write_src(data)
        r = run("compact_session.py", str(self.src), str(self.ledger), str(self.out))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        art = json.loads(self.out.read_text(encoding="utf-8"))
        compacted = next(m for m in art["messages"] if m.get("i") == message["i"])
        self.assertTrue(compacted["call_truncated"])
        self.assertEqual(compacted["call_chars"], 240)
        self.assertEqual(len(compacted["call"]), 200)
        self.assertTrue(compacted["call"].endswith("..."))

    def test_short_unmarked_tool_output_stays_visible(self):
        payload = "peer=az-2; state=retrying; delay_ms=300; code=E21"
        data = big_session()
        data["messages"].insert(2, {"i": 92, "role": "tool", "kind": "tool", "call": "poll_status", "text": payload})
        self.write_src(data)
        r = run("compact_session.py", str(self.src), str(self.ledger), str(self.out))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        art = json.loads(self.out.read_text(encoding="utf-8"))
        visible = next(m for m in art["messages"] if m.get("i") == 92)
        self.assertEqual(visible.get("text"), payload)
        self.assertNotIn("ref", visible)

    def test_long_unstructured_tool_text_is_preserved_by_default(self):
        payload = "QX-77 diagnostic payload " + ("segment " * 100)
        data = big_session()
        data["messages"].insert(2, {"i": 93, "role": "tool", "kind": "tool", "text": payload})
        self.write_src(data)
        r = run("compact_session.py", str(self.src), str(self.ledger), str(self.out))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        art = json.loads(self.out.read_text(encoding="utf-8"))
        visible = next(m for m in art["messages"] if m.get("i") == 93)
        self.assertEqual(visible.get("text"), payload)
        self.assertNotIn("ref", visible)

    def test_allow_unstructured_is_explicit_opt_in(self):
        payload = "QX-77 diagnostic payload " + ("segment " * 100)
        data = big_session()
        data["messages"].insert(2, {"i": 94, "role": "tool", "kind": "tool", "text": payload})
        self.write_src(data)
        r = run("compact_session.py", str(self.src), str(self.ledger), str(self.out), "--allow-unstructured")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        art = json.loads(self.out.read_text(encoding="utf-8"))
        compacted = next(m for m in art["messages"] if m.get("i") == 94)
        self.assertNotIn("text", compacted)
        self.assertIn("ref", compacted)

    def test_no_compressible_refs_leaves_no_artifacts(self):
        msgs = [{"i": 0, "role": "user", "kind": "text", "text": "hi"}]
        for k in range(8):
            msgs.append({"i": k + 1, "role": "tool", "kind": "tool", "text": "ok"})
        msgs.append({"i": 9, "role": "assistant", "kind": "text", "text": "done"})
        self.write_src({"messages": msgs})
        r = run("compact_session.py", str(self.src), str(self.ledger), str(self.out))
        self.assertEqual(r.returncode, 3)
        self.assertIn("没有可恢复引用", r.stdout)
        self.assertFalse(self.out.exists())
        self.assertFalse(self.ledger.exists())

    def test_file_level_metric_is_reported_separately(self):
        data = big_session()
        data["custom_top_level"] = {"source": "kept"}
        data["messages"][0]["custom_user_meta"] = "kept"
        data["messages"][1]["custom_tool_meta"] = "kept"
        self.write_src(data)
        src_bytes = self.src.stat().st_size
        r = run("compact_session.py", str(self.src), str(self.ledger), str(self.out))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("payload", r.stdout)
        self.assertIn(f"文件 {src_bytes} -> {self.out.stat().st_size} B", r.stdout)
        out_bytes = self.out.stat().st_size
        expected_pct = round((src_bytes - out_bytes) * 100 / src_bytes, 2)
        self.assertIn(f"文件级缩减 {expected_pct:.2f}%", r.stdout)
        art = json.loads(self.out.read_text(encoding="utf-8"))
        src_messages = json.loads(self.src.read_text(encoding="utf-8"))["messages"]
        before_payload = json.dumps(src_messages, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
        after_payload = json.dumps(art["messages"], ensure_ascii=False, separators=(",", ":")).encode("utf-8")
        self.assertEqual(art["payload_scope"], "messages_array_json_bytes")
        self.assertTrue(art["session_id_present"])
        self.assertIn("source_metadata", art)
        self.assertEqual(art["source_metadata"], {"custom_top_level": {"source": "kept"}})
        self.assertEqual(art["messages"][0]["custom_user_meta"], "kept")
        self.assertEqual(art["messages"][1]["custom_tool_meta"], "kept")
        self.assertEqual(art["payload_before"], len(before_payload))
        self.assertEqual(art["payload_after"], len(after_payload))
        self.assertEqual(art["reduction_pct"], round((len(before_payload) - len(after_payload)) * 100 / len(before_payload), 2))
        self.assertEqual(art["file_bytes_before"], src_bytes)
        self.assertNotIn("file_bytes_after", art)
        self.assertNotIn("file_reduction_pct", art)

    def test_full_file_gate_rejects_when_payload_only_passes(self):
        data = big_session()
        baseline_out = self.root / "baseline-out.json"
        baseline_ledger = self.root / "baseline-ledger"
        self.write_src(data)
        baseline_run = run("compact_session.py", str(self.src), str(baseline_ledger), str(baseline_out))
        self.assertEqual(baseline_run.returncode, 0, baseline_run.stdout + baseline_run.stderr)
        artifact = json.loads(baseline_out.read_text(encoding="utf-8"))
        self.assertGreaterEqual(artifact["reduction_pct"], 25.0)

        data["session_id"] = "x" * 120000
        self.write_src(data)
        source_bytes = self.src.stat().st_size
        output = self.root / "metadata-heavy-out.json"
        ledger = self.root / "metadata-heavy-ledger"
        artifact["session_id"] = data["session_id"]
        artifact["file_bytes_before"] = source_bytes
        artifact["restore"]["ledger_root"] = str(ledger)
        candidate_bytes = len(json.dumps(artifact, ensure_ascii=False, separators=(",", ":")).encode("utf-8"))
        self.assertLess((source_bytes - candidate_bytes) / source_bytes, 0.25)

        r = run("compact_session.py", str(self.src), str(ledger), str(output))
        self.assertEqual(r.returncode, 3, r.stdout + r.stderr)
        self.assertFalse(output.exists())
        self.assertFalse(ledger.exists())

    def test_verify_rejects_invalid_messages_and_empty_refs(self):
        variants = [
            {"restore": {"ledger_root": str(self.ledger), "refs": {}}, "messages": None},
            {"restore": {"ledger_root": str(self.ledger), "refs": {}}, "messages": {}},
            {"restore": {"ledger_root": str(self.ledger), "refs": {}}, "messages": [{"ref": 7}]},
            {"restore": {"ledger_root": str(self.ledger), "refs": {}}, "messages": []},
            {"restore": {"ledger_root": str(self.ledger), "refs": {}}},
            {"restore": {"ledger_root": str(self.ledger), "refs": {}}, "messages": [{"i": 0, "role": "assistant", "kind": "text", "text": "done"}]},
        ]
        for index, artifact in enumerate(variants):
            path = self.root / ("invalid-messages-%d.json" % index)
            path.write_text(json.dumps(artifact), encoding="utf-8")
            result = run("compact_session.py", "--verify", str(path))
            self.assertEqual(result.returncode, 5, result.stdout + result.stderr)

    def test_verify_preserves_crlf_ledger_bytes(self):
        data = big_session(n_tools=8, size=2048)
        expected = '{\r\n  "data": "' + ("x" * 2048) + '"\r\n\r}'
        for message in data["messages"]:
            if message.get("kind") == "tool" and message.get("i", 0) <= 3:
                message["text"] = expected
        self.write_src(data)
        result = run("compact_session.py", str(self.src), str(self.ledger), str(self.out))
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        artifact = json.loads(self.out.read_text(encoding="utf-8"))
        ref = next(iter(artifact["restore"]["refs"]))
        self.assertEqual((self.ledger / (ref + ".txt")).read_bytes(), expected.encode("utf-8"))
        verified = run("compact_session.py", "--verify", str(self.out))
        self.assertEqual(verified.returncode, 0, verified.stdout + verified.stderr)
        second_out = self.root / "second.json"
        second = run("compact_session.py", str(self.src), str(self.ledger), str(second_out))
        self.assertEqual(second.returncode, 0, second.stdout + second.stderr)
        second_artifact = json.loads(second_out.read_text(encoding="utf-8"))
        second_ref = next(iter(second_artifact["restore"]["refs"]))
        self.assertEqual(second_ref, ref)
        self.assertEqual((self.ledger / (second_ref + ".txt")).read_bytes(), expected.encode("utf-8"))
        second_verified = run("compact_session.py", "--verify", str(second_out))
        self.assertEqual(second_verified.returncode, 0, second_verified.stdout + second_verified.stderr)

    def test_atomic_writer_does_not_replace_existing_file(self):
        target = self.root / "already-exists.txt"
        target.write_bytes(b"keep")
        writer = load_compact_module().write_atomic_text
        with self.assertRaises(FileExistsError):
            writer(str(target), "replace")
        self.assertEqual(target.read_bytes(), b"keep")
        self.assertEqual(list(self.root.glob(".lonewolf-*")), [])

    def test_fail_open_bad_json_exit1(self):
        self.src.write_text("{not json", encoding="utf-8")
        r = run("compact_session.py", str(self.src), str(self.ledger), str(self.out))
        self.assertEqual(r.returncode, 1)
        self.assertIn("fail-open", r.stdout)


class ExtractTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.env = Path(self.tmp.name) / "t.env"

    def tearDown(self):
        self.tmp.cleanup()

    def test_help_exit0(self):
        self.assertEqual(run("extract_keys.py", "--help").returncode, 0)

    def test_no_args_exit2(self):
        self.assertEqual(run("extract_keys.py").returncode, 2)

    def test_masks_secret(self):
        self.env.write_text("API_KEY=supersecretvalue123\n", encoding="utf-8")
        r = run("extract_keys.py", str(self.env))
        self.assertEqual(r.returncode, 0)
        self.assertNotIn("supersecretvalue123", r.stdout)
        self.assertIn("凭证", r.stdout)

    def test_node_env_prod_plain(self):
        self.env.write_text("NODE_ENV=prod\nENV=staging\nAPP_ENV=dev\n", encoding="utf-8")
        r = run("extract_keys.py", str(self.env))
        self.assertEqual(r.returncode, 0)
        self.assertIn("NODE_ENV | prod", r.stdout)
        self.assertIn("ENV | staging", r.stdout)
        self.assertIn("APP_ENV | dev", r.stdout)

    def test_port_whitelist(self):
        self.env.write_text("PORT=8080\nTIMEOUT=30\n", encoding="utf-8")
        r = run("extract_keys.py", str(self.env))
        self.assertIn("PORT | 8080", r.stdout)
        self.env.write_text("PORT=99999\n", encoding="utf-8")
        r = run("extract_keys.py", str(self.env))
        self.assertNotIn("PORT | 99999", r.stdout)

    def test_unknown_value_masked(self):
        self.env.write_text("MYSTERY=somevalue\n", encoding="utf-8")
        r = run("extract_keys.py", str(self.env))
        self.assertNotIn("somevalue", r.stdout)
        self.assertIn("未核验值", r.stdout)

    def test_invalid_utf8_exit2_without_traceback(self):
        self.env.write_bytes(bytes([255, 254]))
        result = run("extract_keys.py", str(self.env))
        self.assertEqual(result.returncode, 2)
        self.assertIn("[unreadable]", result.stderr)
        self.assertNotIn("Traceback", result.stderr)

    def test_unreadable_exit2(self):
        r = run("extract_keys.py", str(Path(self.tmp.name) / "nope.env"))
        self.assertEqual(r.returncode, 2)


class MeasureTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.a = self.root / "before.txt"
        self.b = self.root / "after.txt"
        self.a.write_bytes(b"x" * 1000)
        self.b.write_bytes(b"x" * 500)

    def tearDown(self):
        self.tmp.cleanup()

    def test_help_exit0(self):
        self.assertEqual(run("measure.py", "--help").returncode, 0)

    def test_odd_args_exit2(self):
        self.assertEqual(run("measure.py", str(self.a)).returncode, 2)

    def test_pair_pct(self):
        r = run("measure.py", str(self.a), str(self.b))
        self.assertEqual(r.returncode, 0)
        self.assertIn("RESULT pct=50.0", r.stdout)

    def test_after_gt_before_exit4(self):
        self.b.write_bytes(b"x" * 2000)
        r = run("measure.py", str(self.a), str(self.b))
        self.assertEqual(r.returncode, 4)
        self.assertIn("该对记 0", r.stdout)

    def test_host_tokens(self):
        r = run("measure.py", str(self.a), str(self.b), "--host-tokens", "123")
        self.assertEqual(r.returncode, 0)
        self.assertIn("tokens=123", r.stdout)
        self.assertIn("宿主 token 计数", r.stdout)

    def test_missing_file_exit2(self):
        r = run("measure.py", str(self.a), str(self.root / "nope.txt"))
        self.assertEqual(r.returncode, 2)


if __name__ == "__main__":
    unittest.main()
