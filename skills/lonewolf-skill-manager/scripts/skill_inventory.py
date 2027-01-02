#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""skill_inventory.py — 技能资产盘点与指纹脚本（纯标准库，零第三方依赖）

对包含技能目录的根做盘点：解析每个 SKILL.md 的 frontmatter，按开放技能格式
标准做合规快检，输出文件清单与 SHA-256
指纹；配合 --baseline 做两次盘点间的漂移比对（新增 / 移除 / 变更）。

用法：
    python skill_inventory.py [ROOT] [--baseline FILE] [--out FILE] [--quiet]
                              [--expect-skill] [--token-budget N]

    导入调用（禁命令行的沙箱）：import skill_inventory; rc = skill_inventory.main([ROOT, "--expect-skill"])

    ROOT        待盘点根目录（默认当前目录，按解析后的绝对路径取目录名）。
                根下每个直接子目录若含 SKILL.md 即视为一个技能；ROOT 自身含
                SKILL.md 时按单技能处理；ROOT 无 SKILL.md 但含技能包特征
                （references/scripts/examples/assets/templates 目录或 .md 文件）
                时按"缺主入口的坏包"处理，报 skill_md_missing（error）。
    --baseline  上次盘点输出的 JSON；提供时在结果中附加 drift 漂移比对。
    --out       结果写入文件（UTF-8 JSON）；缺省打印到 stdout。
    --quiet     控制台只打印汇总要点（--out 仍写入全量 JSON；两者同用时
                stdout 仅汇总，不打印完整结果）。
    --token-budget  SKILL.md 常驻 token 粗估预算，超出记 warning（默认 5000，0 关闭）。
    --expect-skill  要求 ROOT 自身必须是含 SKILL.md 的技能目录（G1 落盘门
                推荐用法）；缺失或为符号链接时报 error 并非零退出。

退出码：0 = 无 error 级发现（含零悬空引用）；1 = 存在不合规项（error 级 issue，悬空/越界引用、缺 SKILL.md 主入口、metadata 未引号数字/布尔值均计入 error）；2 = 用法或环境错误。

边界说明：本脚本只收集事实（清单、指纹、frontmatter、机械合规检查），不做
判决解释；解释归模型，决断归人。全程只读，不写入除 --out 指定文件外的任何内容；--out 不可覆盖 --baseline，且不能写入被盘点技能目录。符号链接只记录链接目标摘要，绝不跟随读取；包外目标报 error。

当前行为要点：无包外路径白名单，OUTSIDE_REF_RE 每个命中一律报 outside_ref；
越界 finditer 全量报告；默认 ROOT 按 resolve 后目录名比对；缺 SKILL.md 的坏包
报 error；--expect-skill 要求 ROOT 自身为技能目录；metadata 未加引号的数字/
布尔/null 记 error；compute_drift 对改名/增删取缺失名合规状态为 null，改名按
移除+新增呈现；越界模式覆盖盘符、相对穿越、用户目录、UNC 共享、POSIX 系统根、
大写环境变量等形态（覆盖与人工补核清单见 conformance.md）；符号链接不跟随读取，SKILL.md 链接按缺失处理；`--out` 不得覆盖基线或写入技能包，负预算拒绝，0 关闭预算检查。
v2.2.0：--quiet 汇总同时打印 warning 计数；孤狼作者技能缺 metadata.version 记 warning
version_unregistered（项目级登记要求，官方字段可选）；来源 URL 启发式区分示例/占位
地址（example 保留域、loopback/私网、占位符、无点主机）与真实来源，仅后者记 warning。
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
from datetime import datetime
from pathlib import Path

TOOL_VERSION = "2.2.0"
MANAGER_NAME = "lonewolf-skill-manager"  # 唯一允许持有 lineage/ 来源分支的技能
OTHER_SKILL_NAME_RE = re.compile(r"\blonewolf-[a-z0-9]+(?:-[a-z0-9]+)*\b")
OTHER_DISPLAY_RE = re.compile(r"孤狼[\u4e00-\u9fff]{1,10}?管家")
DEFAULT_TOKEN_BUDGET = 5000  # SKILL.md 常驻 token 粗估预算，超出记 warning

