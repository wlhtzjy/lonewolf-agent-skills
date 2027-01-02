#!/usr/bin/env python3
"""Validate an append-only TSV decision log; read-only, standard library only.

Usage:
  decision_log.py LOG [--previous SNAPSHOT]
  decision_log.py --format-row PHASE DECISION WHY EVIDENCE RESULT

Exit codes: 0 valid, 1 validation failed, 2 read or usage error.
"""

import argparse
from datetime import datetime
import json
import sys

HEADER = ["ts", "phase", "decision", "why", "evidence", "result"]
REQUIRED = ["decision", "why", "evidence", "result"]
FORMULA_PREFIXES = ("=", "+", "-", "@")
MAX_BYTES = 5_000_000
MAX_ROWS = 100_000


class UsageError(Exception):
    pass


class SafeParser(argparse.ArgumentParser):
    def error(self, message):
        raise UsageError(message)


def sanitize_cell(value):
    """Return a single-line, tab-free cell with a formula-safe prefix."""
    text = " ".join(str(value).replace("\t", " ").splitlines()).strip()
    if text.startswith(FORMULA_PREFIXES):
        text = "'" + text
    return text


def format_row(phase, decision, why, evidence, result, ts=None):
    stamp = ts or datetime.now().astimezone().isoformat(timespec="seconds")
    cells = [stamp, phase, decision, why, evidence, result]
    return "\t".join(sanitize_cell(c) for c in cells)


def read_lines(path):
    with open(path, "rb") as handle:
        data = handle.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise ValueError(f"file exceeds {MAX_BYTES} bytes")
    text = data.decode("utf-8")
    lines = text.split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    return [line[:-1] if line.endswith("\r") else line for line in lines]


def _valid_ts(value):
    try:
        datetime.fromisoformat(value.replace("Z", "+00:00"))
        return True
    except ValueError:
        return False


def validate_lines(lines):
    errors = []
    if not lines:
        return ["log: empty file; copy the header row first"]
    if lines[0].split("\t") != HEADER:
        errors.append("header: must be exactly " + "\\t".join(HEADER))
    if len(lines) - 1 > MAX_ROWS:
        errors.append("log: row count exceeds limit")
        return errors
    for number, line in enumerate(lines[1:], start=2):
        cells = line.split("\t")
        if len(cells) != len(HEADER):
            errors.append(f"row {number}: expected {len(HEADER)} cells, found {len(cells)}")
            continue
        row = dict(zip(HEADER, cells))
        if not _valid_ts(row["ts"]):
            errors.append(f"row {number}: ts is not ISO 8601")
        if not row["phase"].strip():
            errors.append(f"row {number}: phase is empty")
        for key in REQUIRED:
            if not row[key].strip():
                errors.append(f"row {number}: {key} is empty")
        for key, value in row.items():
            if value.startswith(FORMULA_PREFIXES):
                errors.append(f"row {number}: {key} starts with a formula prefix; prepend a single quote")
    return errors


def validate_append_only(previous, current):
    if len(current) < len(previous):
        return ["append-only: current log is shorter than the snapshot"]
    for index, (old, new) in enumerate(zip(previous, current), start=1):
        if old != new:
            return [f"append-only: line {index} differs from the snapshot; supersede with a new row instead"]
    return []


def main(argv=None):
    parser = SafeParser(description="Validate an append-only TSV decision log.")
    parser.add_argument("log", nargs="?", help="decision log TSV")
    parser.add_argument("--previous", help="earlier snapshot of the same log")
    parser.add_argument("--format-row", nargs=5, metavar=("PHASE", "DECISION", "WHY", "EVIDENCE", "RESULT"),
                        help="print one sanitized row to stdout; writes nothing")
    try:
        args = parser.parse_args(argv)
        if args.format_row and (args.log or args.previous):
            raise UsageError("--format-row cannot be combined with a log path")
        if not args.format_row and not args.log:
            raise UsageError("a log path is required")
    except UsageError as exc:
        print(json.dumps({"ok": False, "error": "usage", "detail": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 2
    if args.format_row:
        print(format_row(*args.format_row))
        return 0
    try:
        current = read_lines(args.log)
        errors = validate_lines(current)
        if args.previous:
            previous = read_lines(args.previous)
            errors.extend(validate_append_only(previous, current))
    except (OSError, UnicodeError, ValueError) as exc:
        print(json.dumps({"ok": False, "error": "unable to read log", "error_type": type(exc).__name__},
                         ensure_ascii=False))
        return 2
    print(json.dumps({"ok": not errors, "rows": max(len(current) - 1, 0), "errors": errors},
                     ensure_ascii=False, indent=2))
    return 0 if not errors else 1


if __name__ == "__main__":
    sys.exit(main())
