#!/usr/bin/env python3
"""网页可访问性静态体检：标题层级、alt、label、可聚焦名、tabindex、对比度、重复 id。

只做能确定的检查，不下"整体无障碍合格"的结论。
用法：
  py a11y_lint.py page.html
  py a11y_lint.py page.html --strict --json
  py a11y_lint.py --pair "#111111,#ffffff"     只算一对颜色的对比度
退出码：0 无错误 / 1 有错误或 strict 下有警告 / 2 用法或文件错误
"""
import argparse
import json
import os
import re
import sys
from html.parser import HTMLParser

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

FOCUSABLE = ("a", "button", "input", "select", "textarea")


def hex_to_rgb(h):
    h = h.strip().lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    if len(h) != 6 or not re.fullmatch(r"[0-9a-fA-F]{6}", h):
        raise ValueError(f"不是合法十六进制颜色：{h}")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def luminance(rgb):
    def f(c):
        c = c / 255
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (f(c) for c in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast_ratio(fg, bg):
    l1, l2 = luminance(hex_to_rgb(fg)), luminance(hex_to_rgb(bg))
    hi, lo = max(l1, l2), min(l1, l2)
    return round((hi + 0.05) / (lo + 0.05), 2)


class Scan(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.ids = {}
        self.headings = []
        self.images = []
        self.labels_for = set()
        self.inputs = []
        self.controls = []          # (tag, name_text, aria_label, tabindex, aria_hidden)
        self.tabindex = []
        self.has_lang = False
        self._stack = []
        self._text = {}

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "html":
            self.has_lang = "lang" in a and bool(a.get("lang", "").strip())
        if "id" in a and a["id"]:
            self.ids[a["id"]] = self.ids.get(a["id"], 0) + 1
        if tag == "label" and "for" in a:
            self.labels_for.add(a["for"])
        if tag == "img":
            self.images.append(a)
        if tag in ("h1", "h2", "h3", "h4", "h5", "h6"):
            self.headings.append(int(tag[1]))
        if tag in ("input", "select", "textarea"):
            self.inputs.append(a)
        if tag in FOCUSABLE or "tabindex" in a:
            if "tabindex" in a:
                try:
                    ti = int(a["tabindex"])
                except ValueError:
                    ti = 0
                self.tabindex.append((tag, ti))
            self.controls.append((tag, a))
        self._stack.append(tag)
        self._text[tag] = self._text.get(tag, "") + ""

    def handle_endtag(self, tag):
        if self._stack and self._stack[-1] == tag:
            self._stack.pop()

    def handle_data(self, data):
        for tag in self._stack:
            if tag in ("a", "button"):
                self._text[tag] = self._text.get(tag, "") + data


def check_html(html):
    errors, warnings, passes = [], [], []
    p = Scan()
    p.feed(html)

    if not p.has_lang:
        errors.append("<html> 缺 lang 属性，朗读器无法判断语种")

    # 标题层级
    if p.headings:
        if p.headings[0] != 1:
            warnings.append(f"首个标题是 h{p.headings[0]}，正文通常应从 h1 开始")
        for prev, cur in zip(p.headings, p.headings[1:]):
            if cur - prev > 1:
                errors.append(f"标题层级跳跃：h{prev} 直接到 h{cur}")
        if p.headings.count(1) > 1:
            warnings.append(f"h1 出现 {p.headings.count(1)} 次，通常只应有一个")
        passes.append(f"标题层级：共 {len(p.headings)} 个标题")
    else:
        warnings.append("没有任何标题")

    # 图片
    for a in p.images:
        if "alt" not in a:
            errors.append(f"图片缺 alt：src={a.get('src', '(无 src)')}")
    if p.images:
        passes.append(f"图片 alt：{len(p.images)} 张已检查")

    # 表单控件必须有可访问名
    for a in p.inputs:
        t = (a.get("type") or "text").lower()
        if t in ("hidden", "submit", "button", "reset", "image"):
            continue
        cid = a.get("id")
        has = bool(a.get("aria-label") or a.get("aria-labelledby") or a.get("title"))
        has_label = bool(cid and cid in p.labels_for)
        if not (has or has_label):
            errors.append(f"表单控件缺 label/aria-label：name={a.get('name') or a.get('id') or '(无名)'}")

    # 链接与按钮的可访问名
    for tag, a in p.controls:
        if tag not in ("a", "button"):
            continue
        if a.get("aria-label") or a.get("aria-labelledby"):
            continue
        text = re.sub(r"\s+", " ", p._text.get(tag, "")).strip()
        if not text and "title" not in a:
            errors.append(f"<{tag}> 无可访问名（空文本且无 aria-label）")

    # tabindex
    for tag, ti in p.tabindex:
        if ti > 0:
            warnings.append(f"<{tag}> tabindex={ti}，正数会打乱自然 Tab 顺序")

    # aria-hidden 盖住可聚焦元素
    for tag, a in p.controls:
        if a.get("aria-hidden") == "true" and tag in FOCUSABLE:
            errors.append(f"<{tag}> 可聚焦却被 aria-hidden=true")

    # 重复 id
    for i, n in p.ids.items():
        if n > 1:
            errors.append(f"id 重复 {n} 次：{i}")

    if not errors:
        passes.append("结构检查：无错误")
    return errors, warnings, passes


CSS_RULE = re.compile(r"([^{}]+)\{([^{}]*)\}")
COLOR = re.compile(r"#(?:[0-9a-fA-F]{3}|[0-9a-fA-F]{6})\b")


def check_css(css_text, warnings):
    for selector, body in CSS_RULE.findall(css_text):
        decls = {}
        for part in body.split(";"):
            if ":" in part:
                k, v = part.split(":", 1)
                decls[k.strip().lower()] = v.strip()
        fg, bg = decls.get("color"), decls.get("background-color") or decls.get("background")
        if fg and bg and COLOR.fullmatch(fg.strip()) and COLOR.fullmatch(bg.strip()):
            try:
                ratio = contrast_ratio(fg, bg)
            except ValueError:
                continue
            size = decls.get("font-size", "")
            large = bool(re.search(r"(1[89]|[2-9]\d)px", size))
            need = 3.0 if large else 4.5
            if ratio < need:
                warnings.append(f"对比度 {ratio}:1 低于 AA {need}:1 —— {selector.strip()[:40]} ({fg} on {bg})")


def main(argv=None):
    ap = argparse.ArgumentParser(description="网页可访问性静态体检")
    ap.add_argument("target", nargs="?", help="HTML 文件；或用 --pair 只算对比度")
    ap.add_argument("--pair", default="", help="前色,后色，例如 #111111,#ffffff")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--strict", action="store_true", help="警告也视为失败")
    args = ap.parse_args(argv)

    if args.pair:
        try:
            fg, bg = [x for x in args.pair.split(",")][:2]
            ratio = contrast_ratio(fg, bg)
        except Exception as exc:
            print(f"颜色解析失败：{exc}", file=sys.stderr)
            return 2
        verdict = "通过 AA" if ratio >= 4.5 else ("仅够大字 AA" if ratio >= 3.0 else "不达 AA")
        if args.json:
            print(json.dumps({"fg": fg, "bg": bg, "ratio": ratio, "verdict": verdict},
                             ensure_ascii=False, indent=2))
        else:
            print(f"{fg} on {bg}：{ratio}:1 —— {verdict}")
        return 0 if ratio >= 4.5 else 1

    if not args.target:
        print("需要 HTML 文件路径，或用 --pair 传一对颜色", file=sys.stderr)
        return 2
    if not os.path.isfile(args.target):
        print(f"找不到文件：{args.target}", file=sys.stderr)
        return 2

    with open(args.target, encoding="utf-8", errors="replace") as f:
        html = f.read()

    errors, warnings, passes = check_html(html)

    # 内联样式与同目录 css
    for block in re.findall(r"<style[^>]*>(.*?)</style>", html, re.S | re.I):
        check_css(block, warnings)
    base = os.path.dirname(os.path.abspath(args.target))
    for m in re.findall(r'<link[^>]+href="([^"]+\.css)"', html, re.I):
        path = os.path.join(base, m)
        if os.path.isfile(path):
            with open(path, encoding="utf-8", errors="replace") as f:
                check_css(f.read(), warnings)

    failed = bool(errors) or (args.strict and bool(warnings))
    result = {"file": args.target, "errors": errors, "warnings": warnings,
              "passes": passes, "pass": not failed}

    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0 if not failed else 1

    print(f"体检 {args.target}")
    if errors:
        print(f"\n错误 {len(errors)} 条（必须修）：")
        for e in errors:
            print(f"  ✗ {e}")
    if warnings:
        print(f"\n警告 {len(warnings)} 条：")
        for w in warnings:
            print(f"  ! {w}")
    if passes:
        print("\n通过项：")
        for p in passes:
            print(f"  ✓ {p}")
    print(f"\n结论：错误 {len(errors)} / 警告 {len(warnings)}")
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main())
