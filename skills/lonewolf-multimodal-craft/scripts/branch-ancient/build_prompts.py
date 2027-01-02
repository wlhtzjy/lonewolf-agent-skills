#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""episode.json -> prompts/*.txt，并做机械校验。纯标准库，无第三方依赖。

用法:
    python build_prompts.py <EP目录>

退出码:
    0  全部通过
    1  校验失败（会逐条打印问题，不写文件）
    2  参数或文件错误
"""

import json
import os
import re
import sys

ACTING = "所有人都把这件事当成再平常不过的日常，表情自然、不夸张、不看镜头。"
LOOK = (
    "画面质感：看起来像 1990 年代电视历史纪录片里的情景再现，用 16 毫米胶片拍摄。"
    "画面偏暖、焦点很软，亮部过曝发白，暗部发灰，宽容度低，颜色淡淡往外渗，"
    "镜头手持、偶尔自动对焦来回找。不要高清锐利的现代数码画面，不要电影级调色。"
    "无字幕，无文字，无水印，无品牌标志，无汉字。"
)
BANNED = ["grain", "颗粒", "电影感", "8k", "高清", "固定机位", "复古滤镜", "慢动作", "升格", "胶片感"]
TIME_RE = re.compile(r"(\d+(?:\.\d+)?)\s*[–\-—~～至]\s*(\d+(?:\.\d+)?)")


def load_episode(ep_dir):
    path = os.path.join(ep_dir, "episode.json")
    if not os.path.exists(path):
        sys.exit("找不到 %s" % path)
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def parse_span(text):
    m = TIME_RE.search(text or "")
    if not m:
        return None
    return float(m.group(1)), float(m.group(2))


def validate(ep):
    errs, warns = [], []
    p = ep.get("protagonist") or {}
    for key in ("name", "match", "ref_prompt"):
        if not str(p.get(key, "")).strip():
            errs.append("protagonist.%s 为空" % key)
    shots = ep.get("shots") or []
    if not shots:
        errs.append("shots 为空")
    if len(shots) != 8:
        warns.append("shots 有 %d 条，标准结构是 8 条" % len(shots))

    for s in shots:
        sid = s.get("id", "??")
        tag = "%s %s" % (sid, s.get("name", ""))
        for key in ("name", "gag", "contrast", "result", "camera"):
            if not str(s.get(key, "")).strip():
                errs.append("%s: 缺字段 %s" % (tag, key))
        dur = s.get("duration")
        if not isinstance(dur, (int, float)) or dur <= 0:
            errs.append("%s: duration 必须是正数" % tag)
            continue
        beats = s.get("beats") or []
        if len(beats) not in (3, 4):
            warns.append("%s: 机位 %d 个，标准是 3~4 个" % (tag, len(beats)))
        prev_end = 0.0
        for i, b in enumerate(beats):
            span = parse_span(b.get("t", ""))
            if span is None:
                errs.append("%s 机位%d: 时间段写成 0–2 这样的格式" % (tag, i + 1))
                continue
            st, en = span
            if en <= st:
                errs.append("%s 机位%d: 结束秒数必须大于开始" % (tag, i + 1))
            if abs(st - prev_end) > 0.01:
                errs.append("%s 机位%d: 开始 %.2f 与上一段结束 %.2f 不相接" % (tag, i + 1, st, prev_end))
            if not str(b.get("text", "")).strip():
                errs.append("%s 机位%d: 动作为空" % (tag, i + 1))
            prev_end = en
        if beats and abs(prev_end - float(dur)) > 0.01:
            errs.append("%s: 机位合计 %.2f 秒，与 duration %.2f 不一致" % (tag, prev_end, float(dur)))

    blob = json.dumps(ep, ensure_ascii=False).lower()
    for w in BANNED:
        for m in re.finditer(re.escape(w), blob):
            head = blob[max(0, m.start() - 3):m.start()]
            if any(neg in head for neg in ("不", "无", "没", "非", "别", "免")):
                continue  # 否定句放行：不要颗粒、无文字
            errs.append("出现禁用词「%s」（见 references/branch-ancient-modern-life/references/04-shots-and-prompts.md 的禁用词表）" % w)
            break
    return errs, warns


def ref_line(ep, shot):
    p = ep["protagonist"]
    if shot.get("ref_line"):
        return shot["ref_line"].strip()
    return "@图片1 是%s，%s的%s和 @图片1 完全一样。" % (p["name"], p.get("pronoun", "他"), p["match"])


def build_body(ep, shot):
    lines = [ref_line(ep, shot)]
    for i, b in enumerate(shot["beats"], 1):
        span = parse_span(b["t"])
        lines.append("镜头%d（%s–%s 秒）：%s" % (i, fmt(span[0]), fmt(span[1]), b["text"].strip()))
    lines.append(ACTING)
    lines.append(LOOK)
    return "\n".join(lines)


def fmt(x):
    s = ("%.2f" % x).rstrip("0").rstrip(".")
    return s


def main():
    if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help"):
        print("用法: python build_prompts.py <EP目录>")
        print("纯标准库，离线可跑；读 <EP目录>/episode.json，写 prompts/*.txt。")
        sys.exit(0 if len(sys.argv) >= 2 else 2)
    ep_dir = os.path.abspath(sys.argv[1])
    ep = load_episode(ep_dir)

    errs, warns = validate(ep)
    for w in warns:
        print("[提醒] " + w)
    if errs:
        print("\n校验未通过，共 %d 处：" % len(errs))
        for e in errs:
            print("  - " + e)
        return 1

    out_dir = os.path.join(ep_dir, "prompts")
    os.makedirs(out_dir, exist_ok=True)
    name = ep["protagonist"]["name"]
    aspect = ep.get("aspect", "4:3")

    with open(os.path.join(out_dir, "00_参考图.txt"), "w", encoding="utf-8") as f:
        f.write("【人物参考图】%s\n" % name)
        f.write("【用途】只用来认人，不是首帧图；不传进视频，只作为 @图片1 上传。\n")
        f.write("【存成】refs/protagonist.png\n")
        f.write("———————— 以下整段复制到出图工具 ————————\n")
        f.write(ep["protagonist"]["ref_prompt"].strip() + "\n")

    written = []
    for shot in ep["shots"]:
        dur = shot["duration"]
        header = (
            "【镜头】%s %s　【梗】%s\n"
            "【设置】图生视频，只上传 @图片1 = %s参考图；比例 %s；时长 %s 秒（必须与下面写的秒数一致）；先低分辨率试\n"
            "【下载后存成】clips/%s_%s.mp4\n"
            "———————— 以下整段复制到生成工具 ————————\n"
        ) % (shot["id"], shot["name"], shot["gag"], name, aspect, fmt(float(dur)), shot["id"], shot["name"])
        path = os.path.join(out_dir, "%s_%s.txt" % (shot["id"], shot["name"]))
        with open(path, "w", encoding="utf-8") as f:
            f.write(header + build_body(ep, shot) + "\n")
        written.append(os.path.basename(path))

    print("已写出 %d 份提示词到 %s" % (len(written) + 1, out_dir))
    for w in written:
        print("  " + w)
    print("\n梗表：")
    print("| # | 梗 | 对照物 | 结果 |")
    for s in ep["shots"]:
        print("| %s | %s | %s | %s |" % (s["id"], s["gag"], s["contrast"], s["result"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())