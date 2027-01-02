#!/usr/bin/env python3
"""汇总发现目录中的 F-* 记录，生成 CSV/JSON 发现索引（纯标准库）。只收集事实，不判决。"""
import argparse
import csv
import json
import os
import re
import sys


FIELD_RE = re.compile(r"^-\s*(scope_case_id|title|test_tier|severity|category|status|evidence_ids|location|confidence|proof_level)\s*:\s*(.*)$")


def parse_finding(path):
    rec = {"file": os.path.basename(path)}
    with open(path, "r", encoding="utf-8", errors="replace") as f:
        for line in f:
            m = FIELD_RE.match(line.strip())
            if m:
                rec[m.group(1)] = m.group(2).strip()
    return rec


def spreadsheet_safe(value):
    text = "" if value is None else str(value)
    if text.startswith(("=", "+", "-", "@", "\t", "\r")):
        return "'" + text
    return text


def main(argv=None):
    parser = argparse.ArgumentParser(description="生成发现索引（CSV/JSON）")
    parser.add_argument("--findings-dir", required=True, help="存放 F-*.md 的目录")
    parser.add_argument("--out-dir", required=True, help="索引输出目录")
    args = parser.parse_args(argv)

    src = os.path.abspath(args.findings_dir)
    if not os.path.isdir(src):
        print("错误：目录不存在：" + src, file=sys.stderr)
        return 2

    files = sorted(
        os.path.join(src, n) for n in os.listdir(src)
        if re.match(r"^F-.*\.md$", n) and os.path.isfile(os.path.join(src, n))
    )
    rows = [parse_finding(p) for p in files]

    out_dir = os.path.abspath(args.out_dir)
    os.makedirs(out_dir, exist_ok=True)
    fields = ["file", "scope_case_id", "title", "test_tier", "severity", "category", "status", "evidence_ids", "location", "confidence", "proof_level"]
    csv_path = os.path.join(out_dir, "findings-index.csv")
    json_path = os.path.join(out_dir, "findings-index.json")
    if os.path.exists(csv_path) or os.path.exists(json_path):
        print("错误：索引文件已存在，不覆盖；请使用新的输出目录", file=sys.stderr)
        return 3

    with open(csv_path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow({key: spreadsheet_safe(r.get(key, "")) for key in fields})

    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(rows, f, ensure_ascii=False, indent=2)

    print("count=%d" % len(rows))
    print(csv_path)
    print(json_path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
