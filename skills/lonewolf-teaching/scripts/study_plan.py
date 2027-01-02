#!/usr/bin/env python3
"""学习计划与间隔重复排程：确定性计算，交给教学技能做判断。

用法：
  py study_plan.py --goal "学会 SQL 查询优化" --hours-week 6 --weeks 4
  py study_plan.py --goal "..." --hours-week 5 --deadline 2027-01-15 --topics "索引,执行计划,慢查询" --json

输出：每周主题 / 工时 / 可测完成条件 / 复习日期（1-3-7-14-30 天）
退出码：0 成功 / 2 用法错误
"""
import argparse
import json
import sys
from datetime import date, datetime, timedelta

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

# 各阶段的工时配比：概念 / 练习 / 项目 / 复盘
RATIO = {
    "beginner": (0.30, 0.45, 0.15, 0.10),
    "intermediate": (0.20, 0.50, 0.20, 0.10),
    "advanced": (0.15, 0.45, 0.30, 0.10),
}

DEFAULT_PHASES = ["打基础（概念+最小可运行例子）", "核心练习（高频题型/操作）",
                  "综合项目（串起来做一遍）", "查漏复盘（错题与漏洞）"]


def parse_date(s):
    for fmt in ("%Y-%m-%d", "%Y/%m/%d"):
        try:
            return datetime.strptime(s, fmt).date()
        except ValueError:
            continue
    raise argparse.ArgumentTypeError(f"日期格式应为 YYYY-MM-DD：{s}")


def build_plan(goal, hours_week, weeks, level, topics, start, deadline):
    if deadline:
        days = (deadline - start).days
        if days <= 0:
            raise ValueError("截止日期必须晚于开始日期")
        weeks = max(1, -(-days // 7))
    if weeks < 1:
        raise ValueError("周数至少为 1")

    ratio = RATIO[level]
    total = round(hours_week * weeks, 1)

    if topics:
        units = [t.strip() for t in topics.replace("，", ",").split(",") if t.strip()]
    else:
        units = DEFAULT_PHASES

    plan = []
    for i in range(weeks):
        focus = units[i % len(units)] if len(units) <= weeks else units[i]
        w_start = start + timedelta(days=7 * i)
        w_end = w_start + timedelta(days=6)
        split = {
            "概念": round(hours_week * ratio[0], 1),
            "练习": round(hours_week * ratio[1], 1),
            "项目": round(hours_week * ratio[2], 1),
            "复盘": round(hours_week * ratio[3], 1),
        }
        plan.append({
            "week": i + 1,
            "dates": f"{w_start.isoformat()} ~ {w_end.isoformat()}",
            "focus": focus,
            "hours": round(hours_week, 1),
            "split": split,
            "done_when": _done_when(i + 1, focus),
        })

    reviews = []
    for p in plan:
        end = parse_date(p["dates"].split(" ~ ")[1])
        for gap in (1, 3, 7, 14, 30):
            d = end + timedelta(days=gap)
            reviews.append({"date": d.isoformat(), "gap_days": gap,
                            "week": p["week"], "focus": p["focus"],
                            "action": f"不看资料回忆第 {p['week']} 周要点，卡住的记回清单"})
    reviews.sort(key=lambda x: (x["date"], x["week"]))

    return {
        "goal": goal,
        "level": level,
        "start": start.isoformat(),
        "deadline": deadline.isoformat() if deadline else "",
        "weeks": weeks,
        "hours_week": hours_week,
        "total_hours": total,
        "plan": plan,
        "reviews": reviews,
    }


def _done_when(week, focus):
    return [
        f"能用一句话说清「{focus}」解决什么问题",
        "独立完成一套练习，不看答案，错题记入清单",
        "把本周产出放进同一个可运行的作品里",
    ]


def main(argv=None):
    ap = argparse.ArgumentParser(description="学习计划与间隔重复排程")
    ap.add_argument("--goal", required=True)
    ap.add_argument("--hours-week", type=float, default=5.0)
    ap.add_argument("--weeks", type=int, default=4)
    ap.add_argument("--deadline", type=parse_date, default=None)
    ap.add_argument("--level", choices=list(RATIO), default="intermediate")
    ap.add_argument("--topics", default="")
    ap.add_argument("--start", type=parse_date, default=None)
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--out", default="")
    args = ap.parse_args(argv)

    if args.hours_week <= 0:
        print("每周工时必须大于 0", file=sys.stderr)
        return 2

    try:
        data = build_plan(args.goal, args.hours_week, args.weeks, args.level,
                          args.topics, args.start or date.today(), args.deadline)
    except ValueError as exc:
        print(str(exc), file=sys.stderr)
        return 2

    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    if args.json:
        print(json.dumps(data, ensure_ascii=False, indent=2))
        return 0

    print(f"目标：{data['goal']}")
    print(f"周期：{data['start']} 起，{data['weeks']} 周，每周 {data['hours_week']} 小时，合计 {data['total_hours']} 小时")
    print(f"难度：{data['level']}\n")
    for p in data["plan"]:
        print(f"第 {p['week']} 周  {p['dates']}  {p['hours']}h")
        print(f"  主题：{p['focus']}")
        print(f"  分配：概念 {p['split']['概念']}h / 练习 {p['split']['练习']}h / "
              f"项目 {p['split']['项目']}h / 复盘 {p['split']['复盘']}h")
        for i, c in enumerate(p["done_when"], 1):
            print(f"  完成条件{i}：{c}")
        print()
    print("复习日期（1-3-7-14-30 天）：")
    for r in data["reviews"]:
        print(f"  {r['date']}  D+{r['gap_days']:<2} 第{r['week']}周 · {r['focus']}")
    if args.out:
        print(f"\n已写入 {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
