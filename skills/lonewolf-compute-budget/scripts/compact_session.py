# -*- coding: utf-8 -*-
"""
孤狼算力管家（lonewolf-compute-budget）· 确定性会话压缩器（保真优先）
用法: python compact_session.py <session.json> <ledger_dir> <out.json>
      python compact_session.py --verify <out.json> [--ledger-root DIR]
输入格式: JSON 顶层含 messages 数组；每项含 text 字符串，i/role/kind 可选；bytes 不需要提供，按 UTF-8 实测。
结构化错误标记、已识别诊断特征、用户/助手文本与 pinned/referenced 项原样保留；错误识别是模式匹配，不承诺识别任意未知文本。

规则（全部确定性，无 LLM、无时间戳，同输入同字节）：
- 用户/助手文本逐字保留；pinned（首条+末6条）永不触碰
- 错误保留：结构化信号（is_error/error/kind）优先；无结构化信号时匹配中英文错误词、常见网络错误码与堆栈行。未结构化的长工具文本默认保留；仅确认无误且可压缩后才可加 --allow-unstructured。结构化 JSON 仍可能含规则无法识别的语义错误。
- 工具输出：全文按内容哈希落库（相同内容只存一份），压缩件只留调用签名+哈希指针
- 压缩件瘦身：紧凑 JSON、无缩进；指针集中为 ledger_root + 哈希；文本消息只留 i/role/kind/text
- ledger_root 按传入路径原样记录（支持相对路径，统一正斜杠）；--verify 可用 --ledger-root 重定位
- 两道闸：按整文件字节差计算，削减 <25% 原样返回（exit code 3，且不写新 ledger/out）；payload 与整文件口径分别打印；恢复指针写进产物
- 空载荷（before=0）不产出压缩件，exit code 3
- fail-open：任一环节异常即打印原因并退出码 1，不产出压缩件，调用方继续用原文
- --verify：取回失败退出码 5（=无可逆性，禁止使用该压缩件）；清单不一致单独报告，通过数不为负
退出码: 0 成功；1 fail-open；2 参数错误或输入/输出指向同一文件；3 文件级削减不足而回退；5 取回失败。--help 退出码 0。
"""
import argparse
import hashlib
import json
import os
import re
import sys
import tempfile

ERROR_TEXT_EN = re.compile(r"\b(?:error|exception|failed|failure|fatal|critical|panic|segfault|timeout|timed\s+out|time\s+out|connection\s+reset|reset\s+by\s+peer|socket\s+hang\s+up|connection\s+refused|upstream\s+reset|unavailable|not\s+found|permission\s+denied|rate\s+limit|terminated|aborted)\b", re.I)
ERROR_TEXT_ZH = re.compile(r"错误|失败|异常|超时|拒绝|无法|报错|故障|错误码|出错|连接重置|连接断开|连接拒绝|上游失败")
ERROR_CODE = re.compile(r"\b(?:ECONN[A-Z]+|ETIMEDOUT|EPIPE|ENOTFOUND|EHOST[A-Z]+|EAI_[A-Z_]+|HTTP\s*[45]\d{2}|(?:status|status_code)\s*[:=]?\s*[45]\d{2})\b", re.I)
STACK_TRACE = re.compile(r"(?im)^\s*(?:Traceback \(most recent call last\):|File .+, line \d+|at .+\(.+\)|Caused by:|Exception in thread )")
REF_RE = re.compile(r"^(?:[0-9a-f]{16}|[0-9a-f]{64})$")
TEXT_ROLES = {"user", "assistant", "system", "developer"}


def looks_like_error(m, text):
    if m.get("is_error") is True or bool(m.get("error")):
        return True
    if m.get("kind") in {"error", "tool_error"}:
        return True
    return bool(ERROR_TEXT_EN.search(text) or ERROR_TEXT_ZH.search(text)
                or ERROR_CODE.search(text) or STACK_TRACE.search(text))


def is_json_payload(text):
    try:
        json.loads(text)
        return True
    except (json.JSONDecodeError, TypeError, ValueError):
        return False


