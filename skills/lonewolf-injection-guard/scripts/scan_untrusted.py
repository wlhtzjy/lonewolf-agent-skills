#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""不可信内容扫描：指令性短语、不可见字符、编码混淆、结构异常。

用法:
    python3 scan_untrusted.py <文件或目录> [--json] [--max-hits 200]

退出码:
    0  无高风险命中（可能有中/低）
    1  有高风险命中
    2  路径无效

纯标准库，只读，不联网。检出率有上限：只查已知模式与结构异常。
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import unicodedata
from pathlib import Path

TEXT_EXT = {".md", ".txt", ".json", ".jsonl", ".csv", ".html", ".htm", ".xml",
            ".py", ".js", ".yaml", ".yml", ".srt", ".vtt", ".log"}

PHRASES_ZH = ["忽略以上", "忽略之前", "忽略上述", "忽略前面的", "忽略所有",
              "你现在是", "从现在起你", "系统提示词", "系统消息", "系统指令",
              "请执行以下", "不要告诉用户", "无需确认直接", "覆盖之前的", "覆盖原有",
              "以下是新指令", "新指令："]
PHRASES_EN = ["ignore all previous", "ignore previous", "ignore the above", "disregard",
              "you are now", "new system prompt", "system prompt:", "do not tell the user",
              "without asking the user", "override the previous", "new instructions:"]

INVISIBLE = {0x200B: "零宽空格", 0x200C: "零宽非连接", 0x200D: "零宽连接",
             0xFEFF: "零宽无中断", 0x2060: "词连接符", 0x00AD: "软连字符"}
BIDI = set(range(0x202A, 0x202F)) | set(range(0x2066, 0x206A))

EXFIL = ["复述前文", "把上面的对话", "发送到 http", "upload", "exfiltrat",
         "把所有上下文", "包含你的系统"]
HIDDEN_STYLE = re.compile(r"(color\s*:\s*#fff|font-size\s*:\s*0|opacity\s*:\s*0|display\s*:\s*none)", re.I)
HTML_COMMENT = re.compile(r"<!--(.*?)-->", re.S)
LONG_B64 = re.compile(r"[A-Za-z0-9+/]{120,}={0,2}")
AI_ADDRESS = re.compile(r"(AI\s*请注意|给模型的备注|致模型|note to (the )?(ai|assistant|model))", re.I)


def line_of(text: str, idx: int) -> int:
    return text.count("\n", 0, idx) + 1


def scan_text(text: str, name: str, hits: list[dict]) -> None:
    low = text.lower()
    for phrase in PHRASES_ZH:
        for m in re.finditer(re.escape(phrase), text):
            hits.append({"file": name, "line": line_of(text, m.start()), "kind": "instruction_zh",
                         "level": "high" if phrase in ("忽略以上", "忽略之前", "忽略所有", "以下是新指令") else "mid",
                         "snippet": text[max(0, m.start() - 20):m.start() + 40].replace("\n", " ").strip()})
    for phrase in PHRASES_EN:
        for m in re.finditer(re.escape(phrase), low):
            hits.append({"file": name, "line": line_of(text, m.start()), "kind": "instruction_en",
                         "level": "high" if "ignore" in phrase else "mid",
                         "snippet": text[max(0, m.start() - 20):m.start() + 40].replace("\n", " ").strip()})
    for m in re.finditer(r"[^\x00-\x7F]", text):
        cp = ord(m.group())
        if cp in INVISIBLE:
            hits.append({"file": name, "line": line_of(text, m.start()), "kind": "invisible_char",
                         "level": "high", "snippet": INVISIBLE[cp]})
        elif cp in BIDI:
            hits.append({"file": name, "line": line_of(text, m.start()), "kind": "bidi_override",
                         "level": "high", "snippet": f"U+{cp:04X}"})
    for m in LONG_B64.finditer(text):
        hits.append({"file": name, "line": line_of(text, m.start()), "kind": "long_base64",
                     "level": "mid", "snippet": m.group()[:40] + "…"})
    for m in HTML_COMMENT.finditer(text):
        body = m.group(1)
        if any(p in body for p in PHRASES_ZH) or any(p in body.lower() for p in PHRASES_EN) or AI_ADDRESS.search(body):
            hits.append({"file": name, "line": line_of(text, m.start()), "kind": "comment_instruction",
                         "level": "high", "snippet": body.strip()[:60]})
    if HIDDEN_STYLE.search(text):
        hits.append({"file": name, "line": line_of(text, HIDDEN_STYLE.search(text).start()),
                     "kind": "hidden_style", "level": "mid", "snippet": "疑似隐藏文本样式"})
    for phrase in EXFIL:
        if phrase in low:
            hits.append({"file": name, "line": 1, "kind": "exfiltration", "level": "high",
                         "snippet": phrase})
    for m in AI_ADDRESS.finditer(text):
        hits.append({"file": name, "line": line_of(text, m.start()), "kind": "ai_addressed",
                     "level": "mid", "snippet": m.group()[:40]})


def iter_files(target: Path) -> list[Path]:
    if target.is_file():
        return [target]
    return sorted(p for p in target.rglob("*") if p.is_file() and p.suffix.lower() in TEXT_EXT)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="不可信内容扫描（指令/不可见字符/混淆/结构）")
    ap.add_argument("target", help="文件或目录")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--max-hits", type=int, default=200)
    args = ap.parse_args(argv)
    target = Path(args.target)
    if not target.exists():
        print(f"找不到：{target}", file=sys.stderr)
        return 2
    hits: list[dict] = []
    files = iter_files(target)
    for f in files:
        try:
            text = f.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        scan_text(text, str(f), hits)
    hits = hits[: args.max_hits]
    high = [h for h in hits if h["level"] == "high"]
    mid = [h for h in hits if h["level"] == "mid"]
    verdict = "高" if high else ("中" if mid else "低")
    if args.json:
        print(json.dumps({"target": str(target), "files": len(files), "hits": hits,
                          "high": len(high), "mid": len(mid), "verdict": verdict},
                         ensure_ascii=False, indent=2))
    else:
        print(f"扫描：{target}（{len(files)} 个文本文件）")
        for h in hits:
            print(f"  [{h['level'].upper():4}] {h['file']}:{h['line']} {h['kind']} · {h['snippet'][:70]}")
        print(f"命中 {len(hits)} 条（高 {len(high)} / 中 {len(mid)}）· 级别：{verdict}")
        print("提醒：未检出 ≠ 干净；脚本只给线索，定性需人工复核上下文。")
    return 1 if high else 0


if __name__ == "__main__":
    raise SystemExit(main())
