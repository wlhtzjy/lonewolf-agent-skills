#!/usr/bin/env python3
"""设计令牌生成：色阶、字号阶梯、间距，自带 AA 对比度自检。

用法：
  py design_tokens.py --brand "#2563eb"
  py design_tokens.py --brand "#7c3aed" --ratio 1.25 --base 16 --name violet --out tokens.css
  py design_tokens.py --brand "#2563eb" --json
退出码：0 生成成功（有对比度告警仍为 0）/ 2 参数错误
"""
import argparse
import json
import re
import sys

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

STEPS = [50, 100, 200, 300, 400, 500, 600, 700, 800, 900]
GAMMA_TARGET = {50: 0.95, 100: 0.90, 200: 0.78, 300: 0.64, 400: 0.48,
                500: 0.0, 600: 0.14, 700: 0.28, 800: 0.42, 900: 0.56}


def hex_to_rgb(h):
    h = h.strip().lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    if not re.fullmatch(r"[0-9a-fA-F]{6}", h):
        raise ValueError(f"不是合法十六进制颜色：{h}")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def rgb_to_hex(rgb):
    return "#" + "".join(f"{max(0, min(255, round(c))):02x}" for c in rgb)


def mix(a, b, t):
    return tuple(a[i] * (1 - t) + b[i] * t for i in range(3))


def luminance(rgb):
    def f(c):
        c = c / 255
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (f(c) for c in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(fg, bg):
    l1, l2 = luminance(fg), luminance(bg)
    hi, lo = max(l1, l2), min(l1, l2)
    return round((hi + 0.05) / (lo + 0.05), 2)


def build_scale(brand, name):
    base = hex_to_rgb(brand)
    out = {}
    for step in STEPS:
        t = GAMMA_TARGET[step]
        if step == 500:
            color = base
        elif step < 500:
            color = mix(base, (255, 255, 255), t)
        else:
            color = mix(base, (17, 17, 17), t)
        hx = rgb_to_hex(color)
        on_white = contrast(hex_to_rgb(hx), (255, 255, 255))
        on_black = contrast(hex_to_rgb(hx), (17, 17, 17))
        out[f"--{name}-{step}"] = {
            "hex": hx,
            "contrast_on_white": on_white,
            "contrast_on_ink": on_black,
            "use_as_text_on_white": on_white >= 4.5,
        }
    return out


def type_scale(base_px, ratio):
    steps = [(-2, "xs"), (-1, "sm"), (0, "base"), (1, "lg"), (2, "xl"), (3, "2xl"), (4, "3xl")]
    out = {}
    for n, label in steps:
        px = round(base_px * (ratio ** n), 2)
        lh = round(1.5 if px <= 18 else (1.4 if px <= 28 else 1.2), 2)
        out[f"--text-{label}"] = {"px": px, "rem": round(px / 16, 3), "line-height": lh}
    return out


SPACE = [0.5, 1, 1.5, 2, 3, 4, 6, 8, 12, 16]


def main(argv=None):
    ap = argparse.ArgumentParser(description="设计令牌生成")
    ap.add_argument("--brand", default="#2563eb", help="品牌主色，十六进制")
    ap.add_argument("--name", default="brand", help="CSS 变量前缀")
    ap.add_argument("--ratio", type=float, default=1.25, help="字号阶梯比例")
    ap.add_argument("--base", type=float, default=16.0, help="基准字号 px")
    ap.add_argument("--space-base", type=float, default=4.0, help="间距基数 px")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--out", default="", help="写入 CSS 文件")
    args = ap.parse_args(argv)

    try:
        brand = args.brand if args.brand.startswith("#") else "#" + args.brand
        hex_to_rgb(brand)
    except ValueError as exc:
        print(str(exc), file=sys.stderr)
        return 2
    if args.ratio <= 1:
        print("字号比例必须大于 1", file=sys.stderr)
        return 2

    colors = build_scale(brand, args.name)
    fonts = type_scale(args.base, args.ratio)
    spaces = {f"--space-{str(s).replace('.', '_')}": f"{round(args.space_base * s, 1)}px" for s in SPACE}

    warns = []
    usable = [t for t, i in colors.items() if i["use_as_text_on_white"]]
    if not usable:
        warns.append("整条色阶在白底上都不能当正文色，正文配中性色")

    css_lines = [":root {"]
    for token, info in colors.items():
        css_lines.append(f"  {token}: {info['hex']};")
    css_lines.append("")
    for token, info in fonts.items():
        css_lines.append(f"  {token}: {info['rem']}rem;   /* {info['px']}px / {info['line-height']} */")
    css_lines.append("")
    for token, val in spaces.items():
        css_lines.append(f"  {token}: {val};")
    css_lines.append("}")

    data = {"brand": brand, "name": args.name, "colors": colors,
            "type": fonts, "space": spaces, "warnings": warns}

    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            f.write("\n".join(css_lines) + "\n")

    if args.json:
        print(json.dumps(data, ensure_ascii=False, indent=2))
        return 0

    print(f"品牌色 {brand} → 色阶 {args.name}-50…900")
    print(f"{'变量':<16}{'色值':<10}{'白底对比':>9}{'深底对比':>9}  正文可用")
    for token, info in colors.items():
        print(f"{token:<16}{info['hex']:<10}{info['contrast_on_white']:>9}"
              f"{info['contrast_on_ink']:>9}  {'是' if info['use_as_text_on_white'] else '否'}")
    print("\n字号阶梯（rem / px / 行高）：")
    for token, info in fonts.items():
        print(f"  {token:<14}{info['rem']:<8}{info['px']:<8}{info['line-height']}")
    print(f"\n间距基数 {args.space_base}px：" + "，".join(f"{k}={v}" for k, v in spaces.items()))
    if warns:
        print("\n告警：")
        for w in warns:
            print(f"  ! {w}")
    if args.out:
        print(f"\n已写入 {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
