import contextlib
import copy
import importlib.util
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "workflow_gate.py"
SPEC = importlib.util.spec_from_file_location("workflow_gate", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)
USAGE = "workflow_gate.py [-h] [--previous PREVIOUS] [--counterpart] state"
SECRET_ERROR = "content: potential secret material; redact before saving or sharing"


def valid_done():
    return {
        "schema_version": "1.0",
        "task_id": "task-1",
        "route": "FAST",
        "status": "DONE",
        "goal": "A verifiable result",
        "current_step": "Verified",
        "next_action": "Report result",
        "updated_at": "2026-01-01T00:00:00Z",
        "acceptance": [{
            "id": "A1",
            "statement": "The observed result matches the contract",
            "status": "passed",
            "evidence": ["command: example-check; exit 0; 2026-01-01"],
            "note": ""
        }],
        "blocking_questions": [],
        "unresolved_side_effects": [],
        "human_approval": {"required": False, "granted": False, "scope": ""}
    }


class WorkflowGateTests(unittest.TestCase):
    def test_clean_done(self):
        errors, _ = MODULE.validate_state(valid_done())
        self.assertEqual(errors, [])

    def test_done_rejects_pending_acceptance(self):
        state = valid_done()
        state["acceptance"][0]["status"] = "pending"
        state["acceptance"][0]["evidence"] = []
        errors, _ = MODULE.validate_state(state)
        self.assertTrue(any("DONE" in error for error in errors))

    def test_passed_rejects_self_report_without_evidence(self):
        state = valid_done()
        state["acceptance"][0]["evidence"] = []
        errors, _ = MODULE.validate_state(state)
        self.assertTrue(any("requires evidence" in error for error in errors))

    def test_done_rejects_unknown_side_effect(self):
        state = valid_done()
        state["unresolved_side_effects"] = [{
            "id": "effect-1", "state": "UNKNOWN", "description": "Request timed out"
        }]
        errors, _ = MODULE.validate_state(state)
        self.assertTrue(any("unresolved_side_effects" in error for error in errors))

    def test_high_execution_requires_scoped_approval(self):
        state = valid_done()
        state["route"] = "HIGH"
        state["status"] = "EXECUTING"
        state["human_approval"] = {"required": True, "granted": False, "scope": ""}
        errors, _ = MODULE.validate_state(state)
        self.assertTrue(any("granted" in error for error in errors))

    def test_executing_to_done_rejected(self):
        previous = valid_done()
        previous["status"] = "EXECUTING"
        previous["acceptance"][0]["status"] = "pending"
        previous["acceptance"][0]["evidence"] = []
        errors = MODULE.validate_transition(previous, valid_done())
        self.assertTrue(any("EXECUTING -> DONE" in error for error in errors))

    def test_executing_verifying_done_sequence_accepted(self):
        executing = valid_done()
        executing["status"] = "EXECUTING"
        executing["acceptance"][0]["status"] = "pending"
        executing["acceptance"][0]["evidence"] = []
        verifying = valid_done()
        verifying["status"] = "VERIFYING"
        self.assertEqual(MODULE.validate_transition(executing, verifying), [])
        self.assertEqual(MODULE.validate_transition(verifying, valid_done()), [])

    def test_illegal_direct_done_transition(self):
        previous = valid_done()
        previous["status"] = "DISCOVERING"
        previous["acceptance"][0]["status"] = "pending"
        previous["acceptance"][0]["evidence"] = []
        current = valid_done()
        errors = MODULE.validate_transition(previous, current)
        self.assertTrue(any("DISCOVERING -> DONE" in error for error in errors))

    def test_route_downgrade_rejected(self):
        previous = valid_done()
        previous["route"] = "HIGH"
        previous["human_approval"] = {"required": True, "granted": True, "scope": "test only"}
        current = valid_done()
        errors = MODULE.validate_transition(previous, current)
        self.assertTrue(any("downgrade" in error for error in errors))

    def test_clean_violation_repaired_cycle(self):
        clean = valid_done()
        violation = copy.deepcopy(clean)
        violation["acceptance"][0]["evidence"] = []
        repaired = copy.deepcopy(clean)
        self.assertEqual(MODULE.validate_state(clean)[0], [])
        self.assertNotEqual(MODULE.validate_state(violation)[0], [])
        self.assertEqual(MODULE.validate_state(repaired)[0], [])

    def test_cli_example_and_read_failure(self):
        example = ROOT / "assets" / "workflow-state.json"
        good = subprocess.run([sys.executable, str(SCRIPT), str(example)], capture_output=True, text=True)
        self.assertEqual(good.returncode, 0, good.stdout + good.stderr)
        with tempfile.TemporaryDirectory() as directory:
            malformed = Path(directory) / "bad.json"
            malformed.write_text("{bad", encoding="utf-8")
            bad = subprocess.run([sys.executable, str(SCRIPT), str(malformed)], capture_output=True, text=True)
            self.assertEqual(bad.returncode, 2)
            self.assertFalse(json.loads(bad.stdout)["ok"])

    def test_duplicate_id_error_does_not_echo_value(self):
        state = valid_done()
        sensitive_id = "customer-sensitive-123"
        state["acceptance"][0]["id"] = sensitive_id
        duplicate = copy.deepcopy(state["acceptance"][0])
        state["acceptance"].append(duplicate)
        errors, _ = MODULE.validate_state(state)
        self.assertTrue(any("duplicate identifier" in error for error in errors))
        self.assertNotIn(sensitive_id, "\n".join(errors))

    def test_cli_unknown_argument_is_sanitized(self):
        example = ROOT / "assets" / "workflow-state.json"
        marker = "customer-sensitive-123-do-not-echo"
        result = subprocess.run(
            [sys.executable, str(SCRIPT), str(example), f"--{marker}=secret"],
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, "")
        payload = json.loads(result.stderr)
        self.assertEqual(payload, {
            "ok": False,
            "error": "Invalid command line arguments",
            "error_type": "UsageError",
            "usage": USAGE,
        })
        self.assertNotIn(marker, result.stdout + result.stderr)

    def test_cli_usage_error_variants_are_sanitized(self):
        example = ROOT / "assets" / "workflow-state.json"
        marker = "customer-sensitive-123-do-not-echo"
        for args in ([str(example), marker], [], [str(example), "--previous"]):
            with self.subTest(args=args):
                result = subprocess.run(
                    [sys.executable, str(SCRIPT), *args],
                    capture_output=True,
                    text=True,
                )
                self.assertEqual(result.returncode, 2)
                self.assertEqual(result.stdout, "")
                payload = json.loads(result.stderr)
                self.assertEqual(payload["error_type"], "UsageError")
                self.assertEqual(payload["usage"], USAGE)
                self.assertNotIn(marker, result.stdout + result.stderr)

    def test_main_usage_error_returns_two(self):
        example = ROOT / "assets" / "workflow-state.json"
        marker = "customer-sensitive-123-do-not-echo"
        stderr = io.StringIO()
        with contextlib.redirect_stderr(stderr):
            returncode = MODULE.main([str(example), f"--{marker}=secret"])
        self.assertEqual(returncode, 2)
        self.assertEqual(json.loads(stderr.getvalue())["error_type"], "UsageError")
        self.assertNotIn(marker, stderr.getvalue())

    def test_cli_help_is_static(self):
        result = subprocess.run(
            [sys.executable, str(SCRIPT), "--help"],
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stderr, "")
        self.assertIn(USAGE, result.stdout)

    def test_cli_read_error_is_sanitized(self):
        with tempfile.TemporaryDirectory() as directory:
            missing = Path(directory) / "sensitive-customer-name.json"
            result = subprocess.run([sys.executable, str(SCRIPT), str(missing)], capture_output=True, text=True)
            self.assertEqual(result.returncode, 2)
            payload = json.loads(result.stdout)
            self.assertFalse(payload["ok"])
            self.assertEqual(payload["error_type"], "FileNotFoundError")
            self.assertNotIn("sensitive-customer-name", result.stdout + result.stderr)

    def test_secret_pattern_is_blocked_without_echo(self):
        samples = [
            "api_key=supersecretvalue123",
            "-----BEGIN PRIVATE KEY-----\nsecret-body",
        ]
        for sample in samples:
            with self.subTest(sample=sample):
                state = valid_done()
                state["acceptance"][0]["evidence"] = [sample]
                errors, _ = MODULE.validate_state(state)
                self.assertTrue(any("potential secret material" in error for error in errors))
                self.assertNotIn(sample, "\n".join(errors))

    def test_private_key_header_variants_are_blocked_without_echo(self):
        headers = [
            "-----BEGIN PRIVATE KEY-----",
            "-----BEGIN RSA PRIVATE KEY-----",
            "-----BEGIN OPENSSH PRIVATE KEY-----",
            "-----BEGIN ENCRYPTED PRIVATE KEY-----",
            "-----BEGIN PGP PRIVATE KEY BLOCK-----",
        ]
        for header in headers:
            with self.subTest(header=header):
                state = valid_done()
                state["acceptance"][0]["evidence"] = [header + "\nsecret-body"]
                errors, _ = MODULE.validate_state(state)
                self.assertEqual(errors, [SECRET_ERROR])
                self.assertNotIn(header, "\n".join(errors))

    def test_native_json_secret_values_are_blocked_without_echo(self):
        for key in ("password", "token", "api_key"):
            marker = f"native-{key}-secret-value"
            with self.subTest(key=key):
                state = valid_done()
                state["extra"] = {key: marker}
                errors, _ = MODULE.validate_state(state)
                self.assertEqual(errors, [SECRET_ERROR])
                self.assertNotIn(marker, "\n".join(errors))

    def test_native_json_secret_placeholders_are_allowed(self):
        state = valid_done()
        state["extra"] = [
            {"password": "<redacted>"},
            {"token": "masked"},
            {"api_key": "********"},
            {"password": "xxxx"},
            {"secret": "null"},
            {"token": "short"},
        ]
        errors, _ = MODULE.validate_state(state)
        self.assertEqual(errors, [])

    def test_previous_secret_is_structure_only_reference(self):
        marker = "supersecretvalue123"
        with tempfile.TemporaryDirectory() as directory:
            previous_path = Path(directory) / "previous.json"
            current_path = Path(directory) / "current.json"
            previous = valid_done()
            previous["acceptance"][0]["evidence"] = [f"api_key={marker}"]
            previous_path.write_text(json.dumps(previous), encoding="utf-8")
            current_path.write_text(json.dumps(valid_done()), encoding="utf-8")
            direct = subprocess.run(
                [sys.executable, str(SCRIPT), str(previous_path)],
                capture_output=True,
                text=True,
            )
            self.assertEqual(direct.returncode, 1)
            self.assertNotIn(marker, direct.stdout + direct.stderr)
            transition = subprocess.run(
                [sys.executable, str(SCRIPT), str(current_path), "--previous", str(previous_path)],
                capture_output=True,
                text=True,
            )
            self.assertEqual(transition.returncode, 0, transition.stdout + transition.stderr)
            payload = json.loads(transition.stdout)
            self.assertTrue(any("structural reference only" in warning for warning in payload["warnings"]))
            self.assertTrue(any("content check has findings" in warning for warning in payload["warnings"]))
            self.assertNotIn(marker, transition.stdout + transition.stderr)

    def test_secret_placeholders_and_prose_allowed(self):
        state = valid_done()
        state["goal"] = "Password policy prohibits saved secrets; use api_key=<redacted> after rotation"
        state["acceptance"][0]["evidence"] = ["password=********"]
        errors, _ = MODULE.validate_state(state)
        self.assertEqual(errors, [])

    def test_counterpart_cli_enforces_matching_identity(self):
        with tempfile.TemporaryDirectory() as directory:
            previous_path = Path(directory) / "original.json"
            current_path = Path(directory) / "redacted.json"
            previous_path.write_text(json.dumps(valid_done()), encoding="utf-8")
            current_path.write_text(json.dumps(valid_done()), encoding="utf-8")
            positive = subprocess.run(
                [sys.executable, str(SCRIPT), str(current_path), "--previous", str(previous_path), "--counterpart"],
                capture_output=True,
                text=True,
            )
            self.assertEqual(positive.returncode, 0, positive.stdout + positive.stderr)
            self.assertFalse(any("content check has findings" in x for x in json.loads(positive.stdout)["warnings"]))
            mismatched = valid_done()
            mismatched["task_id"] = "task-other"
            current_path.write_text(json.dumps(mismatched), encoding="utf-8")
            negative = subprocess.run(
                [sys.executable, str(SCRIPT), str(current_path), "--previous", str(previous_path), "--counterpart"],
                capture_output=True,
                text=True,
            )
            self.assertEqual(negative.returncode, 1)
            self.assertIn("counterpart: task_id must match", json.loads(negative.stdout)["errors"])
            self.assertNotIn("task-other", negative.stdout + negative.stderr)

    def test_counterpart_route_and_status_mismatches_are_fixed_errors(self):
        previous = valid_done()
        for field, value in (("route", "HIGH"), ("status", "READY")):
            with self.subTest(field=field):
                current = valid_done()
                current[field] = value
                self.assertEqual(
                    MODULE.validate_counterpart(previous, current),
                    [f"counterpart: {field} must match"],
                )

    def test_counterpart_requires_previous(self):
        example = ROOT / "assets" / "workflow-state.json"
        result = subprocess.run(
            [sys.executable, str(SCRIPT), str(example), "--counterpart"],
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, "")
        self.assertEqual(json.loads(result.stderr)["usage"], USAGE)

    def test_counterpart_reversed_direction_still_checks_current_content(self):
        marker = "native-secret-value"
        with tempfile.TemporaryDirectory() as directory:
            original_path = Path(directory) / "original.json"
            redacted_path = Path(directory) / "redacted.json"
            original = valid_done()
            original["extra"] = {"password": marker}
            original_path.write_text(json.dumps(original), encoding="utf-8")
            redacted_path.write_text(json.dumps(valid_done()), encoding="utf-8")
            reversed_result = subprocess.run(
                [sys.executable, str(SCRIPT), str(original_path), "--previous", str(redacted_path), "--counterpart"],
                capture_output=True,
                text=True,
            )
            self.assertEqual(reversed_result.returncode, 1)
            self.assertEqual(json.loads(reversed_result.stdout)["errors"], [SECRET_ERROR])
            self.assertNotIn(marker, reversed_result.stdout + reversed_result.stderr)

    def test_content_depth_and_item_limits(self):
        deep = {}
        cursor = deep
        for _ in range(MODULE.MAX_DEPTH + 1):
            cursor["child"] = {}
            cursor = cursor["child"]
        state = valid_done()
        state["extra"] = deep
        errors, _ = MODULE.validate_state(state)
        self.assertTrue(any("nesting depth exceeds limit" in error for error in errors))
        state = valid_done()
        state["extra"] = list(range(MODULE.MAX_ITEMS))
        errors, _ = MODULE.validate_state(state)
        self.assertTrue(any("item count exceeds limit" in error for error in errors))

    def test_cli_deep_json_returns_structured_failure(self):
        # 深嵌套 JSON 的失败形态随 CPython 版本不同：3.10—3.12 走结构校验（exit 1），
        # 3.13+ 解析器先抛 RecursionError（exit 2）。两者都是结构化安全失败，均接受。
        with tempfile.TemporaryDirectory() as directory:
            deep = Path(directory) / "deep.json"
            deep.write_text("[" * 5000 + "]" * 5000, encoding="utf-8")
            result = subprocess.run([sys.executable, str(SCRIPT), str(deep)], capture_output=True, text=True)
            self.assertIn(result.returncode, (1, 2), result.stdout + result.stderr)
            payload = json.loads(result.stdout)
            self.assertFalse(payload["ok"])
            if result.returncode == 2:
                self.assertEqual(payload["error_type"], "RecursionError")
            else:
                self.assertTrue(payload.get("errors"), "exit 1 须给出结构化校验错误")
            self.assertNotIn(str(deep), result.stdout + result.stderr)

    def test_unhashable_enum_values_return_structured_validation_errors(self):
        marker = "SENSITIVE_SENTINEL_DO_NOT_ECHO_4e7"
        cases = []
        state = valid_done()
        state["route"] = [marker]
        cases.append((state, "route: expected"))
        state = valid_done()
        state["status"] = {marker: "invalid"}
        cases.append((state, "status: expected one of"))
        state = valid_done()
        state["route"] = "HIGH"
        state["status"] = "EXECUTING"
        state["human_approval"] = {"required": True, "granted": True, "scope": [marker]}
        cases.append((state, "human_approval.scope: expected string"))
        state = valid_done()
        state["acceptance"][0]["status"] = [marker]
        cases.append((state, "acceptance[0].status: expected"))
        state = valid_done()
        state["unresolved_side_effects"] = [{
            "id": "effect-1", "state": {marker: "invalid"}, "description": "Request timed out"
        }]
        cases.append((state, "unresolved_side_effects[0].state: expected PENDING or UNKNOWN"))

        for index, (state, expected_error) in enumerate(cases):
            with self.subTest(index=index), tempfile.TemporaryDirectory() as directory:
                path = Path(directory) / "state.json"
                path.write_text(json.dumps(state), encoding="utf-8")
                result = subprocess.run([sys.executable, str(SCRIPT), str(path)], capture_output=True, text=True)
                self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
                payload = json.loads(result.stdout)
                self.assertFalse(payload["ok"])
                self.assertTrue(any(expected_error in error for error in payload["errors"]))
                self.assertNotIn(marker, result.stdout + result.stderr)
                self.assertNotIn("Traceback", result.stdout + result.stderr)

    def test_transition_handles_unhashable_enum_values(self):
        previous = valid_done()
        previous["status"] = []
        previous["route"] = {}
        self.assertIsInstance(MODULE.validate_transition(previous, valid_done()), list)

    def test_read_json_rejects_oversize_with_bounded_read(self):
        class Reader:
            def __init__(self, data):
                self.data = data
                self.requested_sizes = []

            def __enter__(self):
                return self

            def __exit__(self, *_):
                return False

            def read(self, size=-1):
                self.requested_sizes.append(size)
                return self.data[:size]

        class FakePath:
            def __init__(self, reader):
                self.reader = reader

            def open(self, mode):
                self.mode = mode
                return self.reader

        reader = Reader(b"x" * (MODULE.MAX_BYTES + 1))
        fake_path = FakePath(reader)
        original_path = MODULE.Path
        try:
            MODULE.Path = lambda _: fake_path
            with self.assertRaisesRegex(ValueError, "file exceeds"):
                MODULE.read_json("unused")
        finally:
            MODULE.Path = original_path
        self.assertEqual(fake_path.mode, "rb")
        self.assertEqual(reader.requested_sizes, [MODULE.MAX_BYTES + 1])

    def test_cli_accepts_exact_size_and_rejects_oversize_json(self):
        state = valid_done()
        encoded = json.dumps(state, separators=(",", ":")).encode("utf-8")
        padding = MODULE.MAX_BYTES - len(encoded) - len(b',"extra":"') - 1
        self.assertGreaterEqual(padding, 0)
        state["extra"] = "x" * padding
        encoded = json.dumps(state, separators=(",", ":")).encode("utf-8")
        self.assertEqual(len(encoded), MODULE.MAX_BYTES)

        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "state.json"
            path.write_bytes(encoded)
            exact = subprocess.run([sys.executable, str(SCRIPT), str(path)], capture_output=True, text=True)
            self.assertEqual(exact.returncode, 0, exact.stdout + exact.stderr)
            self.assertTrue(json.loads(exact.stdout)["ok"])

            path.write_bytes(encoded + b" ")
            oversized = subprocess.run([sys.executable, str(SCRIPT), str(path)], capture_output=True, text=True)
            self.assertEqual(oversized.returncode, 2, oversized.stdout + oversized.stderr)
            payload = json.loads(oversized.stdout)
            self.assertFalse(payload["ok"])
            self.assertEqual(payload["error_type"], "ValueError")
            self.assertNotIn("Traceback", oversized.stdout + oversized.stderr)


if __name__ == "__main__":
    unittest.main()