# 无白名单：不存在任何放行片段，OUTSIDE_REF_RE 的每个命中一律报 outside_ref
# （见 check_refs）。例外清单唯一权威口径在 create.md「自包含验收」（两项：
# 包内 references/ 按需层、脚本自身目录相对路径）；运行期台账与部署级目录
# 只以文件名和登记指称，不构成路径例外。

# 官方规范硬约束常量
MAX_NAME_LEN = 64
MAX_DESC_LEN = 1024
MAX_COMPAT_LEN = 500
MAX_SKILLMD_LINES = 500  # 官方建议值，违反记 warning

NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
FRONTMATTER_RE = re.compile(r"\A---[ \t]*\r?\n(.*?)\r?\n---[ \t]*(?:\r?\n|$)", re.DOTALL)
REF_RE = re.compile(r"(?:references|scripts|assets|examples|templates)/[A-Za-z0-9_\-./]+")
GENERIC_REF_RE = re.compile(r"(?<![\w.\-/])([A-Za-z0-9_\-]+(?:/[A-Za-z0-9_\-.]+)+)\.(?:md|py|txt|json|yaml|yml|sh|js|html|css)\b")
OUTSIDE_REF_RE = re.compile(
    r"[A-Za-z]:[\\/]|(?:\.\.[\\/])|/Users/|/home/|(?<![\w])~/|\.harvest/|Book/"
    r"|\\\\[A-Za-z0-9_.-]+[\\/]"          # UNC 网络共享（双反斜杠+主机名+分隔符）
    r"|(?<![\w./\\])/(?:etc|var|usr|opt|tmp|root|proc|sys|dev|mnt|media|srv|bin|sbin|lib|lib64|boot|run)/"  # POSIX 系统根路径（枚举常见系统目录，避免模板占位符误报）
    r"|%[A-Z][A-Z0-9_]*%"                 # 大写环境变量形态（百分号包裹）
)
URL_RE = re.compile(r"https?://\S+")
# 示例/占位 URL 识别：example 保留域、loopback/私网地址、含占位符（…、<>、{}、中文）
# 或无点单段主机（如 https://partner）的 URL 视为示例，不算来源记录。
EXAMPLE_HOST_RE = re.compile(
    r"^(?:[a-z0-9*-]+\.)*example(?:\.(?:com|org|net|test))?$"
    r"|^localhost$|^127\.0\.0\.1$|^\[::1\]$"
    r"|^(?:192\.168|10)\.\d{1,3}\.\d{1,3}(?:\.\d{1,3})?$"
    r"|^172\.(?:1[6-9]|2\d|3[01])\.\d{1,3}\.\d{1,3}$",
    re.I)
PLACEHOLDER_IN_URL_RE = re.compile(r"[…<>{}]|[\u4e00-\u9fff]")


def is_example_url(url: str) -> bool:
    """判断 URL 是否为示例/占位地址（而非真实来源记录）。"""
    if "…" in url or "..." in url:
        return True
    m = re.match(r"https?://([^/\s:?#]+)", url)
    if not m:
        return True
    host = m.group(1).rstrip(".").strip("\"')],;>`").lower()
    if PLACEHOLDER_IN_URL_RE.search(host):
        return True
    if EXAMPLE_HOST_RE.match(host):
        return True
    if "." not in host:  # 无点单段主机（partner、iframe 之类占位）
        return True
    return False
TEXT_SUFFIXES = {".md", ".json", ".py", ".txt", ".yaml", ".yml", ".sh", ".js", ".html", ".css"}
LARGE_FILE_BYTES = 10_000_000


def issue(level: str, code: str, detail: str) -> dict:
    """构造一条发现记录。level: error（硬约束）/ warning（建议项）。"""
    return {"level": level, "code": code, "detail": detail}


def _unquote(value: str) -> str:
    if len(value) >= 2 and value[0] == value[-1] and value[0] in ("'", '"'):
        return value[1:-1]
    return value


