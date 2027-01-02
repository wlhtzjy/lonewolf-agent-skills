#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""技能健康度看板：体积、入口预算、引用完整性、版本一致性。

用法:
    python3 budget_board.py <技能根目录> [--json] [--limit-entry 120] [--limit-hard 500]

退出码:
    0  无硬项问题（可能有偏差项）
    1  有硬项问题
    2  路径无效

纯标准库，只读，不联网。
"""
from __future__ import annotations

import argparse
import ast
import json
import re
import sys
from pathlib import Path

MEDIA_EXT = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".bmp", ".mp4", ".mov",
             ".wav", ".mp3", ".m4a", ".zip", ".7z", ".tar", ".gz", ".pdf"}
REF_LINK = re.compile(r"references/([A-Za-z0-9_\-./]+\.md)")
VERSION_LINE = re.compile(r"^\s*version:\s*[\"']?([^\"'\n]+)", re.M)
NAME_LINE = re.compile(r"^name:\s*[\"']?([^\"'\n]+)", re.M)
CHANGELOG_VER = re.compile(r"^##\s*([0-9][0-9A-Za-z.\-]*)", re.M)


NET_PREFIXES = ("urllib.request", "urllib.error", "http.client", "socket", "ssl",
                "requests", "httpx", "aiohttp", "ftplib", "smtplib", "telnetlib",
                "xmlrpc", "asyncio.streams")


def network_modules(source: str) -> list[str]:
    """用 AST 取导入模块，避免把说明文字里的字面量误判成调用。"""
    try:
        tree = ast.parse(source)
    except SyntaxError:
        return []
    found: list[str] = []
    for node in ast.walk(tree):
        mods: list[str] = []
        if isinstance(node, ast.Import):
            mods = [a.name for a in node.names]
        elif isinstance(node, ast.ImportFrom):
            base = node.module or ""
            mods = [base] + [f"{base}.{a.name}" for a in node.names]
        for m in mods:
            if any(m == p or m.startswith(p + ".") for p in NET_PREFIXES):
                found.append(m)
    return sorted(set(found))


def token_est(text: str) -> int:
    cjk = sum(1 for ch in text if "\u4e00" <= ch <= "\u9fff")
    other = len(text) - cjk
    return int(cjk / 1.5 + other / 4)


def scan_skill(skill: Path, limit_entry: int, limit_hard: int) -> dict:
    entry = skill / "SKILL.md"
    rec: dict = {
        "dir": skill.name,
        "name": None,
        "version": None,
        "entry_lines": 0,
        "entry_bytes": 0,
        "entry_tokens": 0,
        "refs": 0,
        "ref_max_lines": 0,
        "scripts": 0,
        "script_lines": 0,
        "total_bytes": 0,
        "media_bytes": 0,
        "issues": [],
    }

    def add(level: str, code: str, msg: str) -> None:
        rec["issues"].append({"level": level, "code": code, "msg": msg})

    if not entry.exists():
        add("error", "entry_missing", "缺 SKILL.md")
        return rec

    text = entry.read_text(encoding="utf-8", errors="replace")
    rec["entry_lines"] = len(text.splitlines())
    rec["entry_bytes"] = len(text.encode("utf-8"))
    rec["entry_tokens"] = token_est(text)
    m = NAME_LINE.search(text)
    rec["name"] = m.group(1).strip() if m else None
    m = VERSION_LINE.search(text)
    rec["version"] = m.group(1).strip() if m else None

    if rec["name"] != skill.name:
        add("error", "name_dir_mismatch",
            f"name={rec['name']} 与目录 {skill.name} 不一致")
    if not rec["version"]:
        add("warning", "version_missing", "未登记 metadata.version")

    if rec["entry_lines"] > limit_hard:
        add("error", "entry_over_hard",
            f"入口 {rec['entry_lines']} 行 > 硬上限 {limit_hard}")
    elif rec["entry_lines"] > limit_entry:
        add("dev", "entry_over_budget",
            f"入口 {rec['entry_lines']} 行 > 建议 {limit_entry}")

    refs = sorted(p for p in (skill / "references").rglob("*.md")) if (skill / "references").is_dir() else []
    rec["refs"] = len(refs)
    if refs:
        rec["ref_max_lines"] = max(len(p.read_text(encoding="utf-8", errors="replace").splitlines()) for p in refs)
        if rec["ref_max_lines"] > 250:
            add("dev", "ref_too_thick", f"单份 references 最大 {rec['ref_max_lines']} 行 > 250，按主题拆")

    for link in sorted(set(REF_LINK.findall(text))):
        if not (skill / "references" / link).exists():
            add("error", "ref_link_missing", f"入口引用的 references/{link} 不存在")

    scripts = sorted((skill / "scripts").glob("*.py")) if (skill / "scripts").is_dir() else []
    rec["scripts"] = len(scripts)
    for s in scripts:
        body = s.read_text(encoding="utf-8", errors="replace")
        rec["script_lines"] += len(body.splitlines())
        for mod in network_modules(body):
            add("error", "network_call", f"{s.name} 导入网络模块 {mod}")

    for p in skill.rglob("*"):
        if not p.is_file():
            continue
        size = p.stat().st_size
        rec["total_bytes"] += size
        if p.suffix.lower() in MEDIA_EXT:
            rec["media_bytes"] += size

    if rec["total_bytes"] > 2 * 1024 * 1024:
        add("dev", "package_too_big", f"包 {rec['total_bytes']} B > 2 MB")
    if rec["media_bytes"] > 512 * 1024:
        add("dev", "media_heavy", f"媒体/二进制 {rec['media_bytes']} B 偏大")

    cl = skill / "CHANGELOG.md"
    if cl.exists():
        m = CHANGELOG_VER.search(cl.read_text(encoding="utf-8", errors="replace"))
        if m and rec["version"] and m.group(1).strip() != rec["version"]:
            add("error", "version_changelog_mismatch",
                f"入口 {rec['version']} 与 CHANGELOG 首条 {m.group(1).strip()} 不一致")
    else:
        add("dev", "changelog_missing", "无 CHANGELOG.md")
    return rec


def collect(root: Path, limit_entry: int, limit_hard: int) -> list[dict]:
    skills = [p for p in sorted(root.iterdir())
              if p.is_dir() and (p / "SKILL.md").exists()]
    return [scan_skill(p, limit_entry, limit_hard) for p in skills]


def verdict(recs: list[dict]) -> tuple[str, int, int, int]:
    e = sum(1 for r in recs for i in r["issues"] if i["level"] == "error")
    w = sum(1 for r in recs for i in r["issues"] if i["level"] == "dev")
    v = "不通过" if e else ("有偏差" if w else "通过")
    return v, e, w, len(recs)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="技能健康度看板（体积/入口/引用/版本）")
    ap.add_argument("root", help="技能根目录（其下每个子目录一个技能）")
    ap.add_argument("--json", action="store_true", help="输出 JSON")
    ap.add_argument("--limit-entry", type=int, default=120, help="入口建议行数上限，默认 120")
    ap.add_argument("--limit-hard", type=int, default=500, help="入口硬上限，默认 500")
    args = ap.parse_args(argv)

    root = Path(args.root)
    if not root.is_dir():
        print(f"不是目录：{root}", file=sys.stderr)
        return 2
    recs = collect(root, args.limit_entry, args.limit_hard)
    if not recs:
        print(f"在 {root} 下没找到含 SKILL.md 的技能目录", file=sys.stderr)
        return 2
    v, e, w, n = verdict(recs)
    if args.json:
        print(json.dumps({"root": str(root), "verdict": v, "skills": recs,
                          "error": e, "deviation": w}, ensure_ascii=False, indent=2))
    else:
        print(f"{'技能':38} {'版本':9} {'入口行':>6} {'tok':>6} {'refs':>5} {'脚本':>5} {'总KB':>7} {'媒体KB':>7}")
        for r in recs:
            print(f"{r['dir'][:38]:38} {str(r['version'] or '-'):9} {r['entry_lines']:>6} "
                  f"{r['entry_tokens']:>6} {r['refs']:>5} {r['scripts']:>5} "
                  f"{r['total_bytes']/1024:>7.0f} {r['media_bytes']/1024:>7.0f}")
        print(f"\n技能 {n} 个 · error {e} · 偏差 {w} · 结论：{v}")
        for r in recs:
            for i in r["issues"]:
                tag = "ERROR" if i["level"] == "error" else "DEV  "
                print(f"  [{tag}] {r['dir']}：{i['msg']}")
    return 1 if e else 0


if __name__ == "__main__":
    raise SystemExit(main())
