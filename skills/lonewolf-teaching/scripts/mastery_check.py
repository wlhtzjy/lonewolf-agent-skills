#!/usr/bin/env python3
"""掌握度评分：按关键词覆盖率打分，输出薄弱主题与下一步动作。

不做语义评判，只做确定性覆盖度计算——判卷的"为什么"仍由教学技能给人看。
用法：
  py mastery_check.py answers.json
  py mastery_check.py answers.json --json --pass 0.8
  py mastery_check.py --demo
输入 JSON：
  {"items":[{"id":"q1","topic":"索引","expected":["B树","回表"],"answer":"..."}]}
  expected 也可以写成字符串，此时按"答案是否包含该串"计 1 或 0。
退出码：0 正常 / 2 用法或文件错误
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

DEMO = {
    "items": [
        {"id": "q1", "topic": "索引", "expected": ["B树", "回表"], "answer": "MySQL 用 B+树存索引，二级索引要回表"},
        {"id": "q2", "topic": "索引", "expected": ["覆盖索引", "避免回表"], "answer": "覆盖索引可以避免回表"},
        {"id": "q3", "topic": "执行计划", "expected": ["explain", "type", "rows"], "answer": "用 explain 看 type 和 rows"},
        {"id": "q4", "topic": "慢查询", "expected": ["慢查询日志", "long_query_time"], "answer": "开慢查询日志"},
    ]
}


def norm(s):
    return re.sub(r"\s+", "", str(s)).lower()


def score_item(item):
    expected = item.get("expected", [])
    answer = norm(item.get("answer", ""))
    if isinstance(expected, str):
        expected = [expected]
    if not expected:
        return 0.0, [], []
    hit, miss = [], []
    for kw in expected:
        (hit if norm(kw) in answer else miss).append(kw)
    return round(len(hit) / len(expected), 3), hit, miss


def level(score, threshold):
    if score >= threshold:
        return "掌握"
    if score >= threshold * 0.6:
        return "半懂"
    return "未掌握"


NEXT = {
    "掌握": "进入下一主题，隔 3 天做一次回忆测试",
    "半懂": "补缺口：把漏掉的关键词逐个讲清，再答一遍",
    "未掌握": "回到最小例子重学，先能复述再做题",
}


def main(argv=None):
    ap = argparse.ArgumentParser(description="掌握度评分")
    ap.add_argument("file", nargs="?", help="作答 JSON；用 --demo 时不需要")
    ap.add_argument("--demo", action="store_true")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--pass", dest="threshold", type=float, default=0.8, help="判为掌握的覆盖率阈值")
    args = ap.parse_args(argv)

    if args.demo:
        data = DEMO
    elif not args.file:
        print("需要作答 JSON 文件，或用 --demo", file=sys.stderr)
        return 2
    else:
        try:
            with open(args.file, encoding="utf-8") as f:
                data = json.load(f)
        except FileNotFoundError:
            print(f"找不到文件：{args.file}", file=sys.stderr)
            return 2
        except json.JSONDecodeError as exc:
            print(f"JSON 解析失败：{exc}", file=sys.stderr)
            return 2

    items = data.get("items") or []
    if not items:
        print("items 为空，没有可评的内容", file=sys.stderr)
        return 2

    rows, topics = [], {}
    for it in items:
        score, hit, miss = score_item(it)
        lv = level(score, args.threshold)
        topic = it.get("topic") or "(未分类)"
        topics.setdefault(topic, []).append(score)
        rows.append({
            "id": it.get("id", ""), "topic": topic, "score": score,
            "level": lv, "hit": hit, "miss": miss,
            "next": NEXT[lv],
        })

    summary = []
    for topic, scores in topics.items():
        avg = round(sum(scores) / len(scores), 3)
        summary.append({
            "topic": topic, "items": len(scores), "mastery": avg,
            "level": level(avg, args.threshold),
            "weak": [r["miss"] for r in rows if r["topic"] == topic and r["miss"]],
        })
    summary.sort(key=lambda x: x["mastery"])

    overall = round(sum(r["score"] for r in rows) / len(rows), 3)
    result = {"overall": overall, "threshold": args.threshold,
              "items": rows, "topics": summary}

    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0

    print(f"{'题号':<8}{'主题':<10}{'覆盖':>6}  {'判定'}")
    for r in rows:
        print(f"{r['id']:<8}{r['topic']:<10}{r['score']:>6}  {r['level']}")
        if r["miss"]:
            print(f"        漏掉：{'、'.join(r['miss'])}")
    print(f"\n总体覆盖 {overall}（阈值 {args.threshold}）")
    print("\n主题掌握度（弱到强）：")
    for t in summary:
        print(f"  {t['topic']:<10}{t['mastery']:>6}  {t['level']}")
    weak = [t for t in summary if t["level"] != "掌握"]
    if weak:
        print("\n下一步：")
        for t in weak[:3]:
            print(f"  {t['topic']}：{NEXT[t['level']]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
