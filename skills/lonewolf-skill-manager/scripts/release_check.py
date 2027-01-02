#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""release_check.py — 发行 zip 结构门（纯标准库，零第三方依赖）

盘点脚本只核对目录内的 SKILL.md 与 name 一致性，不核对 zip 发行形态；
本脚本补上发行结构断言，防止"修好的包下一次手工打包又退化"。

用法：
    python release_check.py <skill.zip> [<skill2.zip> ...]

检查项（任一失败即该 zip 不通过）：
  R1 zip 可读且非空
  R2 顶层唯一目录，且目录名 == SKILL.md frontmatter 的 name
  R3 所有条目都在该顶层目录之下（无平铺文件、无 __MACOSX/临时文件）
  R4 顶层目录内含 SKILL.md，frontmatter 含 name/description/metadata.version
  R5 压缩包文件名含 -v<version>，且与 metadata.version 一致
  R6 条目时间戳规范化（不得为 1980-01-01 的 DOS 默认值）
  R7 无符号链接条目、无绝对路径/穿越路径条目

许可协议不作为检查项（本系列不以许可评判）；README/CHANGELOG 缺失记提示不阻断。

退出码：0 = 全部通过；1 = 存在不通过项；2 = 用法错误。
输出：每个 zip 一行汇总 + 逐项事实（JSON 行），供台账留档。
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import zipfile
from pathlib import Path

FRONTMATTER_RE = re.compile(r"\A---[ \t]*\r?\n(.*?)\r?\n---[ \t]*(?:\r?\n|$)", re.DOTALL)
JUNK_PARTS = {"__MACOSX", ".DS_Store", "Thumbs.db", ".git"}
DOS_DEFAULT = (1980, 1, 1, 0, 0, 0)


def parse_frontmatter(text: str) -> dict:
    m = FRONTMATTER_RE.match(text.lstrip("\ufeff"))
    if not m:
        return {}
    data: dict = {}
    current = None
    for raw in m.group(1).splitlines():
        stripped = raw.strip()
        if not stripped or stripped.startswith("#") or ":" not in stripped:
            continue
        indent = len(raw) - len(raw.lstrip(" "))
        key, _, value = stripped.partition(":")
        key, value = key.strip(), value.strip().strip("'\"")
        if indent == 0:
            if value == "":
                data[key] = {}
                current = key
            else:
                data[key] = value
                current = None
        elif indent >= 2 and current is not None and isinstance(data.get(current), dict):
            data[current][key] = value
    return data


def check_zip(path: Path) -> dict:
    findings: list[dict] = []

    def add(ok: bool, code: str, detail: str):
        findings.append({"ok": ok, "code": code, "detail": detail})

    if not path.is_file():
        add(False, "R1", f"文件不存在: {path.name}")
        return {"zip": path.name, "ok": False, "findings": findings}
    try:
        zf = zipfile.ZipFile(path)
    except (zipfile.BadZipFile, OSError) as e:
        add(False, "R1", f"zip 不可读: {e}")
        return {"zip": path.name, "ok": False, "findings": findings}
    with zf:
        names = zf.namelist()
        if not names:
            add(False, "R1", "zip 为空")
            return {"zip": path.name, "ok": False, "findings": findings}
        add(True, "R1", f"zip 可读，{len(names)} 个条目")

        tops = {n.split("/", 1)[0] for n in names}
        flat = [n for n in names if "/" not in n.rstrip("/")]
        junk = [n for n in names if any(p in JUNK_PARTS for p in n.split("/"))]
        bad_paths = [n for n in names if n.startswith("/") or ".." in n.split("/") or re.match(r"^[A-Za-z]:", n)]
        symlinks = [i.filename for i in zf.infolist() if (i.external_attr >> 16) & 0o170000 == 0o120000]

        skill_md_entry = None
        fm: dict = {}
        if len(tops) == 1 and not flat:
            top = next(iter(tops))
            candidate = f"{top}/SKILL.md"
            if candidate in names:
                skill_md_entry = candidate
                try:
                    fm = parse_frontmatter(zf.read(candidate).decode("utf-8", errors="replace"))
                except (OSError, KeyError):
                    fm = {}
        name = fm.get("name") if isinstance(fm.get("name"), str) else None
        meta = fm.get("metadata") if isinstance(fm.get("metadata"), dict) else {}
        version = str(meta.get("version", "")).strip()

        if len(tops) == 1 and not flat and name and next(iter(tops)) == name:
            add(True, "R2", f"顶层唯一目录 {name}/ 与 frontmatter name 一致")
        else:
            add(False, "R2", f"顶层结构不符：tops={sorted(tops)} 平铺={flat[:3]} name={name!r}")
        add(not junk and not bad_paths, "R3",
            "无临时/越界条目" if not junk and not bad_paths else f"junk={junk[:3]} bad_paths={bad_paths[:3]}")
        if skill_md_entry and name and isinstance(fm.get("description"), str) and fm["description"].strip() and version:
            add(True, "R4", f"SKILL.md 齐备，version={version}")
        else:
            add(False, "R4", f"SKILL.md 或必填字段缺失（entry={skill_md_entry!r}, version={version!r}）")
        if version and f"-v{version}" in path.stem:
            add(True, "R5", f"文件名含 -v{version}")
        else:
            add(False, "R5", f"文件名 {path.name!r} 与 version={version!r} 不匹配（须含 -v<version>）")
        dos = [i.filename for i in zf.infolist() if i.date_time == DOS_DEFAULT]
        add(not dos, "R6", "时间戳已规范化" if not dos else f"{len(dos)} 个条目为 1980-01-01 默认时间戳")
        add(not symlinks, "R7", "无符号链接条目" if not symlinks else f"符号链接条目: {symlinks[:3]}")

        for soft in ("README.md", "CHANGELOG.md"):
            if skill_md_entry and f"{next(iter(tops))}/{soft}" not in names:
                findings.append({"ok": True, "code": "NOTE", "detail": f"建议补充 {soft}（不阻断）"})

    ok = all(f["ok"] for f in findings)
    return {"zip": path.name, "ok": ok, "findings": findings}


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="release_check.py",
                                     description="发行 zip 结构门：顶层目录、必填字段、文件名版本、时间戳、临时文件")
    parser.add_argument("zips", nargs="+", metavar="skill.zip", help="待检查的发行 zip（可多个）")
    args = parser.parse_args(argv)
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    results = [check_zip(Path(z)) for z in args.zips]
    for r in results:
        print(json.dumps(r, ensure_ascii=False))
    bad = sum(1 for r in results if not r["ok"])
    print(f"发行结构检查：{len(results)} 个 zip；通过 {len(results) - bad}，不通过 {bad}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
