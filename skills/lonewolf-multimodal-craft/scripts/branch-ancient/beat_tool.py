#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""测速 + 出剪辑表。纯标准库，只吃 wav。

用法:
    python beat_tool.py <EP目录> --bpm     # 测 BPM、找 drop，写回 episode.json
    python beat_tool.py <EP目录> --plan    # 按 beats 出剪辑表，写 work/cuts.json

mp3 先转：ffmpeg -i music/song.mp3 -ac 1 -ar 22050 music/song.wav
没有 ffmpeg 就手工：用剪辑软件的节拍检测打点，把 bpm 与 drop_at 手填进 episode.json。
"""

import array
import json
import math
import os
import shutil
import sys
import wave

SR_TARGET = 22050
FRAME = 1024
HOP = 256


# ---------- 读音频 ----------

def read_wav(path):
    with wave.open(path, "rb") as w:
        if w.getsampwidth() != 2:
            sys.exit("只支持 16 位 PCM wav；请先用 ffmpeg 转：ffmpeg -i in.mp3 -ac 1 -ar 22050 out.wav")
        ch, sr, n = w.getnchannels(), w.getframerate(), w.getnframes()
        raw = w.readframes(n)
    a = array.array("h")
    a.frombytes(raw)
    if ch > 1:
        mono = array.array("h", [0]) * (len(a) // ch)
        for i in range(len(mono)):
            mono[i] = a[i * ch]
        a = mono
    if sr != SR_TARGET:
        # 简易线性重采样，够测速用
        ratio = SR_TARGET / float(sr)
        new_len = int(len(a) * ratio)
        out = array.array("h", [0]) * new_len
        for i in range(new_len):
            src = i / ratio
            i0 = int(src)
            i1 = min(i0 + 1, len(a) - 1)
            frac = src - i0
            out[i] = int(a[i0] * (1 - frac) + a[i1] * frac)
        a = out
    return a, SR_TARGET


def onset_envelope(samples, sr):
    """返回 (起音强度 flux, 线性能量 rms, 每帧秒数)。flux 用来找拍子，rms 用来看哪一段最满。"""
    hop_t = HOP / float(sr)
    energy = []
    for start in range(0, len(samples) - FRAME, HOP):
        s = 0
        for i in range(start, start + FRAME, 4):  # 抽样求和，够用且快
            v = samples[i]
            s += v * v
        energy.append(s)
    log_e = [math.log(1.0 + e) for e in energy]
    flux = [0.0]
    for i in range(1, len(log_e)):
        flux.append(max(0.0, log_e[i] - log_e[i - 1]))
    peak = max(flux) or 1.0
    if peak <= 0.001:
        sys.exit("音频几乎是静音，测不出拍子")
    rms_peak = max(energy) or 1.0
    return [f / peak for f in flux], [e / rms_peak for e in energy], hop_t


# ---------- 测速 ----------

def autocorr(x, lag):
    if lag <= 0 or lag >= len(x):
        return 0.0
    return sum(x[i] * x[i + lag] for i in range(len(x) - lag))


def estimate_bpm(flux, hop_t):
    lo = max(1, int(60.0 / (200.0 * hop_t)))
    hi = min(len(flux) - 2, int(60.0 / (60.0 * hop_t)))
    scores = {lag: autocorr(flux, lag) for lag in range(lo, hi + 1)}
    if not scores:
        sys.exit("音频太短，测不出拍子")
    best = max(scores, key=lambda k: scores[k])
    # 抛物线插值，拿到亚帧精度
    y0, y1, y2 = scores.get(best - 1, 0), scores[best], scores.get(best + 1, 0)
    denom = (y0 - 2 * y1 + y2)
    shift = 0.5 * (y0 - y2) / denom if abs(denom) > 1e-9 else 0.0
    lag = best + max(-0.5, min(0.5, shift))
    bpm = 60.0 / (lag * hop_t)
    # 倍频消歧：落在 70~180 之外就折回来
    while bpm < 70:
        bpm *= 2
    while bpm > 180:
        bpm /= 2
    return bpm, lag, hop_t


def beat_phase(flux, lag):
    """在整条音轨上找一个相位，让网格点尽量落在起音上。窗口取 ±2 帧，容忍漂移。"""
    step = max(1, int(round(lag)))
    win = 2
    best_off, best_score = 0, -1.0
    for off in range(step):
        s = 0.0
        pos = float(off)
        while pos < len(flux) - win - 1:
            p = int(pos)
            s += max(flux[max(0, p - win):p + win + 1])
            pos += lag
        if s > best_score:
            best_off, best_score = off, s
    return best_off


def analyse(ep_dir, ep):
    audio = (ep.get("music") or {}).get("file") or "music/song.wav"
    path = audio if os.path.isabs(audio) else os.path.join(ep_dir, audio)
    if not os.path.exists(path):
        cand = os.path.join(ep_dir, "music")
        found = [f for f in os.listdir(cand) if f.lower().endswith(".wav")] if os.path.isdir(cand) else []
        if not found:
            sys.exit("找不到音频：%s（mp3 先转 wav）" % path)
        path = os.path.join(cand, found[0])

    samples, sr = read_wav(path)
    flux, lin, hop_t = onset_envelope(samples, sr)
    bpm, lag, hop_t = estimate_bpm(flux, hop_t)
    off = beat_phase(flux, lag)
    beat = 60.0 / bpm

    beat_times = []
    t = off * hop_t
    while t < len(flux) * hop_t:
        beat_times.append(t)
        t += beat

    energies = []
    for i in range(len(beat_times) - 1):
        a = int(beat_times[i] / hop_t)
        b = int(beat_times[i + 1] / hop_t)
        energies.append(sum(lin[a:b]))

    bars = [sum(energies[i:i + 4]) for i in range(0, max(1, len(energies) - 3), 4)]
    if not bars:
        bars = energies or [0.0]
    top = max(bars) or 1.0
    print("估算 BPM：%.1f（每拍 %.3f 秒）" % (bpm, beat))
    print("每小节能量（最响最密的一段就是高潮）：")
    for i, v in enumerate(bars):
        print("  小节 %2d | %-40s %.2f" % (i + 1, "#" * int(40 * v / top), v / top))

    # 找 drop：按整拍窗口平滑后，第一次从安静跳到接近最满的位置
    win = max(1, int(beat / hop_t))
    smooth = []
    for i in range(len(lin)):
        seg = lin[max(0, i - win + 1):i + 1]  # 用"已经过去的一拍"判断，不吃未来的音
        smooth.append(sum(seg) / float(len(seg) or 1))
    size = max(smooth) or 1.0
    drop_frame = None
    for i in range(2 * win, max(2 * win + 1, len(smooth) - win)):
        before = sum(smooth[i - 2 * win:i - win]) / float(win)
        if smooth[i] > 0.6 * size and before < 0.4 * size:
            drop_frame = i
            break
    if drop_frame is None:
        drop_frame = max(range(len(smooth)), key=lambda i: smooth[i]) if smooth else 0
        print("（没找到明确的 drop，改用能量最高处）")

    # 归到最近的真实起音，避开网格相位带来的偏差
    span_frames = int(0.2 / hop_t)
    lo = max(0, drop_frame - span_frames)
    hi = min(len(flux), drop_frame + span_frames + 1)
    peak = max(range(lo, hi), key=lambda i: flux[i]) if hi > lo else drop_frame
    drop_time = peak * hop_t

    music = ep.setdefault("music", {})
    drop_at = music.get("drop_at")
    if not isinstance(drop_at, (int, float)):
        drop_at = 2.0
    start_in = drop_time - drop_at
    if start_in < 0:
        start_in, drop_at = 0.0, round(drop_time, 2)

    music["bpm"] = round(bpm, 1)
    music["in"] = round(start_in, 2)
    music["drop_at"] = round(drop_at, 2)
    save_episode(ep_dir, ep)
    print("\n建议：歌从 %.2f 秒开始用，第一下重拍（%.2f 秒）落在成片第 %.2f 秒。" % (start_in, drop_time, drop_at))
    print("已写回 episode.json：music.bpm / in / drop_at。听一遍，不对就手改。")
    return 0


# ---------- 剪辑表 ----------

def plan(ep_dir, ep):
    music = ep.get("music") or {}
    bpm = music.get("bpm")
    if not isinstance(bpm, (int, float)) or bpm <= 0:
        sys.exit("episode.json 里没有 music.bpm。先跑 --bpm，或手工填。")
    T = 60.0 / bpm
    shots = {s["id"]: s for s in ep.get("shots", [])}
    order = ep.get("order") or [s["id"] for s in ep.get("shots", [])]

    first = shots[order[0]]
    if len(first.get("beats", [])) < 2:
        sys.exit("开场那条至少要两个机位：第一下重拍要对准第二个机位的切点")
    anchor = span(first["beats"][1]["t"])[0]
    max_trim = min(T * 1.2, 2.5)

    pos = 0.0
    table, cuts = [], []
    for k, sid in enumerate(order):
        s = shots[sid]
        spans = [list(span(b["t"])) for b in s["beats"]]
        if s.get("pieces"):
            spans = [[float(a), float(b)] for a, b in s["pieces"]]
        total = sum(e - a for a, e in spans)
        trim = 0.0
        if k > 0:
            rem = (pos + total - anchor) % T
            if rem <= max_trim and total - rem >= 2.0:
                trim = rem
        if trim > 0:
            idx = 0
            if (spans[0][1] - spans[0][0]) - trim < 0.8:
                idx = max(range(len(spans)), key=lambda i: spans[i][1] - spans[i][0])
            spans[idx][0] += trim
        dur = sum(e - a for a, e in spans)
        table.append((pos, pos + dur, "%s %s" % (sid, s.get("name", "")),
                      " · ".join("%.2f–%.2f" % (a, e) for a, e in spans)))
        cuts.append({"id": sid, "start": round(pos, 3), "end": round(pos + dur, 3),
                     "pieces": [[round(a, 3), round(e, 3)] for a, e in spans]})
        pos += dur

    print("BPM %.1f（每拍 %.3f 秒），成片 %.2f 秒" % (bpm, T, pos))
    print("\n| 成片时间 | 镜头 | 用的片段（秒） |")
    print("|---|---|---|")
    for a, b, name, pieces in table:
        print("| %.2f–%.2f | %s | %s |" % (a, b, name, pieces))

    work = os.path.join(ep_dir, "work")
    os.makedirs(work, exist_ok=True)
    out = os.path.join(work, "cuts.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump({"bpm": bpm, "total": round(pos, 3), "cuts": cuts}, f, ensure_ascii=False, indent=1)
    print("\n已写出 %s" % out)
    return 0


# ---------- 工具 ----------

def span(t):
    raw = (t or "").replace("－", "-")
    for dash in "–—~～至":
        raw = raw.replace(dash, "-")
    a, b = raw.split("-")[:2]
    return float(a.strip()), float(b.strip())


def save_episode(ep_dir, ep):
    path = os.path.join(ep_dir, "episode.json")
    bak = os.path.join(ep_dir, "work", "episode.bak.json")
    os.makedirs(os.path.join(ep_dir, "work"), exist_ok=True)
    shutil.copyfile(path, bak)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(ep, f, ensure_ascii=False, indent=2)


def main():
    if "-h" in sys.argv[1:] or "--help" in sys.argv[1:]:
        print("用法: python beat_tool.py <EP目录> --bpm | --plan")
        print("纯标准库；--bpm 分析 16 位 PCM wav 的节拍，--plan 生成切点计划。")
        return 0
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    flags = [a for a in sys.argv[1:] if a.startswith("--")]
    if not args:
        sys.exit("用法: python beat_tool.py <EP目录> --bpm | --plan")
    ep_dir = os.path.abspath(args[0])
    path = os.path.join(ep_dir, "episode.json")
    if not os.path.exists(path):
        sys.exit("找不到 %s" % path)
    with open(path, "r", encoding="utf-8") as f:
        ep = json.load(f)
    if "--bpm" in flags:
        return analyse(ep_dir, ep)
    if "--plan" in flags:
        return plan(ep_dir, ep)
    sys.exit("请指定 --bpm 或 --plan")


if __name__ == "__main__":
    sys.exit(main())