def same_file_path(src, out):
    src_real = os.path.normcase(os.path.realpath(os.path.abspath(src)))
    out_real = os.path.normcase(os.path.realpath(os.path.abspath(out)))
    if src_real == out_real:
        return True
    if os.path.exists(src) and os.path.exists(out):
        try:
            return os.path.samefile(src, out)
        except OSError:
            return False
    return False


def safe_ref_path(root, ref):
    if not isinstance(ref, str) or not REF_RE.fullmatch(ref):
        return None
    root_real = os.path.normcase(os.path.realpath(os.path.abspath(root)))
    candidate = os.path.join(root_real, ref + ".txt")
    candidate_real = os.path.normcase(os.path.realpath(candidate))
    try:
        if os.path.commonpath((root_real, candidate_real)) != root_real:
            return None
    except ValueError:
        return None
    if os.path.islink(candidate) or not os.path.isfile(candidate_real):
        return None
    return candidate_real


def write_atomic_text(path, text):
    parent = os.path.dirname(os.path.abspath(path)) or "."
    fd, temp_path = tempfile.mkstemp(prefix=".lonewolf-", dir=parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
        os.link(temp_path, path)
    finally:
        try:
            os.unlink(temp_path)
        except OSError:
            pass


def compact(src, ledger, out, allow_unstructured=False):
    if same_file_path(src, out):
        print("拒绝压缩：输入与输出指向同一文件", file=sys.stderr)
        return 2
    if os.path.lexists(out):
        print("拒绝压缩：输出文件已存在，拒绝覆盖", file=sys.stderr)
        return 2
    source_bytes = os.path.getsize(src)
    with open(src, encoding="utf-8") as f:
        d = json.load(f)
    if not isinstance(d, dict):
        raise ValueError("session.json 顶层必须是对象")
    reserved = {"restore", "payload_scope", "payload_before", "payload_after", "reduction_pct", "file_bytes_before", "downgrade_level"}
    if reserved.intersection(d):
        raise ValueError("输入已含压缩产物字段；请使用未压缩原文件")
    msgs = d.get("messages")
    if not isinstance(msgs, list):
        raise ValueError("session.json 必须包含 messages 数组")
    texts = []
    reserved_message_fields = {"ref", "orig_bytes", "call_truncated", "call_chars"}
    for idx, m in enumerate(msgs):
        if not isinstance(m, dict) or not isinstance(m.get("text", ""), str):
            raise ValueError("messages[%d].text 必须是字符串" % idx)
        if reserved_message_fields.intersection(m):
            raise ValueError("messages[%d] 已含压缩产物字段；请使用未压缩原文件" % idx)
        texts.append(m.get("text", ""))
    n = len(msgs)
    pinned = {0} | set(range(max(0, n - 6), n))
    content_bytes = sum(len(text.encode("utf-8")) for text in texts)
    if content_bytes == 0:
        print("空载荷（0 B），无可压缩内容，回退原文（不产出压缩件）")
        return 3
    ledger_arg = str(ledger).replace("\\", "/")
    ledger_abs = os.path.abspath(ledger)
    kept, refs, pending = [], {}, {}
    for idx, m in enumerate(msgs):
        text = texts[idx]
        role = m.get("role", "unknown")
        kind = m.get("kind", "tool")
        retain = (kind == "text" or role in TEXT_ROLES or idx in pinned
                  or m.get("pinned") is True or m.get("referenced") is True
                  or (kind != "text" and len(text.encode("utf-8")) <= 200)
                  or looks_like_error(m, text)
                  or (kind != "text" and len(text.encode("utf-8")) > 200
                      and not allow_unstructured and not is_json_payload(text)))
        if retain:
            kept.append(dict(m))
            continue
        h = hashlib.sha256(text.encode("utf-8")).hexdigest()
        if h not in refs:
            p = os.path.join(ledger_abs, h + ".txt")
            if os.path.lexists(p):
                if os.path.islink(p) or not os.path.isfile(p):
                    raise ValueError("恢复文件不是普通文件")
                with open(p, "rb") as f:
                    existing = f.read()
                if existing != text.encode("utf-8"):
                    raise ValueError("现有恢复文件内容与引用哈希不一致")
            else:
                pending[h] = text
            refs[h] = len(text.encode("utf-8"))
        call = m.get("call")
        if not isinstance(call, str) or not call:
            call = text.split("\n", 1)[0]
        call_chars = len(call)
        truncated = call_chars > 200
        if truncated:
            call = call[:197] + "..."
        compacted = {key: value for key, value in m.items() if key != "text"}
        compacted["call"] = call
        compacted["ref"] = h
        compacted["orig_bytes"] = len(text.encode("utf-8"))
        if truncated:
            compacted["call_truncated"] = True
            compacted["call_chars"] = call_chars
        kept.append(compacted)
    if not refs:
        print("没有可恢复引用，回退原文（不产出压缩件或新落库文件）")
        return 3
    payload_before = len(json.dumps(msgs, ensure_ascii=False, separators=(",", ":")).encode("utf-8"))
    payload_after = len(json.dumps(kept, ensure_ascii=False, separators=(",", ":")).encode("utf-8"))
    payload_reduction = (payload_before - payload_after) / payload_before
    artifact = {
        "session_id": d.get("session_id", ""),
        "session_id_present": "session_id" in d,
        "source_metadata": {k: v for k, v in d.items() if k not in ("session_id", "messages")},
        "payload_scope": "messages_array_json_bytes",
        "payload_before": payload_before, "payload_after": payload_after,
        "reduction_pct": round(payload_reduction * 100, 2),
        "file_bytes_before": source_bytes,
        "downgrade_level": 0,
        "restore": {"ledger_root": ledger_arg,
                    "note": "按 ref 取 <ledger_root>/<ref>.txt 逐字放回；文本消息本身未动；相对路径相对当前工作目录解析",
                    "refs": refs},
        "messages": kept,
    }
    blob = json.dumps(artifact, ensure_ascii=False, separators=(",", ":"))
    blob_bytes = blob.encode("utf-8")
    file_reduction = (source_bytes - len(blob_bytes)) / source_bytes
    if file_reduction < 0.25:
        print("文件级削减 %.2f%% < 25%%（payload %.2f%%）；回退原文，未写入压缩件或新落库文件"
              % (file_reduction * 100, payload_reduction * 100))
        return 3
    out_real = os.path.normcase(os.path.realpath(os.path.abspath(out)))
    for h in refs:
        ref_path = os.path.join(ledger_abs, h + ".txt")
        ref_real = os.path.normcase(os.path.realpath(ref_path))
        if out_real == ref_real or (os.path.exists(out) and os.path.exists(ref_path)
                                    and os.path.samefile(out, ref_path)):
            raise ValueError("输出路径不能覆盖恢复文件")
    ledger_was_dir = os.path.isdir(ledger_abs)
    created = []
    try:
        os.makedirs(ledger_abs, exist_ok=True)
        for h, text in pending.items():
            p = os.path.join(ledger_abs, h + ".txt")
            if os.path.lexists(p):
                if os.path.islink(p) or not os.path.isfile(p):
                    raise ValueError("恢复文件不是普通文件")
                with open(p, "rb") as f:
                    existing = f.read()
                if existing != text.encode("utf-8"):
                    raise ValueError("现有恢复文件内容与引用哈希不一致")
                continue
            write_atomic_text(p, text)
            created.append(p)
        write_atomic_text(out, blob)
    except Exception:
        for p in created:
            try:
                if not os.path.islink(p) and os.path.isfile(p):
                    with open(p, "rb") as f:
                        stored = f.read()
                    if stored == pending[os.path.basename(p)[:-4]].encode("utf-8"):
                        os.unlink(p)
            except OSError:
                pass
        if not ledger_was_dir:
            try:
                os.rmdir(ledger_abs)
            except OSError:
                pass
        raise
    disk = os.path.getsize(out)
    file_reduction = (source_bytes - disk) / source_bytes
    print("payload %d -> %d B（削减 %.2f%%）；文件 %d -> %d B（文件级缩减 %.2f%%）；落库 %d 份（去重后）"
          % (payload_before, payload_after, payload_reduction * 100, source_bytes, disk,
             file_reduction * 100, len(refs)))
    return 0


def verify(out, ledger_root=None):
    try:
        with open(out, encoding="utf-8") as f:
            art = json.load(f)
    except (OSError, UnicodeError, json.JSONDecodeError):
        print("取回失败: 压缩件缺失、不可读或格式无效")
        return 5
    restore = art.get("restore") if isinstance(art, dict) else None
    if not isinstance(restore, dict):
        print("取回失败: 恢复清单格式无效")
        return 5
    root = ledger_root if ledger_root is not None else restore.get("ledger_root")
    refs = restore.get("refs")
    if not isinstance(root, str) or not isinstance(refs, dict):
        print("取回失败: 恢复目录或引用清单格式无效")
        return 5
    if not refs:
        print("取回失败: 恢复清单为空，没有可验证引用")
        return 5
    if not refs:
        print("取回失败: 恢复清单没有可验证引用")
        return 5
    messages = art.get("messages")
    if not isinstance(messages, list):
        print("取回失败: 压缩件 messages 必须是数组")
        return 5
    if any(not isinstance(m, dict) for m in messages):
        print("取回失败: messages 元素必须是对象")
        return 5
    if any("ref" in m and not isinstance(m["ref"], str) for m in messages):
        print("取回失败: messages 中的 ref 必须是字符串")
        return 5
    message_refs = {m["ref"] for m in messages if "ref" in m}
    failures = []
    if message_refs != set(refs):
        failures.append("压缩件引用与恢复清单不一致")
        print("取回失败: 压缩件引用与恢复清单不一致（单独计数，不影响逐 ref 校验）")
    passed = 0
    for h, n in refs.items():
        p = safe_ref_path(root, h)
        if p is None or not isinstance(n, int) or isinstance(n, bool) or n < 0:
            print("取回失败: 非法 ref 或恢复路径")
            failures.append("非法 ref")
            continue
        try:
            with open(p, "rb") as f:
                raw = f.read()
            raw.decode("utf-8")
        except (OSError, UnicodeError):
            print("取回失败: 恢复文件缺失或不可读")
            failures.append("恢复文件不可读")
            continue
        digest = hashlib.sha256(raw).hexdigest()
        if not (digest == h or (len(h) == 16 and digest[:16] == h)):
            print("取回失败: 恢复文件哈希不符")
            failures.append("哈希不符")
        elif len(raw) != n:
            print("取回失败: 恢复文件字节数不符")
            failures.append("字节数不符")
        else:
            passed += 1
    print("取回冒烟: %d/%d 通过" % (passed, len(refs)))
    if failures:
        print("取回冒烟未通过（失败 %d 项），禁止使用该压缩件" % len(failures))
    return 5 if failures else 0


def build_parser():
    p = argparse.ArgumentParser(
        prog="compact_session.py",
        description="确定性会话压缩器：用户文本、结构化与可识别错误原样保留；长文本只压缩并留恢复指针。")
    p.add_argument("src", nargs="?", help="session.json（顶层含 messages 数组）")
    p.add_argument("ledger", nargs="?", help="落库目录（支持相对路径）")
    p.add_argument("out", nargs="?", help="压缩件输出路径")
    p.add_argument("--verify", metavar="OUT", help="取回冒烟：逐 ref 校验原文存在且哈希一致")
    p.add_argument("--ledger-root", metavar="DIR", help="配合 --verify：重定位落库目录（覆盖产物内记录）")
    p.add_argument("--allow-unstructured", action="store_true", help="仅在确认长纯文本为非错误且可压缩时启用")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        if args.verify:
            if args.src or args.ledger or args.out:
                print("--verify 只接受压缩件路径", file=sys.stderr)
                return 2
            return verify(args.verify, args.ledger_root)
        if not (args.src and args.ledger and args.out):
            build_parser().print_usage(sys.stderr)
            return 2
        return compact(args.src, args.ledger, args.out, args.allow_unstructured)
    except Exception as e:
        print("fail-open：%s，回退原文" % e)
        return 1


if __name__ == "__main__":
    sys.exit(main())
