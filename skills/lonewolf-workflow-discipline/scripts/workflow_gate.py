#!/usr/bin/env python3
"""Validate a non-sensitive workflow state JSON file; read-only, standard library only."""

import argparse
from datetime import datetime
import json
from pathlib import Path
import re
import sys

ROUTES = {"FAST": 0, "STANDARD": 1, "HIGH": 2}
STATUSES = {"DISCOVERING", "READY", "EXECUTING", "VERIFYING", "BLOCKED", "DONE", "ABORTED"}
ACCEPTANCE_STATUSES = {"pending", "passed", "failed", "not_applicable"}
UNRESOLVED_STATES = {"PENDING", "UNKNOWN"}
TRANSITIONS = {
    "DISCOVERING": {"READY", "BLOCKED", "ABORTED"},
    "READY": {"EXECUTING", "BLOCKED", "ABORTED"},
    "EXECUTING": {"VERIFYING", "BLOCKED", "ABORTED"},
    "VERIFYING": {"EXECUTING", "DONE", "BLOCKED", "ABORTED"},
    "BLOCKED": {"DISCOVERING", "READY", "EXECUTING", "VERIFYING", "ABORTED"},
    "DONE": set(),
    "ABORTED": set(),
}
MAX_BYTES = 1_000_000
MAX_DEPTH = 64
MAX_ITEMS = 10_000
SECRET_PATTERNS = [
    re.compile(r"-----BEGIN (?:RSA |EC |DSA |OPENSSH |ENCRYPTED |PGP )?PRIVATE KEY(?: BLOCK)?-----"),
    re.compile(r"\b(?:sk-[A-Za-z0-9]{20,}|ghp_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|AKIA[0-9A-Z]{16})\b"),
]
SECRET_ASSIGNMENT = re.compile(
    r"(?i)\b(?:api[_-]?key|secret|password|passwd|token|access[_-]?token|private[_-]?key)\b"
    r"\s*[:=]\s*[\"']?([^\s,\"'}]{6,})"
)
SECRET_KEY = re.compile(
    r"(?:api[_-]?key|secret|password|passwd|token|access[_-]?token|private[_-]?key)",
    re.IGNORECASE,
)
PLACEHOLDERS = {
    "redacted", "masked", "removed", "hidden", "placeholder", "example", "dummy", "none", "null",
    "<redacted>", "<masked>", "<removed>", "[redacted]",
}


def _contains_secret(text):
    if any(pattern.search(text) for pattern in SECRET_PATTERNS):
        return True
    for match in SECRET_ASSIGNMENT.finditer(text):
        value = match.group(1).strip("\"'")
        if value.lower() not in PLACEHOLDERS and not set(value) <= {"*", "x", "X"}:
            return True
    return False


def _native_secret_value(value):
    if not isinstance(value, str):
        return False
    unquoted = value.strip().strip("\"'")
    return (
        len(unquoted) >= 8
        and unquoted.lower() not in PLACEHOLDERS
        and not set(unquoted) <= {"*", "x", "X"}
    )


def validate_content(state):
    errors = []
    secret_found = False
    depth_found = False
    item_count = 0
    stack = [(state, 0)]
    while stack:
        value, depth = stack.pop()
        item_count += 1
        if item_count > MAX_ITEMS:
            errors.append("content: item count exceeds limit")
            break
        if depth > MAX_DEPTH:
            depth_found = True
            continue
        if isinstance(value, dict):
            for key, item in value.items():
                if isinstance(key, str):
                    if _contains_secret(key):
                        secret_found = True
                    if SECRET_KEY.fullmatch(key) and _native_secret_value(item):
                        secret_found = True
                stack.append((item, depth + 1))
        elif isinstance(value, list):
            stack.extend((item, depth + 1) for item in value)
        elif isinstance(value, str) and _contains_secret(value):
            secret_found = True
    if depth_found:
        errors.append("content: nesting depth exceeds limit")
    if secret_found:
        errors.append("content: potential secret material; redact before saving or sharing")
    return errors


def _string_errors(state, fields):
    errors = []
    for field in fields:
        if not isinstance(state.get(field), str) or not state.get(field).strip():
            errors.append(f"{field}: required non-empty string")
    return errors