def parse_frontmatter(text: str):
    """解析受限 YAML 子集。返回 (data, errors, typed_scalars)。

    支持：顶层 `key: value`；顶层 `key:` 后跟两空格缩进的 `key: value`
    （一层嵌套，即 metadata 的合法形态）。值自动去除成对引号。
    不支持列表、多行标量与更深嵌套——遇到即记入 errors，不静默丢弃。
    typed_scalars：未加引号且形如数字/布尔/null 的嵌套标量键路径集合
    （如 "metadata.version"），供硬约束 5 判定——官方要求 metadata 值为
    字符串，未引号的 3.2 / true 在 YAML 中是数字/布尔，不是字符串。
    """
    m = FRONTMATTER_RE.match(text)
    if not m:
        return None, ["SKILL.md 缺少 YAML frontmatter（须以 --- 行开头并以 --- 行结束）"], set()
    data: dict = {}
    errors: list[str] = []
    typed: set[str] = set()
    current_key: str | None = None
    for lineno, raw in enumerate(m.group(1).splitlines(), start=1):
        stripped = raw.strip()
        if not stripped or stripped.startswith("#"):
            continue
        indent = len(raw) - len(raw.lstrip(" "))
        if ":" not in stripped:
            errors.append(f"frontmatter 第 {lineno} 行无法解析（缺少冒号）: {stripped!r}")
            continue
        key, _, value = stripped.partition(":")
        key, value = key.strip(), value.strip()
        if indent == 0:
            if value == "":
                data[key] = {}
                current_key = key
            else:
                data[key] = _unquote(value)
                current_key = None
        elif indent >= 2 and current_key is not None:
            if not isinstance(data[current_key], dict):
                errors.append(f"frontmatter 第 {lineno} 行嵌套层级不受支持: {stripped!r}")
                continue
            quoted = len(value) >= 2 and value[0] == value[-1] and value[0] in ("'", '"')
            if not quoted and re.fullmatch(r"-?\d+(?:\.\d+)?|true|false|null|~", value):
                typed.add(f"{current_key}.{key}")
            data[current_key][key] = _unquote(value) if value else ""
        else:
            errors.append(f"frontmatter 第 {lineno} 行缩进不受支持（仅支持顶层与 2 空格嵌套）: {stripped!r}")
    return data, errors, typed


def estimate_tokens(text: str) -> int:
    """粗估 token：中日韩字符每字计 1，其余每 4 字符计 1。只用于预算报警。"""
    cjk = sum(1 for ch in text if "\u3000" <= ch <= "\u9fff" or "\uac00" <= ch <= "\ud7af" or "\uff00" <= ch <= "\uffef")
    return cjk + (len(text) - cjk + 3) // 4


def is_regular_file(path: Path) -> bool:
    return not path.is_symlink() and path.is_file()


def is_directory(path: Path) -> bool:
    return not path.is_symlink() and path.is_dir()


def is_within(path: Path, parent: Path) -> bool:
    try:
        path.relative_to(parent)
        return True
    except ValueError:
        return False


def check_compliance(dir_name: str, data, fm_errors, skill_md_lines, typed_scalars=frozenset()) -> list[dict]:
    """按官方规范做合规快检。返回 issue 列表（机械事实，不做判决）。"""
    issues: list[dict] = []
    for e in fm_errors:
        issues.append(issue("error", "frontmatter_parse", e))

    name = data.get("name") if isinstance(data, dict) else None
    if name is None:
        issues.append(issue("error", "name_missing", "frontmatter 缺少必填字段 name"))
    elif not isinstance(name, str):
        issues.append(issue("error", "name_invalid", f"name 不是字符串: {name!r}"))
    else:
        if len(name) > MAX_NAME_LEN:
            issues.append(issue("error", "name_too_long", f"name 长度 {len(name)} 超过上限 {MAX_NAME_LEN}"))
        if not NAME_RE.match(name):
            issues.append(issue(
                "error", "name_invalid",
                "name 必须仅含小写字母/数字/连字符，不以连字符开头结尾，且不含连续连字符（官方 name 规则）"))
        if name != dir_name:
            issues.append(issue("error", "name_dir_mismatch", f"name({name!r}) 与父目录名({dir_name!r}) 不一致"))

    desc = data.get("description") if isinstance(data, dict) else None
    if desc is None:
        issues.append(issue("error", "description_missing", "frontmatter 缺少必填字段 description，或 frontmatter 无法解析"))
    elif not isinstance(desc, str) or not desc.strip():
        issues.append(issue("error", "description_empty", "description 为空"))
    elif len(desc) > MAX_DESC_LEN:
        issues.append(issue("error", "description_too_long",
                            f"description 长度 {len(desc)} 超过上限 {MAX_DESC_LEN}"))

    compat = data.get("compatibility") if isinstance(data, dict) else None
    if compat is not None and (not isinstance(compat, str) or not (1 <= len(compat) <= MAX_COMPAT_LEN)):
        issues.append(issue("error", "compatibility_invalid",
                            f"compatibility 若提供须为 1—{MAX_COMPAT_LEN} 字符的字符串"))

    meta = data.get("metadata") if isinstance(data, dict) else None
    if meta is not None:
        if not isinstance(meta, dict):
            issues.append(issue("error", "metadata_invalid", "metadata 须为字符串→字符串映射"))
        else:
            for k, v in meta.items():
                if f"metadata.{k}" in typed_scalars:
                    issues.append(issue("error", "metadata_value_not_string",
                                        f"metadata.{k} 为未加引号的数字/布尔/null: {v!r}（官方要求 string→string，请给值加引号）"))
                elif not isinstance(v, str):
                    issues.append(issue("error", "metadata_value_not_string",
                                        f"metadata.{k} 的值不是字符串: {v!r}（官方要求 string→string）"))

    if skill_md_lines > MAX_SKILLMD_LINES:
        issues.append(issue("warning", "skill_md_over_500_lines",
                            f"SKILL.md 共 {skill_md_lines} 行，超过官方建议的 {MAX_SKILLMD_LINES} 行"))
    return issues


