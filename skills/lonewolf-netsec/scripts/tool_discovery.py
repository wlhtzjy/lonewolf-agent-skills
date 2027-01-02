#!/usr/bin/env python3
"""只检查工具命令是否可在 PATH 中定位；不启动、不安装、不联网。"""
import argparse
import json
import os
import shutil
import sys


PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CATALOG = os.path.join(PKG, "references", "tool-catalog.json")


def main(argv=None):
    parser = argparse.ArgumentParser(description="只读检查目录中列出的工具命令")
    parser.add_argument("--surface", help="按逗号分隔的测试面筛选")
    parser.add_argument("--json", action="store_true", help="输出 JSON")
    args = parser.parse_args(argv)

    with open(CATALOG, encoding="utf-8") as f:
        data = json.load(f)

    wanted = {x.strip().lower() for x in args.surface.split(",")} if args.surface else None
    rows = []
    for item in data["tools"]:
        surfaces = set(item["surface"].split("_"))
        if wanted and item["surface"].lower() not in wanted and not surfaces.intersection(wanted):
            continue
        paths = {cmd: shutil.which(cmd) for cmd in item["commands"]}
        rows.append({
            "id": item["id"],
            "surface": item["surface"],
            "tier": item["tier"],
            "path_found": any(paths.values()),
            "commands": paths,
            "role": item["role"],
            "caveat": item["caveat"],
        })

    if args.json:
        print(json.dumps({"catalog_version": data["schema_version"], "tools": rows}, ensure_ascii=False, indent=2))
    else:
        for row in rows:
            found = ", ".join(f"{name}={path}" for name, path in row["commands"].items() if path) or "未定位"
            print(f"{row['id']}\t{row['tier']}\t{row['surface']}\t{found}")
        print(f"checked={len(rows)} path_found={sum(x['path_found'] for x in rows)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