def _is_iso_time(value):
    if not isinstance(value, str) or not value.strip():
        return False
    try:
        datetime.fromisoformat(value.replace("Z", "+00:00"))
        return True
    except ValueError:
        return False


def validate_state(state, check_content=True):
    errors = []
    warnings = [
        "Structural and limited pattern checks only: evidence truth, real-world effects, and absence of secrets are not independently verified."
    ]
    if not isinstance(state, dict):
        return ["root: expected JSON object"], warnings

    if check_content:
        errors.extend(validate_content(state))
    errors.extend(_string_errors(
        state,
        ["schema_version", "task_id", "route", "status", "goal", "current_step", "next_action"],
    ))
    if state.get("schema_version") != "1.0":
        errors.append("schema_version: supported value is '1.0'")
    if not _is_iso_time(state.get("updated_at")):
        errors.append("updated_at: required ISO-8601 timestamp")

    route = state.get("route")
    status = state.get("status")
    if not isinstance(route, str) or route not in ROUTES:
        errors.append("route: expected FAST, STANDARD, or HIGH; QUERY needs no state file")
    if not isinstance(status, str) or status not in STATUSES:
        errors.append(f"status: expected one of {sorted(STATUSES)}")

    acceptance = state.get("acceptance")
    if not isinstance(acceptance, list) or not acceptance:
        errors.append("acceptance: required non-empty array")
        acceptance = []
    seen_ids = set()
    for index, item in enumerate(acceptance):
        prefix = f"acceptance[{index}]"
        if not isinstance(item, dict):
            errors.append(f"{prefix}: expected object")
            continue
        errors.extend(_string_errors(item, ["id", "statement"]))
        item_id = item.get("id")
        if isinstance(item_id, str):
            if item_id in seen_ids:
                errors.append(f"{prefix}.id: duplicate identifier")
            seen_ids.add(item_id)
        item_status = item.get("status")
        if not isinstance(item_status, str) or item_status not in ACCEPTANCE_STATUSES:
            errors.append(f"{prefix}.status: expected {sorted(ACCEPTANCE_STATUSES)}")
        evidence = item.get("evidence")
        if not isinstance(evidence, list) or any(not isinstance(x, str) or not x.strip() for x in evidence):
            errors.append(f"{prefix}.evidence: expected array of non-empty strings")
        if item_status == "passed" and (not isinstance(evidence, list) or not evidence):
            errors.append(f"{prefix}: passed status requires evidence")
        if item_status == "not_applicable" and (not isinstance(item.get("note"), str) or not item.get("note").strip()):
            errors.append(f"{prefix}: not_applicable requires a reason in note")

    questions = state.get("blocking_questions")
    if not isinstance(questions, list) or any(not isinstance(x, str) or not x.strip() for x in questions):
        errors.append("blocking_questions: expected array of non-empty strings")
        questions = []

    effects = state.get("unresolved_side_effects")
    if not isinstance(effects, list):
        errors.append("unresolved_side_effects: expected array")
        effects = []
    for index, item in enumerate(effects):
        prefix = f"unresolved_side_effects[{index}]"
        if not isinstance(item, dict):
            errors.append(f"{prefix}: expected object")
            continue
        errors.extend(_string_errors(item, ["id", "state", "description"]))
        item_state = item.get("state")
        if not isinstance(item_state, str) or item_state not in UNRESOLVED_STATES:
            errors.append(f"{prefix}.state: expected PENDING or UNKNOWN")

    approval = state.get("human_approval")
    if not isinstance(approval, dict):
        errors.append("human_approval: expected object")
        approval = {}
    for field in ("required", "granted"):
        if not isinstance(approval.get(field), bool):
            errors.append(f"human_approval.{field}: expected boolean")
    if not isinstance(approval.get("scope"), str):
        errors.append("human_approval.scope: expected string")
    if route == "HIGH" and approval.get("required") is not True:
        errors.append("human_approval.required: HIGH route requires true")
    if (
        route == "HIGH"
        and isinstance(status, str)
        and status in {"EXECUTING", "VERIFYING", "DONE"}
        and approval.get("granted") is not True
    ):
        errors.append("human_approval.granted: HIGH execution or completion requires explicit grant")
    if (
        approval.get("granted") is True
        and isinstance(approval.get("scope"), str)
        and not approval.get("scope", "").strip()
    ):
        errors.append("human_approval.scope: granted approval requires a scope")

    if status == "DONE":
        if questions:
            errors.append("DONE: blocking_questions must be empty")
        if effects:
            errors.append("DONE: unresolved_side_effects must be empty")
        for index, item in enumerate(acceptance):
            if (
                isinstance(item, dict)
                and isinstance(item.get("status"), str)
                and item.get("status") in {"pending", "failed"}
            ):
                errors.append(f"DONE: acceptance[{index}] is {item.get('status')}")
    return errors, warnings