def check_refs(skill_root: Path, md_docs: list[tuple[str, str]]):
    """检查包内全部 .md 文件的相对路径引用（一层深）与包外/越界引用。

    返回 (引用清单, 悬空清单, 包外/越界命中清单)。悬空与越界均由调用方按 error 级处置。
    检查范围覆盖包内全部 .md；越界命中 finditer 全量报告（同行多处不遗漏）；
    无白名单，每个越界命中一律报告。模式覆盖盘符、相对穿越、用户目录、UNC
    共享、POSIX 系统根路径、大写环境变量等形态；覆盖与人工补核清单见
    conformance.md「包外路径检测覆盖与人工补核」。
    """
    refs = set()
    dangling = []
    outside = []
    for rel, raw in md_docs:
        text = URL_RE.sub("", raw)  # 先剥掉 URL，避免误匹配
        file_refs = set(REF_RE.findall(text)) | {m.group(0) for m in GENERIC_REF_RE.finditer(text)}
        refs |= file_refs
        dangling.extend(f"{rel}: {r}" for r in file_refs if not (skill_root / r).exists())
        for lineno, line in enumerate(text.splitlines(), start=1):
            for m in OUTSIDE_REF_RE.finditer(line):
                outside.append(f"{rel} 第 {lineno} 行（命中 {m.group(0).strip()}）")
    return sorted(refs), dangling, outside


def collect_files(skill_root: Path) -> list[dict]:
    files = []
    for current, dirnames, filenames in os.walk(skill_root, topdown=True, followlinks=False):
        current_path = Path(current)
        names = list(filenames)
        kept_dirs = []
        for name in sorted(dirnames):
            path = current_path / name
            if path.is_symlink():
                names.append(name)
            else:
                kept_dirs.append(name)
        dirnames[:] = kept_dirs
        for name in sorted(names):
            p = current_path / name
            rel = p.relative_to(skill_root).as_posix()
            if p.is_symlink():
                try:
                    target = os.readlink(p)
                    target_bytes = os.fsencode(target)
                except OSError as e:
                    files.append({"path": rel, "type": "symlink", "error": f"读取链接目标失败: {e}"})
                    continue
                files.append({
                    "path": rel,
                    "type": "symlink",
                    "target": target,
                    "sha256": hashlib.sha256(b"symlink\\0" + target_bytes).hexdigest(),
                    "bytes": len(target_bytes),
                })
                continue
            if not p.is_file():
                continue
            try:
                b = p.read_bytes()
            except OSError as e:
                files.append({"path": rel, "error": f"读取失败: {e}"})
                continue
            entry = {
                "path": rel,
                "sha256": hashlib.sha256(b).hexdigest(),
                "bytes": len(b),
            }
            if rel == "SKILL.md" or p.suffix.lower() in TEXT_SUFFIXES:
                try:
                    entry["lines"] = len(b.decode("utf-8").splitlines())
                except UnicodeDecodeError:
                    entry["decode"] = "non-utf8"
            if len(b) > LARGE_FILE_BYTES:
                entry["large"] = True
            files.append(entry)
    return files


