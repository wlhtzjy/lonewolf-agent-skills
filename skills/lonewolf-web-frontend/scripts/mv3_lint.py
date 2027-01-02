#!/usr/bin/env python3
"""MV3 manifest 结构校验：只做确定性检查，不下结论说"能过审"。

用法：
  py mv3_lint.py <manifest.json 或扩展目录>
选项：
  --json     输出 JSON
  --strict   warning 也视为失败
退出码：0 通过 / 1 有问题 / 2 用法或文件错误
"""
import argparse
import json
import os
import re
import sys

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

REQUIRED = ("manifest_version", "name", "version")

# MV3 下不再可用 / 需要迁移的键
MV2_ONLY = ("browser_action", "page_action", "web_accessible_resources_v2_shape")
# 高风险权限：给了要能说清为什么
BROAD_PERMS = {
    "<all_urls>": "等于对所有站点放行，商店审核重点",
    "tabs": "可读所有标签页标题与 URL",
    "scripting": "配合 host_permissions 可注入任意页面",
    "webRequestBlocking": "MV3 仅企业策略保留，普通扩展会被拒",
    "management": "可管理其他扩展",
    "debugger": "可附加调试器，审核极严",
    "downloads": "可写入下载目录",
    "clipboardRead": "可读剪贴板",
    "nativeMessaging": "可调本机程序",
}

VERSION_RE = re.compile(r"^\d+(\.\d+){0,3}$")


def load_manifest(target):
    path = target
    if os.path.isdir(target):
        path = os.path.join(target, "manifest.json")
    if not os.path.isfile(path):
        raise FileNotFoundError(path)
    with open(path, encoding="utf-8-sig") as f:
        return path, json.load(f)


def check(m):
    errors, warnings, notes = [], [], []

    for key in REQUIRED:
        if key not in m:
            errors.append(f"缺少必填字段 {key}")
    if m.get("manifest_version") == 2:
        errors.append("manifest_version=2，MV3 商店已停止接受新提交")
    elif m.get("manifest_version") != 3:
        errors.append(f"manifest_version={m.get('manifest_version')}，应为 3")

    ver = str(m.get("version", ""))
    if ver and not VERSION_RE.match(ver):
        errors.append(f"version={ver!r} 不符合点分数字格式")

    if "browser_action" in m or "page_action" in m:
        errors.append("browser_action/page_action 在 MV3 下无效，改用 action")

    action = m.get("action") or m.get("browser_action")
    if isinstance(action, dict) and not action.get("default_icon"):
        warnings.append("action 未声明 default_icon，工具栏会显示空白")

    bg = m.get("background")
    if isinstance(bg, dict):
        if "service_worker" not in bg and "scripts" in bg:
            errors.append("background.scripts 是 MV2 写法，MV3 需 service_worker")
        if bg.get("persistent"):
            errors.append("background.persistent 在 MV3 下不支持")
    elif bg is None:
        warnings.append("未声明 background，确认是否真的不需要常驻逻辑")
    else:
        errors.append("background 应为对象")

    perms = m.get("permissions") or []
    hosts = m.get("host_permissions") or []
    if not isinstance(perms, list):
        errors.append("permissions 应为数组")

    for p in perms:
        if p in BROAD_PERMS:
            warnings.append(f"权限 {p}：{BROAD_PERMS[p]}")
    # MV2 把站点写进 permissions，MV3 要拆到 host_permissions
    hostlike = [p for p in perms if isinstance(p, str) and ("://" in p or p == "<all_urls>")]
    if hostlike:
        errors.append(f"站点匹配应放 host_permissions，不在 permissions：{hostlike}")

    for h in hosts:
        if h == "<all_urls>":
            warnings.append("host_permissions 含 <all_urls>，商店会要求说明用途")

    wd = m.get("web_accessible_resources")
    if isinstance(wd, list):
        if wd and isinstance(wd[0], str):
            errors.append("web_accessible_resources 在 MV3 需为对象数组（resources + matches）")
        else:
            for item in wd:
                if not isinstance(item, dict):
                    errors.append("web_accessible_resources 条目应为对象")
                    continue
                if not item.get("resources"):
                    errors.append("web_accessible_resources 条目缺 resources")
                if not item.get("matches"):
                    warnings.append("web_accessible_resources 条目缺 matches，默认不可访问")

    csp = (m.get("content_security_policy") or {})
    if isinstance(csp, dict):
        pages = csp.get("extension_pages", "")
        if "unsafe-eval" in pages:
            errors.append("extension_pages CSP 含 unsafe-eval，MV3 会被拒")
        if re.search(r"http[s]?://", pages):
            warnings.append("CSP 里出现远程地址，MV3 要求脚本本地化")
    elif isinstance(csp, str):
        errors.append("content_security_policy 在 MV3 需为对象（extension_pages / sandbox）")

    for cs in (m.get("content_scripts") or []):
        matches = cs.get("matches") or []
        if not matches:
            errors.append("content_scripts 缺 matches")
        if any(x == "<all_urls>" for x in matches):
            warnings.append("content_scripts 匹配 <all_urls>，尽量收窄")
        if not (cs.get("js") or cs.get("css")):
            errors.append("content_scripts 未声明 js/css")

    icons = m.get("icons") or {}
    if not icons:
        warnings.append("未声明 icons，商店列表会显示默认图")
    else:
        missing = [k for k in ("16", "48", "128") if k not in icons]
        if missing:
            warnings.append(f"icons 建议补齐尺寸：{missing}")

    if m.get("default_locale") and not os.path.isdir("_locales"):
        notes.append("声明了 default_locale，确认 _locales 目录就在扩展根下")

    return errors, warnings, notes


def main(argv=None):
    ap = argparse.ArgumentParser(description="MV3 manifest 结构校验")
    ap.add_argument("target", help="manifest.json 路径或扩展目录")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--strict", action="store_true", help="warning 也判失败")
    args = ap.parse_args(argv)

    try:
        path, manifest = load_manifest(args.target)
    except FileNotFoundError as exc:
        print(f"找不到 manifest：{exc}", file=sys.stderr)
        return 2
    except json.JSONDecodeError as exc:
        print(f"manifest.json 不是合法 JSON：{exc}", file=sys.stderr)
        return 2

    errors, warnings, notes = check(manifest)
    failed = bool(errors) or (args.strict and bool(warnings))
    result = {"manifest": path, "errors": errors, "warnings": warnings,
              "notes": notes, "pass": not failed}

    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0 if not failed else 1

    print(f"校验 {path}")
    if errors:
        print(f"\n错误 {len(errors)} 条（必须修）：")
        for e in errors:
            print(f"  ✗ {e}")
    if warnings:
        print(f"\n警告 {len(warnings)} 条（审核风险）：")
        for w in warnings:
            print(f"  ! {w}")
    if notes:
        print("\n提示：")
        for n in notes:
            print(f"  · {n}")
    if not errors and not warnings:
        print("\n结构检查通过，无错误无警告。")
    elif not errors:
        print(f"\n结构无错，{len(warnings)} 条警告需人工判断。")
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main())
