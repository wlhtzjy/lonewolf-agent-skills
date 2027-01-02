#!/usr/bin/env python3
"""Check that a finished knowledge draft only *adds* theory markers to a frozen body.

Read-only, standard library only, no network. Exit code 0 = pass, 1 = fail, 2 = usage error.

Rules checked:
  * at most one "## 理论注释" section, placed before the trailing appendices;
  * trailing appendices (选题 / 线索 / 取舍) appear at most once each and in that order;
  * every inline marker "（[名称](#note-N)）" in the body has exactly one anchor
    '<a id="note-N"></a>' in the notes, in the same order, with no extras;
  * deleting the inline markers (and the notes / appendices) gives back the frozen body exactly.
"""
from __future__ import annotations

import argparse
import difflib
import re
import sys
from pathlib import Path

NOTES = re.compile(r"^## 理论注释[ \t]*$", re.M)
APPENDICES = [
    ("选题", re.compile(r"^## 可独立展开的选题[ \t]*$", re.M)),
    ("线索", re.compile(r"^## 待探索的线索[ \t]*$", re.M)),
    ("取舍", re.compile(r"^## 取舍说明[ \t]*$", re.M)),
]
MARKER = re.compile(r"（\[[^\]\n]+\]\(#(note-[A-Za-z0-9_-]+)\)）")
ANCHOR = re.compile(r"""<a\s+id=["'](note-[^"']+)["']\s*></a>""")


class CheckError(ValueError):
    pass


def _clean(text: str) -> str:
    return text.replace("\r\n", "\n").replace("\r", "\n").rstrip() + "\n"


def split_document(text: str) -> tuple[str, str]:
    """Return (body_with_markers, notes_section)."""
    starts = []
    for label, rx in APPENDICES:
        hits = list(rx.finditer(text))
        if len(hits) > 1:
            raise CheckError(f"附录「{label}」出现了 {len(hits)} 次")
        if hits:
            starts.append((hits[0].start(), label))
    order = [label for _, label in sorted(starts)]
    expected = [label for label, _ in APPENDICES if label in order]
    if order != expected:
        raise CheckError(f"附录顺序应为 {expected}，实际为 {order}")
    if starts:
        cut = min(pos for pos, _ in starts)
        if NOTES.search(text[cut:]):
            raise CheckError("理论注释必须放在所有附录之前")
        text = text[:cut]
    notes = list(NOTES.finditer(text))
    if len(notes) > 1:
        raise CheckError("出现了多个「## 理论注释」")
    if not notes:
        return _clean(text), ""
    return _clean(text[: notes[0].start()]), text[notes[0].start():]


def check(frozen: str, final: str) -> None:
    body, notes = split_document(_clean(final))
    used = [m.group(1) for m in MARKER.finditer(body)]
    declared = ANCHOR.findall(notes)
    if len(used) != len(set(used)):
        raise CheckError("正文中同一锚点被标注了不止一次")
    if len(declared) != len(set(declared)):
        raise CheckError("理论注释中有重复锚点")
    if used != declared:
        raise CheckError(
            "正文标注与注释锚点不一致："
            f"缺注释 {sorted(set(used) - set(declared))}，多余注释 {sorted(set(declared) - set(used))}，"
            f"正文顺序 {used}，注释顺序 {declared}"
        )
    if notes and not used:
        raise CheckError("有理论注释却没有任何正文标注")
    restored = _clean(MARKER.sub("", body))
    expected = _clean(frozen)
    if restored != expected:
        delta = "".join(
            difflib.unified_diff(
                expected.splitlines(True), restored.splitlines(True), "冻结正文", "去掉标注后的成稿"
            )
        )
        raise CheckError("去掉理论标注后与冻结正文不一致：\n" + delta)


def self_test() -> int:
    frozen = "# 题目\n\n判断一。\n\n判断二。\n"
    marked = (
        "# 题目\n\n判断一。（[甲理论](#note-1)）\n\n判断二。\n\n"
        "## 理论注释\n\n<a id=\"note-1\"></a>\n### 甲理论\n"
    )
    topics = "\n## 可独立展开的选题\n\n1. 某问题（R003）\n"
    leads = "\n## 待探索的线索\n\n1. 某线索；还缺原因（R005）\n"
    trade = "\n## 取舍说明\n\n本次没有需要说明的取舍\n"
    tails = ["", topics, leads, trade, topics + leads, topics + trade, leads + trade, topics + leads + trade]
    for head in (frozen, marked):
        for tail in tails:
            check(frozen, head + tail)
    bad = [
        marked.replace("判断二。", "判断二。顺手加的推导。"),
        marked + topics + topics,
        marked + leads + topics,
        marked + trade + leads,
        frozen + topics + "\n## 理论注释\n",
        marked.replace('id="note-1"', 'id="note-2"'),
        marked.replace("（[甲理论](#note-1)）", "（[甲理论](#note-1)）（[甲理论](#note-1)）"),
        frozen + "\n## 理论注释\n\n<a id=\"note-1\"></a>\n### 孤立注释\n",
        marked + "\n## 理论注释\n",
    ]
    for case in bad:
        try:
            check(frozen, case)
        except CheckError:
            continue
        raise AssertionError("自测未拦住应失败的样例：\n" + case)
    print("self-test passed")
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="理论覆盖校验（只读）")
    ap.add_argument("--baseline", type=Path, help="冻结正文文件")
    ap.add_argument("--final", type=Path, help="加了理论标注与附录的成稿文件")
    ap.add_argument("--self-test", action="store_true", help="运行内置自测")
    args = ap.parse_args(argv)
    if args.self_test:
        return self_test()
    if not args.baseline or not args.final:
        ap.print_usage(sys.stderr)
        print("需要同时提供 --baseline 与 --final", file=sys.stderr)
        return 2
    try:
        check(args.baseline.read_text(encoding="utf-8"), args.final.read_text(encoding="utf-8"))
    except (OSError, CheckError) as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 1
    print("PASS: 理论标注只做了追加，冻结正文未被改动，锚点一一对应")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