def skill_fingerprint(files: list[dict]) -> str | None:
    hasher = hashlib.sha256()
    count = 0
    for f in files:
        if "sha256" not in f:
            continue
        hasher.update(f["path"].encode("utf-8"))
        hasher.update(f["sha256"].encode("ascii"))
        count += 1
    return hasher.hexdigest() if count else None


def discover_skills(root: Path):
    """返回 (技能目录列表, 嵌套提示列表)。

    ROOT 无 SKILL.md、无子技能、但含技能包特征（references/scripts/
    examples/assets/templates 目录或 .md 文件）时，把 ROOT 自身作为"缺主入口
    的坏包"返回，由 inventory_skill 报 skill_md_missing（error）——不静默
    输出空清单。无任何特征的空根仍按空集合处理（exit 0）。
    """
    if is_regular_file(root / "SKILL.md"):
        return [root], []
    skills, nested_hints = [], []
    for child in sorted(root.iterdir()):
        if not is_directory(child):
            continue
        if is_regular_file(child / "SKILL.md"):
            skills.append(child)
        else:
            for sub in sorted(child.iterdir()):
                if is_directory(sub) and is_regular_file(sub / "SKILL.md"):
                    nested_hints.append(f"{child.name}/{sub.name}（更深层技能目录，人工定界后显式指定）")
    if not skills and not nested_hints:
        markers = any((root / d).is_dir() for d in ("references", "scripts", "examples", "assets", "templates")) or any(root.glob("*.md"))
        if markers:
            return [root], []
    return skills, nested_hints


