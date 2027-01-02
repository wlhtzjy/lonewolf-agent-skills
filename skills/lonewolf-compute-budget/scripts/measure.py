# -*- coding: utf-8 -*-
"""孤狼算力管家（lonewolf-compute-budget）· 配对差分度量
用法: python measure.py <前文件> <后文件> [<前文件> <后文件> ...] [--host-tokens N]
规则: 只对实际执行过的动作配对计算；字节取落盘实测；token 优先用宿主数（--host-tokens），
      否则按内容判别 ASCII ÷4 / 中文混合 ÷3 折算并标"预计"。输出收尾行可直接粘贴的数字。
退出码: 0 正常；2 参数或文件错误；4 出现"后>前"异常（该对记 0）。--help 退出码 0。仅标准库，确定性。
"""
import argparse
import os
import sys


def ratio_div(path):
    total = non_ascii = 0
    with open(path, "rb") as f:
        while True:
            chunk = f.read(1024 * 1024)
            if not chunk:
                break
            total += len(chunk)
            non_ascii += sum(1 for c in chunk if c > 127)
    return 3 if total and non_ascii / total > 0.05 else 4


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="measure.py",
        description="配对差分度量：字节取落盘实测，token 优先宿主计数，否则按字节折算标预计。")
    parser.add_argument("pairs", nargs="*", metavar="FILE",
                        help="成对的前/后文件（偶数个）")
    parser.add_argument("--host-tokens", type=int, metavar="N",
                        help="宿主 token 计数（提供时直接采用，不再折算）")
    args = parser.parse_args(argv)
    argv = args.pairs
    if not argv or len(argv) % 2:
        parser.print_usage(sys.stderr)
        print("文件必须成对（前 后 前 后 …）", file=sys.stderr)
        return 2
    tb = ta = tok = 0
    rc = 0
    divs = set()
    for a, b in zip(argv[::2], argv[1::2]):
        if not (os.path.isfile(a) and os.path.isfile(b)):
            print("缺文件: %s / %s" % (a, b), file=sys.stderr)
            return 2
        x, y = os.path.getsize(a), os.path.getsize(b)
        if y > x:
            print("异常: %s 后(%d)>前(%d)，该对记 0" % (b, y, x))
            rc = 4
            y = x
        tb += x
        ta += y
        if args.host_tokens is None:
            d = ratio_div(a)
            divs.add(d)
            tok += (x - y) // d
        print("配对 %s -> %s : %d -> %d B" % (a, b, x, y))
    pct = 0.0 if tb == 0 else (tb - ta) * 100.0 / tb
    if args.host_tokens is not None:
        tok, basis = args.host_tokens, "宿主 token 计数"
    else:
        basis = "字节口径 %d→%d B，%s 折算" % (tb, ta, "/".join("÷%d" % d for d in sorted(divs)))
    print("RESULT pct=%.1f tokens=%s basis=%s" % (pct, "{:,}".format(tok), basis))
    return rc


if __name__ == "__main__":
    sys.exit(main())
