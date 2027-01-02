#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""按剪辑表把 clips/ 拼成成片。需要 ffmpeg。

用法:
    python assemble.py <EP目录> [--aspect 4:3] [--no-clean] [--no-vertical]

做四件事:
 1. 按 work/cuts.json 的入出点逐段裁切、统一规格
 2. 顺序拼接
 3. 配乐（音乐为主，现场声 -10 dB）、结尾定格 0.6 秒、淡出
 4. 出主比例带歌版 / 只有现场声版 / 9:16 竖版

ffmpeg 找不到时：设置环境变量 FFMPEG 指向本机 ffmpeg 可执行文件，或把 ffmpeg 所在目录加入 PATH；本脚本不安装任何第三方包。
"""

import json
import os
import re
import shutil
import subprocess
import sys

ASPECTS = {"4:3": (1440, 1080), "16:9": (1920, 1080), "9:16": (1080, 1920), "1:1": (1080, 1080)}
HOLD = 0.6
FADE = 0.35


def find_ffmpeg():
    env = os.environ.get("FFMPEG")
    if env and os.path.exists(env):
        return env
    p = shutil.which("ffmpeg")
    if p:
        return p
    return None


def run(cmd, quiet=True):
    r = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if r.returncode != 0:
        tail = r.stderr.decode("utf-8", "ignore").strip().splitlines()[-6:]
        raise RuntimeError("命令失败：%s\n%s" % (" ".join(cmd[:6]) + " …", "\n".join(tail)))
    return r.stderr.decode("utf-8", "ignore")


def probe(path, ffmpeg):
    """返回 (时长, 是否有音轨)。"""
    r = subprocess.run([ffmpeg, "-hide_banner", "-i", path], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    txt = r.stderr.decode("utf-8", "ignore")
    m = re.search(r"Duration:\s*(\d+):(\d+):(\d+\.?\d*)", txt)
    dur = 0.0
    if m:
        dur = int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3))
    has_audio = "Audio:" in txt
    return dur, has_audio


def load(ep_dir):
    with open(os.path.join(ep_dir, "episode.json"), "r", encoding="utf-8") as f:
        ep = json.load(f)
    cuts_path = os.path.join(ep_dir, "work", "cuts.json")
    if not os.path.exists(cuts_path):
        plan_py = os.path.join(os.path.dirname(os.path.abspath(__file__)), "beat_tool.py")
        subprocess.run([sys.executable, plan_py, ep_dir, "--plan"], check=True)
    with open(cuts_path, "r", encoding="utf-8") as f:
        cuts = json.load(f)
    return ep, cuts


def main():
    argv = sys.argv[1:]
    if "-h" in argv or "--help" in argv:
        print("用法: python assemble.py <EP目录> [--aspect 4:3] [--no-clean] [--no-vertical]")
        print("纯标准库；需要本机有 ffmpeg。")
        return 0
    rest, flags, aspect_opt = [], [], None
    i = 0
    while i < len(argv):
        a = argv[i]
        if a.startswith("--aspect="):
            aspect_opt = a.split("=", 1)[1]
        elif a == "--aspect" and i + 1 < len(argv):
            aspect_opt = argv[i + 1]
            i += 1
        elif a.startswith("--"):
            flags.append(a)
        else:
            rest.append(a)
        i += 1
    if not rest:
        sys.exit("用法: python assemble.py <EP目录> [--aspect 4:3] [--no-clean] [--no-vertical]")
    ep_dir = os.path.abspath(rest[0])
    ff = find_ffmpeg()
    if not ff:
        sys.exit("找不到 ffmpeg。请把 ffmpeg 所在目录加入 PATH，或设置环境变量 FFMPEG 指向可执行文件。")

    ep, cuts = load(ep_dir)
    aspect = aspect_opt or ep.get("aspect", "4:3")
    if aspect not in ASPECTS:
        sys.exit("不支持的比例 %s，可选：%s" % (aspect, "、".join(ASPECTS)))
    W, H = ASPECTS[aspect]

    shots = {s["id"]: s for s in ep["shots"]}
    work = os.path.join(ep_dir, "work")
    seg_dir = os.path.join(work, "seg")
    os.makedirs(seg_dir, exist_ok=True)
    os.makedirs(os.path.join(ep_dir, "final"), exist_ok=True)

    # 1. 逐段裁切
    segs, total = [], 0.0
    for cut in cuts["cuts"]:
        sid = cut["id"]
        shot = shots[sid]
        src = os.path.join(ep_dir, shot["file"])
        if not os.path.exists(src):
            sys.exit("缺片段：%s" % src)
        src_dur, has_audio = probe(src, ff)
        for k, (a, b) in enumerate(cut["pieces"]):
            if b > src_dur + 0.05:
                print("[提醒] %s 只有 %.2f 秒，入出点 %.2f–%.2f 已裁到片尾" % (sid, src_dur, a, b))
                b = max(a + 0.4, src_dur - 0.02)
            out = os.path.join(seg_dir, "%s_%02d.mp4" % (sid, k))
            vf = ("scale=%d:%d:force_original_aspect_ratio=decrease,"
                  "pad=%d:%d:(ow-iw)/2:(oh-ih)/2,setsar=1,fps=30" % (W, H, W, H))
            cmd = [ff, "-y", "-ss", "%.3f" % a, "-t", "%.3f" % (b - a), "-i", src]
            if has_audio:
                cmd += ["-map", "0:v:0", "-map", "0:a:0", "-c:a", "aac", "-ar", "48000", "-ac", "2"]
            else:
                cmd += ["-f", "lavfi", "-i", "anullsrc=channel_layout=stereo:sample_rate=48000",
                        "-map", "0:v:0", "-map", "1:a:0", "-shortest",
                        "-c:a", "aac", "-ar", "48000", "-ac", "2"]
            cmd += ["-vf", vf, "-c:v", "libx264", "-crf", "18", "-preset", "veryfast",
                    "-pix_fmt", "yuv420p", "-movflags", "+faststart", out]
            run(cmd)
            segs.append(out)
            total += b - a

    # 2. 拼接
    lst = os.path.join(work, "concat.txt")
    with open(lst, "w", encoding="utf-8") as f:
        for s in segs:
            f.write("file '%s'\n" % s.replace("\\", "/").replace("'", "'\\''"))
    master = os.path.join(work, "master.mp4")
    run([ff, "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", master])

    # 3. 成片
    slug = ep.get("slug") or ep.get("title") or "episode"
    music = ep.get("music") or {}
    music_path = None
    mfile = music.get("file")
    if mfile:
        cand = mfile if os.path.isabs(mfile) else os.path.join(ep_dir, mfile)
        if os.path.exists(cand):
            music_path = cand
    music_in = float(music.get("in") or 0)
    duck = float(music.get("duck") or 0.32)
    dur = total + HOLD
    fade_st = max(0.0, dur - FADE)

    def finish(out_path, with_music):
        vf = "tpad=stop_mode=clone:stop_duration=%.2f,fade=t=out:st=%.2f:d=%.2f" % (HOLD, fade_st, FADE)
        cmd = [ff, "-y", "-i", master]
        if with_music and music_path:
            cmd += ["-stream_loop", "-1", "-i", music_path]
            fc = ("[0:v]%s[v];"
                  "[0:a]volume=%.2f[a0];"
                  "[1:a]atrim=start=%.3f,asetpts=PTS-STARTPTS,volume=1.0[a1];"
                  "[a0][a1]amix=inputs=2:duration=first:normalize=0,apad=pad_dur=%.2f,"
                  "afade=t=out:st=%.2f:d=%.2f[a]" % (vf, duck, music_in, HOLD, fade_st, FADE))
        else:
            fc = "[0:v]%s[v];[0:a]apad=pad_dur=%.2f,afade=t=out:st=%.2f:d=%.2f[a]" % (vf, HOLD, fade_st, FADE)
        cmd += ["-filter_complex", fc, "-map", "[v]", "-map", "[a]",
                "-c:v", "libx264", "-crf", "19", "-preset", "medium", "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-b:a", "192k", "-r", "30", "-movflags", "+faststart", out_path]
        run(cmd)

    tag = aspect.replace(":", "x")
    main_out = os.path.join(ep_dir, "final", "%s_%s.mp4" % (slug, tag))
    if music_path:
        finish(main_out, True)
        if "--no-clean" not in flags:
            finish(os.path.join(ep_dir, "final", "%s_%s_clean.mp4" % (slug, tag)), False)
    else:
        print("[提醒] 没有可用音乐，只出「只有现场声」的版本")
        finish(main_out, False)

    # 4. 竖版
    if "--no-vertical" not in flags and aspect != "9:16":
        vert = os.path.join(ep_dir, "final", "%s_9x16.mp4" % slug)
        fc = ("[0:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,"
              "gblur=sigma=35[bg];[0:v]scale=1080:-2:flags=lanczos[fg];"
              "[bg][fg]overlay=(W-w)/2:(H-h)/2[v]")
        run([ff, "-y", "-i", main_out, "-filter_complex", fc, "-map", "[v]", "-map", "0:a",
             "-c:v", "libx264", "-crf", "19", "-preset", "medium", "-pix_fmt", "yuv420p",
             "-c:a", "copy", "-movflags", "+faststart", vert])

    print("成片 %.2f 秒，输出在 %s" % (dur, os.path.join(ep_dir, "final")))
    for f in sorted(os.listdir(os.path.join(ep_dir, "final"))):
        if f.endswith(".mp4"):
            print("  " + f)
    return 0


if __name__ == "__main__":
    sys.exit(main())