def inventory_skill(skill_root: Path, token_budget: int = DEFAULT_TOKEN_BUDGET) -> dict:
    skill_md = skill_root / "SKILL.md"
    if not is_regular_file(skill_md):
        code = "skill_md_symlink" if skill_md.is_symlink() else "skill_md_missing"
        detail = "SKILL.md 是符号链接，未跟随读取" if skill_md.is_symlink() else "根目录含技能包特征（references/scripts 等目录或 .md 文件）但缺少 SKILL.md 主入口（官方硬约束 1）"
        return {"name": skill_root.name, "dir": skill_root.as_posix(),
                "compliance": {"ok": False,
                               "issues": [issue("error", code, detail)]}}
    try:
        text = skill_md.read_text(encoding="utf-8", errors="replace").lstrip("\ufeff")
    except OSError as e:
        return {"name": skill_root.name, "dir": skill_root.as_posix(),
                "compliance": {"ok": False,
                               "issues": [issue("error", "read_failed", f"SKILL.md 读取失败: {e}")]}}
    data, fm_errors, typed_scalars = parse_frontmatter(text)
    lines = len(text.splitlines())
    issues = check_compliance(skill_root.name, data, fm_errors, lines, typed_scalars)
    md_docs = []
    for p in sorted(skill_root.rglob("*.md")):
        if p.is_symlink() or not p.is_file():
            continue
        rel = p.relative_to(skill_root).as_posix()
        try:
            md_docs.append((rel, p.read_text(encoding="utf-8", errors="replace").lstrip("\ufeff")))
        except OSError:
            continue  # 读取失败由 collect_files 的 file_read_failed 覆盖
    skill_md_tokens = estimate_tokens(text)
    package_tokens = sum(estimate_tokens(d) for _, d in md_docs)
    if token_budget and skill_md_tokens > token_budget:
        issues.append(issue("warning", "skill_md_token_budget",
                            f"SKILL.md 常驻 token 粗估 {skill_md_tokens}，超过预算 {token_budget}"))
    meta = data.get("metadata") if isinstance(data, dict) else None
    if isinstance(meta, dict) and meta.get("author") == "孤狼" and "调用播报" not in text:
        issues.append(issue("warning", "invocation_banner_missing",
                            "孤狼体系技能缺「调用播报」节（触发开场行 + 本轮收尾效果行）"))
    if isinstance(meta, dict) and meta.get("author") == "孤狼" and not str(meta.get("version", "")).strip():
        issues.append(issue("warning", "version_unregistered",
                            "metadata.version 缺失：按「未登记版本」处理，请用户补登记（本项目要求；官方字段本身可选）"))
    own_name = data.get("name") if isinstance(data, dict) else None
    # 宿主可能把目录与 name 换成不透明编号，原名记在 .provenance.json 的 previousNames；
    # 这些都是技能自己的名字，不算跨技能点名。
    own_names = {own_name} if own_name else set()
    try:
        provenance_path = skill_root / ".provenance.json"
        if is_regular_file(provenance_path):
            prov = json.loads(provenance_path.read_text(encoding="utf-8"))
            own_names.update(n for n in prov.get("previousNames", []) if isinstance(n, str))
    except (OSError, ValueError, AttributeError):
        pass
    m_title = re.search(r"^#\s+(孤狼[^\s（(]+)", text, re.M)
    own_display = m_title.group(1) if m_title else None
    seen = set()
    for rel, doc in md_docs + [("evals", "")]:
        for mt in OTHER_SKILL_NAME_RE.finditer(doc):
            if mt.group(0) not in own_names: seen.add(f"{rel}: {mt.group(0)}")
        for mt in OTHER_DISPLAY_RE.finditer(doc):
            if own_display is None or not own_display.startswith(mt.group(0)): seen.add(f"{rel}: {mt.group(0)}")
    for p in sorted(skill_root.rglob("*")):
        # tests/ 为回归测试夹具（含合成技能名），不属于技能内容，豁免跨技能点名扫描
        if p.suffix in (".json", ".py") and is_regular_file(p) and ".versions" not in p.parts and "lineage" not in p.parts and "tests" not in p.parts:
            try: doc = p.read_text(encoding="utf-8", errors="replace")
            except OSError: continue
            rel = p.relative_to(skill_root).as_posix()
            for mt in OTHER_SKILL_NAME_RE.finditer(doc):
                if mt.group(0) not in own_names: seen.add(f"{rel}: {mt.group(0)}")
            for mt in OTHER_DISPLAY_RE.finditer(doc):
                if own_display is None or not own_display.startswith(mt.group(0)): seen.add(f"{rel}: {mt.group(0)}")
    if own_name != MANAGER_NAME:
        if (skill_root / "lineage").exists():
            issues.append(issue("error", "source_record_in_skill",
                                "产出技能不得含 lineage/ 来源记录（来源只登记在管家分支）"))
        if isinstance(meta, dict) and meta.get("author") == "孤狼":
            for rel, doc in md_docs:
                real_urls = [u for u in URL_RE.findall(doc) if not is_example_url(u)]
                if real_urls:
                    issues.append(issue("warning", "source_record_in_skill",
                                        f"{rel}: 含非示例网址（{real_urls[0][:80]}），疑似来源记录，请核对后移到管家分支"))
    else:
        lin = skill_root / "lineage"
        if is_directory(lin):
            for lf in sorted(lin.glob("*.jsonl")):
                if not is_regular_file(lf):
                    continue
                for n, line in enumerate(lf.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
                    if not line.strip():
                        continue
                    try:
                        rec = json.loads(line)
                        miss = [k for k in ("ts", "event", "source_id", "kind", "locator") if k not in rec]
                        if miss:
                            issues.append(issue("warning", "lineage_record_incomplete", f"lineage/{lf.name}:{n} 缺字段 {miss}"))
                    except ValueError:
                        issues.append(issue("error", "lineage_record_invalid", f"lineage/{lf.name}:{n} 不是合法 JSON"))
    for hit in sorted(seen):
        issues.append(issue("error", "cross_skill_ref", f"点名了其他技能（违反独立触发铁律）: {hit}"))
    refs, dangling, outside = check_refs(skill_root, md_docs)
    for d in dangling:
        issues.append(issue("error", "dangling_ref", f"包内 .md 引用的目标不存在: {d}"))
    for o in outside:
        issues.append(issue("error", "outside_ref", f"包内 .md 疑似包外/越界引用: {o}"))
    files = collect_files(skill_root)
    for f in files:
        if "error" in f:
            issues.append(issue("warning", "file_read_failed", f"{f['path']}: {f['error']}"))
        if f.get("type") == "symlink":
            link_path = skill_root / f["path"]
            try:
                resolved_target = link_path.resolve(strict=False)
            except (OSError, RuntimeError):
                issues.append(issue("error", "symlink_unresolved", f"{f['path']}: 无法解析符号链接，未跟随读取"))
                continue
            if not is_within(resolved_target, skill_root.resolve()):
                issues.append(issue("error", "symlink_outside_package", f"{f['path']}: 目标位于技能包之外，未跟随读取"))
            elif not resolved_target.exists():
                issues.append(issue("warning", "symlink_dangling", f"{f['path']}: 目标不存在，未跟随读取"))
            else:
                issues.append(issue("warning", "symlink_not_followed", f"{f['path']}: 符号链接内容未跟随读取"))
    name = data.get("name") if isinstance(data, dict) and isinstance(data.get("name"), str) else skill_root.name
    return {
        "name": name,
        "dir": skill_root.as_posix(),
        "frontmatter": data if isinstance(data, dict) else None,
        "skill_md_lines": lines,
        "tokens": {"skill_md_est": skill_md_tokens, "package_md_est": package_tokens, "budget": token_budget},
        "md_refs": refs,
        "dangling_refs": dangling,
        "files": files,
        "file_count": len(files),
        "fingerprint": skill_fingerprint(files),
        "compliance": {
            "ok": not any(i["level"] == "error" for i in issues),
            "issues": issues,
        },
    }


def compute_drift(old: dict, new: dict) -> dict:
    def fp_map(doc: dict) -> dict:
        out = {}
        for s in doc.get("skills", []):
            sname = s.get("name")
            for f in s.get("files", []):
                if "sha256" in f:
                    out[f"{sname}/{f['path']}"] = f["sha256"]
        return out

    old_map, new_map = fp_map(old), fp_map(new)
    added = sorted(k for k in new_map if k not in old_map)
    removed = sorted(k for k in old_map if k not in new_map)
    changed = sorted(k for k in new_map if k in old_map and new_map[k] != old_map[k])

    def comp_map(doc: dict) -> dict:
        return {s.get("name"): s.get("compliance", {}).get("ok") for s in doc.get("skills", [])}

    old_c, new_c = comp_map(old), comp_map(new)
    # 缺失名（技能改名/增删）取 null，不抛 KeyError；改名在
    # added/removed 中按文件层的移除+新增呈现，此处如实记录旧名消失与新名出现。
    compliance_changes = [
        {"name": n, "was": old_c.get(n), "now": new_c.get(n)}
        for n in sorted(set(old_c) | set(new_c))
        if old_c.get(n) != new_c.get(n)
    ]
    return {"added": added, "removed": removed, "changed": changed,
            "compliance_changes": compliance_changes}


def summarize(result: dict) -> str:
    skills = result.get("skills", [])
    ok = sum(1 for s in skills if s.get("compliance", {}).get("ok"))
    bad = len(skills) - ok
    warns = sum(1 for s in skills for i in s.get("compliance", {}).get("issues", [])
                if i.get("level") == "warning")
    line = f"盘点完成：{len(skills)} 个技能；合规 {ok}，含 error 级发现 {bad}，warning {warns}"
    over = [s.get("name") for s in skills
            if any(i.get("code") == "skill_md_token_budget" for i in s.get("compliance", {}).get("issues", []))]
    if over:
        line += f"；超 token 预算：{'、'.join(over)}"
    drift = result.get("drift")
    if drift:
        line += (f"；漂移：新增 {len(drift['added'])} / 移除 {len(drift['removed'])} / "
                 f"变更 {len(drift['changed'])} / 合规状态变化 {len(drift['compliance_changes'])}")
    if result.get("nested_hints"):
        line += f"；嵌套提示：{'、'.join(result['nested_hints'])}"
    return line


def build_inventory(root: Path, token_budget: int = DEFAULT_TOKEN_BUDGET) -> dict:
    skills, nested_hints = discover_skills(root)
    result = {
        "tool": "skill_inventory.py",
        "version": TOOL_VERSION,
        "generated_at": datetime.now().astimezone().isoformat(timespec="seconds"),
        "root": root.as_posix(),
        "skills": [inventory_skill(s, token_budget) for s in skills],
    }
    if nested_hints:
        result["nested_hints"] = nested_hints
    return result


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        prog="skill_inventory.py",
        description="技能资产盘点与指纹脚本（纯标准库）：清单、frontmatter 合规快检、SHA-256 指纹、漂移比对")
    parser.add_argument("root", nargs="?", default=".", help="待盘点根目录（默认当前目录）")
    parser.add_argument("--baseline", metavar="FILE", help="上次盘点输出的 JSON，用于漂移比对")
    parser.add_argument("--out", metavar="FILE", help="结果写入该文件（UTF-8 JSON）")
    parser.add_argument("--quiet", action="store_true", help="控制台只打印汇总要点")
    parser.add_argument("--expect-skill", action="store_true",
                        help="要求 ROOT 自身必须是含 SKILL.md 的技能目录（G1 落盘门推荐用法）")
    parser.add_argument("--token-budget", type=int, default=DEFAULT_TOKEN_BUDGET, metavar="N",
                        help=f"SKILL.md 常驻 token 粗估预算（默认 {DEFAULT_TOKEN_BUDGET}，0 表示不检查）")
    parser.add_argument("--version", action="version", version=f"%(prog)s {TOOL_VERSION}")
    args = parser.parse_args(argv)

    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass


    if args.token_budget < 0:
        print(json.dumps({"error": "--token-budget 不得为负数；0 表示不检查", "code": "invalid_token_budget"}, ensure_ascii=False))
        return 2

    root = Path(args.root).expanduser().resolve()
    baseline_path = Path(args.baseline).expanduser() if args.baseline else None
    out_path = Path(args.out).expanduser() if args.out else None
    if not root.is_dir():
        print(json.dumps({"error": f"根目录不存在: {root.as_posix()}"}, ensure_ascii=False))
        return 2
    if args.expect_skill and not is_regular_file(root / "SKILL.md"):
        code = "skill_md_symlink" if (root / "SKILL.md").is_symlink() else "skill_md_missing"
        detail = "SKILL.md 是符号链接，未跟随读取" if code == "skill_md_symlink" else "SKILL.md 缺失：--expect-skill 要求 ROOT 自身为含 SKILL.md 的技能目录"
        print(json.dumps({"error": detail, "code": code}, ensure_ascii=False))
        return 1
    if baseline_path and out_path:
        try:
            same_file = baseline_path.resolve() == out_path.resolve()
            if not same_file and baseline_path.exists() and out_path.exists():
                same_file = os.path.samefile(baseline_path, out_path)
        except (OSError, RuntimeError) as e:
            print(json.dumps({"error": f"无法安全比较 --baseline 与 --out: {e}", "code": "path_comparison_failed"}, ensure_ascii=False))
            return 2
        if same_file:
            print(json.dumps({"error": "--out 不能与 --baseline 指向同一文件；基线是只读历史事实", "code": "baseline_output_collision"}, ensure_ascii=False))
            return 2

    result = build_inventory(root, args.token_budget)

    if out_path:
        try:
            resolved_out = out_path.resolve()
        except (OSError, RuntimeError) as e:
            print(json.dumps({"error": f"无法解析 --out 路径: {e}", "code": "output_path_invalid"}, ensure_ascii=False))
            return 2
        skill_roots = [Path(s["dir"]).resolve() for s in result.get("skills", []) if s.get("dir")]
        if any(is_within(resolved_out, skill_root) for skill_root in skill_roots):
            print(json.dumps({"error": "--out 必须位于已盘点技能目录之外，避免把结果写入技能包", "code": "output_inside_skill"}, ensure_ascii=False))
            return 2

    if baseline_path:
        try:
            old = json.loads(baseline_path.read_text(encoding="utf-8"))
            if not isinstance(old, dict) or "skills" not in old:
                raise ValueError("基线文件不含 skills 字段，不是本脚本的输出")
        except Exception as e:
            print(json.dumps({"error": f"基线文件读取或解析失败: {e}"}, ensure_ascii=False))
            return 2
        result["drift"] = compute_drift(old, result)

    payload = json.dumps(result, ensure_ascii=False, indent=2)
    if out_path:
        try:
            out_path.write_text(payload + "\n", encoding="utf-8")
        except OSError as e:
            print(json.dumps({"error": f"结果写入失败: {e}", "code": "output_write_failed"}, ensure_ascii=False))
            return 2
        print(summarize(result))
        print(f"全量结果已写入: {out_path.as_posix()}")
    elif args.quiet:
        print(summarize(result))
    else:
        print(payload)

    has_error = any(i["level"] == "error" for s in result["skills"] for i in s["compliance"]["issues"])
    return 1 if has_error else 0


if __name__ == "__main__":
    sys.exit(main())
