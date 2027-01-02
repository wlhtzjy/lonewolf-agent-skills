#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""engine_source_check.py — 外部引擎原址与版本门（纯标准库）

技能包开源/更新上传前必过：凡技能调用外部引擎（二进制/服务/模型运行时），
包内必须注明原始下载地址与实测版本，保证拿到包的智能体能自行下载使用。

检查（对每个技能目录或 zip）：
  E1 已知外部引擎被提及（调用语境）时，包内须有其官方原址 URL
  E2 同上，包内须有版本号（vX.Y 或 X.Y.Z 形式，紧邻引擎名或在获取节内）
  E3 引用 tools/ 或 engines/ 本地路径的文件，须在同文件内含 https 原址与版本
无外部引擎的技能直接通过。退出码 0 全过 / 1 有缺 / 2 用法错误。
"""
from __future__ import annotations
import argparse, json, re, sys, zipfile
from pathlib import Path

# 引擎名 -> 官方原址域名片段（任一命中即算注明原址）
ENGINES = {
    "bob": ["github.com/bndrwe/bob"],
    "obscura": ["github.com/h4ckf0r0day/obscura"],
    "kitesurf": ["github.com/cloudflare/kitesurf", "kitesurf.dev"],
    "skillspector": ["github.com/nvidia/skillspector"],
    "hyperframes": ["github.com/heygen-com/hyperframes"],
    "filmcraft": ["github.com/storytold/filmcraft"],
    "ffmpeg": ["ffmpeg.org"],
    "yt-dlp": ["github.com/yt-dlp/yt-dlp"],
    "whisperx": ["github.com/m-bain/whisperx"],
    "blender": ["blender.org"],
}
VERSION_RE = re.compile(r"(?:v|版本[:：]?\s*|version\s*)?\d+\.\d+(?:\.\d+)?", re.I)
CALL_RE = re.compile(r"(tools/|engines/|\.venv/bin/|二进制|引擎|调用|运行|执行|命令)", re.I)

def read_pack(path: Path) -> dict[str, str]:
    files = {}
    if path.is_dir():
        for p in path.rglob("*"):
            if p.is_file() and p.suffix.lower() in {".md", ".py", ".txt", ".json", ".yaml", ".yml"}:
                if "__pycache__" in p.parts or p.name=="engine_source_check.py": continue
                files[str(p.relative_to(path))] = p.read_text(encoding="utf-8", errors="replace")
    elif path.suffix == ".zip":
        with zipfile.ZipFile(path) as zf:
            for n in zf.namelist():
                if Path(n).suffix.lower() in {".md", ".py", ".txt", ".json", ".yaml", ".yml"}:
                    files[n] = zf.read(n).decode("utf-8", errors="replace")
    return files

def check(path: Path) -> dict:
    files = read_pack(path)
    whole = "\n".join(files.values()).lower()
    findings = []
    for engine, urls in ENGINES.items():
        # 提及且在调用语境文件内
        mention_files = [f for f, t in files.items()
                         if re.search(rf"(?<![a-z]){re.escape(engine)}(?![a-z])", t, re.I) and CALL_RE.search(t)]
        if not mention_files:
            continue
        has_url = any(u in whole for u in urls)
        # 版本：引擎名附近 200 字内有版本号，或获取节含版本
        has_ver = False
        for t in files.values():
            for m in re.finditer(re.escape(engine), t, re.I):
                window = t[max(0, m.start()-200): m.end()+300]
                if VERSION_RE.search(window):
                    has_ver = True; break
            if has_ver: break
        findings.append({"engine": engine, "files": mention_files[:3],
                         "source_url": has_url, "version": has_ver,
                         "ok": has_url and has_ver})
    # E3 本地路径引用文件自带原址+版本
    for f, t in files.items():
        if re.search(r"(tools/|engines/)[a-z0-9_.-]+/", t) and "https://" not in t:
            findings.append({"engine": f"E3:{f}", "files": [f],
                             "source_url": False, "version": False, "ok": False})
    # E4 本地环境泄漏：绝对路径/原作者工作区路径
    for f, txt in files.items():
        if f.startswith("tests/"): continue
        if re.search(r"~/workspace|/home/[a-z]|(?<![A-Za-z])[A-Za-z]:\\\\", txt):
            findings.append({"engine": f"E4:{f}", "files": [f],
                             "source_url": False, "version": False, "ok": False})
    # E5 环境自补全节存在
    if "环境自补全" not in "\n".join(files.values()):
        findings.append({"engine": "E5:缺环境自补全节", "files": [],
                         "source_url": False, "version": False, "ok": False})
    return {"pack": path.name, "ok": all(f["ok"] for f in findings), "engines": findings}

def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="外部引擎原址与版本门")
    ap.add_argument("packs", nargs="+", help="技能目录或 zip（可多个）")
    args = ap.parse_args(argv)
    try: sys.stdout.reconfigure(encoding="utf-8")
    except Exception: pass
    results = [check(Path(p)) for p in args.packs]
    for r in results:
        print(json.dumps(r, ensure_ascii=False))
    bad = [r for r in results if not r["ok"]]
    print(f"引擎原址检查：{len(results)} 个包；通过 {len(results)-len(bad)}，不通过 {len(bad)}")
    return 1 if bad else 0

if __name__ == "__main__":
    sys.exit(main())