def validate_transition(previous, current):
    errors = []
    if not isinstance(previous, dict) or not isinstance(current, dict):
        return ["transition: previous and current roots must be objects"]
    if previous.get("task_id") != current.get("task_id"):
        errors.append("transition: task_id must remain stable")
    old_status = previous.get("status")
    new_status = current.get("status")
    if (
        isinstance(old_status, str)
        and old_status in STATUSES
        and isinstance(new_status, str)
        and new_status in STATUSES
        and old_status != new_status
    ):
        if new_status not in TRANSITIONS[old_status]:
            errors.append(f"transition: illegal status change {old_status} -> {new_status}")
    old_route = previous.get("route")
    new_route = current.get("route")
    if (
        isinstance(old_route, str)
        and old_route in ROUTES
        and isinstance(new_route, str)
        and new_route in ROUTES
        and ROUTES[new_route] < ROUTES[old_route]
    ):
        errors.append(f"transition: route downgrade {old_route} -> {new_route} requires a new reviewed contract")
    return errors


def validate_counterpart(previous, current):
    if not isinstance(previous, dict) or not isinstance(current, dict):
        return ["counterpart: previous and current roots must be objects"]
    return [
        f"counterpart: {field} must match"
        for field in ("task_id", "route", "status")
        if previous.get(field) != current.get(field)
    ]


def read_json(path_text):
    path = Path(path_text)
    with path.open("rb") as handle:
        data = handle.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise ValueError(f"file exceeds {MAX_BYTES} bytes")
    return json.loads(data.decode("utf-8"))


class CommandLineUsageError(Exception):
    pass


class SafeArgumentParser(argparse.ArgumentParser):
    def error(self, message):
        payload = {
            "ok": False,
            "error": "Invalid command line arguments",
            "error_type": "UsageError",
            "usage": "workflow_gate.py [-h] [--previous PREVIOUS] [--counterpart] state",
        }
        print(json.dumps(payload, ensure_ascii=False), file=sys.stderr)
        raise CommandLineUsageError


def main(argv=None):
    parser = SafeArgumentParser(description=__doc__)
    parser.add_argument("state", help="candidate workflow state JSON")
    parser.add_argument("--previous", help="previous state JSON for transition checks")
    parser.add_argument("--counterpart", action="store_true", help="require task_id, route and status to match previous")
    try:
        args = parser.parse_args(argv)
        if args.counterpart and not args.previous:
            parser.error("--counterpart requires --previous")
    except CommandLineUsageError:
        return 2
    try:
        current = read_json(args.state)
        errors, warnings = validate_state(current)
        previous = None
        if args.previous:
            previous = read_json(args.previous)
            old_errors, _ = validate_state(previous, check_content=False)
            if old_errors:
                errors.extend(f"previous: {item}" for item in old_errors)
            warnings.append("Previous state is a structural reference only; scan every historical version as current before sharing.")
            if validate_content(previous):
                warnings.append("Previous state content check has findings; keep it controlled and do not share it.")
            errors.extend(validate_transition(previous, current))
            if args.counterpart:
                errors.extend(validate_counterpart(previous, current))
    except (OSError, UnicodeError, ValueError, json.JSONDecodeError, RecursionError) as exc:
        print(json.dumps({
            "ok": False,
            "error": "Unable to read or parse state JSON",
            "error_type": type(exc).__name__,
        }, ensure_ascii=False))
        return 2
    result = {"ok": not errors, "errors": errors, "warnings": warnings}
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if not errors else 1


if __name__ == "__main__":
    sys.exit(main())
