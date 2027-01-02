#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""多模态稿件自检：六段完整性、机位表连续性、禁用词、双重否定、锚点字段。

用法:
    python3 prompt_lint.py <稿件.md> [--json] [--strict]
    python3 prompt_lint.py --help

退出码:
    0  通过（可能有 warning）
    1  有 error，不可交付
    2  文件读不了或不是文本

纯标准库，不联网。
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

SIX_BLOCKS = ["主体", "动作", "环境", "光线与质感", "镜头与画幅", "排除项"]
ANCHOR_FIELDS = ["主体", "风格", "场景", "构图", "动作", "文字位", "禁区"]

BANNED = [
    "masterpiece", "best quality", "ultra detailed", "hyperrealistic",
    "8k", "4k uhd", "高质量", "超高清", "极致细节", "电影级质感", "大师作品",
]
DOUBLE_NEG = [r"不要没有", r"不能没有", r"不可以不", r"不得不不"]
SHOT_ROW = re.compile(r"^\s*(\d+(?:\.\d+)?)\s*(?:[–\-—~至到])\s*(\d+(?:\.\d+)?)\s*s\b")
TOTAL = re.compile(r"总时长\s*[：:]\s*(\d+(?:\.\d+)?)\s*s")


def read_text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        return path.read_bytes().decode("utf-8", errors="replace")
    except OSError as exc:
        print(f"读不了文件：{path}（{exc.__class__.__name__}）", file=sys.stderr)
        raise SystemExit(2)


def check_six_blocks(lines: list[str]) -> tuple[list[dict], set[str]]:
    found = set()
    for line in lines:
        head = line.strip().lstrip("#-*0123456789. ").split("：")[0].split(":")[0].strip()
        for block in SIX_BLOCKS:
            if head == block or line.strip().startswith(block + "：") or line.strip().startswith(block + ":"):
                found.add(block)
    issues = []
    if not found:
        return issues, found
    missing = [b for b in SIX_BLOCKS if b not in found]
    if missing:
        issues.append({
            "level": "error", "code": "block_missing",
            "msg": "六段式缺段：" + "、".join(missing),
            "fix": "缺哪段补哪段；主体段给三处可观察特征，环境段数得出三样东西",
        })
    return issues, found


def check_shots(lines: list[str]) -> list[dict]:
    rows = []
    total = None
    for idx, line in enumerate(lines, 1):
        m = SHOT_ROW.match(line)
        if m:
            rows.append((idx, float(m.group(1)), float(m.group(2))))
        t = TOTAL.search(line)
        if t and total is None:
            total = float(t.group(1))
    issues: list[dict] = []
    if not rows:
        return issues
    if abs(rows[0][1]) > 1e-9:
        issues.append({
            "level": "error", "code": "shot_not_from_zero",
            "msg": f"机位表第一行从 {rows[0][1]}s 起（第 {rows[0][0]} 行），应从 0s 起",
            "fix": "第一镜起点写 0.0s，把空档并进第一镜或删掉",
        })
    for i, (idx, start, end) in enumerate(rows):
        if end <= start:
            issues.append({
                "level": "error", "code": "shot_non_positive",
                "msg": f"第 {idx} 行时长非正（{start}→{end}）",
                "fix": "秒数写成 起点 < 终点",
            })
        if i:
            prev = rows[i - 1]
            if abs(prev[2] - start) > 1e-6:
                issues.append({
                    "level": "error", "code": "shot_gap",
                    "msg": f"机位表第 {prev[0]} 行止 {prev[2]}s 与第 {idx} 行起 {start}s 不相接",
                    "fix": "后一镜起点等于前一镜终点，别留空档也别重叠",
                })
    last_end = rows[-1][2]
    if total is None:
        issues.append({
            "level": "warning", "code": "total_missing",
            "msg": f"没找到「总时长：<N>s」，机位表实际合计 {last_end}s",
            "fix": "补一行总时长，与机位表合计一致",
        })
    elif abs(last_end - total) > 1e-6:
        issues.append({
            "level": "error", "code": "total_mismatch",
            "msg": f"机位表合计 {last_end}s ≠ 总时长 {total}s",
            "fix": "改机位表或改总时长，二者必须相等",
        })
    return issues


def check_words(text: str) -> list[dict]:
    low = text.lower()
    issues = []
    for word in BANNED:
        if word.lower() in low:
            issues.append({
                "level": "warning", "code": "banned_word",
                "msg": f"出现低效词：{word}",
                "fix": "换成具体的光线、材质、镜头描述",
            })
    for pat in DOUBLE_NEG:
        if re.search(pat, text):
            issues.append({
                "level": "warning", "code": "double_negative",
                "msg": f"出现双重否定：{pat}",
                "fix": "改成正向名词清单，或挪进排除项",
            })
    return issues


def check_anchor(text: str) -> list[dict]:
    if "锚点" not in text:
        return []
    missing = [f for f in ANCHOR_FIELDS if f not in text]
    if not missing:
        return []
    return [{
        "level": "warning", "code": "anchor_field_missing",
        "msg": "锚点卡缺字段：" + "、".join(missing),
        "fix": "七字段缺一项就会在某个媒介上跑偏，补齐再出稿",
    }]


def lint(path: Path) -> dict:
    text = read_text(path)
    lines = text.splitlines()
    issues: list[dict] = []
    block_issues, found = check_six_blocks(lines)
    issues += block_issues
    issues += check_shots(lines)
    issues += check_words(text)
    issues += check_anchor(text)
    errors = [i for i in issues if i["level"] == "error"]
    warns = [i for i in issues if i["level"] == "warning"]
    return {
        "file": str(path),
        "lines": len(lines),
        "blocks_found": sorted(found),
        "issues": issues,
        "error": len(errors),
        "warning": len(warns),
        "verdict": "fail" if errors else ("pass_with_warning" if warns else "pass"),
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="多模态稿件自检（六段/机位/禁用词/锚点）")
    ap.add_argument("path", nargs="?", help="稿件文件（markdown 或纯文本）")
    ap.add_argument("--json", action="store_true", help="输出 JSON")
    ap.add_argument("--strict", action="store_true", help="warning 也算不通过")
    args = ap.parse_args(argv)
    if not args.path:
        ap.print_help()
        return 2
    target = Path(args.path)
    if not target.exists():
        print(f"找不到文件：{target}", file=sys.stderr)
        return 2
    report = lint(target)
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print(f"文件：{report['file']}（{report['lines']} 行）")
        print(f"识别到的段：{'、'.join(report['blocks_found']) or '无'}")
        for issue in report["issues"]:
            mark = "ERROR" if issue["level"] == "error" else "WARN "
            print(f"  [{mark}] {issue['msg']}")
            print(f"         改法：{issue['fix']}")
        print(f"结论：{report['verdict']}（error {report['error']} / warning {report['warning']}）")
    if report["error"]:
        return 1
    if args.strict and report["warning"]:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
