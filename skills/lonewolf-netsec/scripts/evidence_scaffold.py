#!/usr/bin/env python3
"""生成证据链记录骨架（E/F/P，纯标准库）。只出模板，不做判定。"""
import argparse
import datetime
import os
import re
import sys


E_TPL = """### E-{id}
- title:
- observed_at: {ts}
- scope_case_id:
- target_ref:
- tier: T1 | T2 | T3 | n/a
- activity:
- tool:
- tool_version: unknown
- source_type: command | screenshot | file | log | memory | network | manual
- source_ref:
- role: baseline | proof | confirmation | context
- content_hash:
- repro_command_redacted: |
-
- exit_code:
- result_summary:
- raw_excerpt_redacted: |
-
- linked_workitem:
- supersedes: none
"""

F_TPL = """### F-{id}
- scope_case_id:
- title:
- test_tier: T1 | T2 | T3 | n/a
- severity: critical | high | medium | low | info
- category: vuln | misconfig | design | bypass | other
- status: candidate
- evidence_ids: []
- location:
- impact:
- confidence: medium
- proof_level: clue | observed | reproducible | impact
- repro_steps:
  1.
- remediation:
"""

P_TPL = """### P-{id}
- title:
- path_type: attack | callflow | solve
- start:
- goal:
- steps:
  1. action: — evidence: — finding:
- residual_risks:
"""


def main(argv=None):
    parser = argparse.ArgumentParser(description="生成 E/F/P 记录骨架")
    parser.add_argument("--kind", required=True, choices=["e", "f", "p"], help="记录类型")
    parser.add_argument("--id", required=True, help="编号，如 001")
    parser.add_argument("--out-dir", required=True, help="输出目录")
    args = parser.parse_args(argv)

    rid = args.id.strip()
    if not re.fullmatch(r"[\w-]{1,48}", rid, flags=re.UNICODE):
        print("错误：--id 仅允许 1–48 个 Unicode 字母、数字、下划线或连字符", file=sys.stderr)
        return 2

    tpl = {"e": E_TPL, "f": F_TPL, "p": P_TPL}[args.kind]
    prefix = {"e": "E", "f": "F", "p": "P"}[args.kind]
    out_dir = os.path.abspath(args.out_dir)
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "%s-%s.md" % (prefix, rid))
    if os.path.exists(out_path):
        print("错误：文件已存在，不覆盖：" + out_path, file=sys.stderr)
        return 3

    ts = datetime.datetime.now(datetime.timezone.utc).isoformat()
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(tpl.format(id=rid, ts=ts))

    print(out_path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
